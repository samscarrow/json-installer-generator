use anyhow::{Context, Result};
use clap::{Parser, Subcommand};
use colored::*;
use indicatif::{ProgressBar, ProgressStyle};
use std::fs;
use std::path::{Path, PathBuf};

mod config;
mod generator;
mod github;
mod templates;

use config::InstallerConfig;
use generator::InstallerGenerator;
use github::GitHubDeployer;

/// Generate one-click LM Studio MCP installers from JSON configuration
#[derive(Parser)]
#[command(author, version, about, long_about = None)]
#[command(propagate_version = true)]
struct Cli {
    #[command(subcommand)]
    command: Option<Commands>,

    /// Path to JSON configuration file
    #[arg(value_name = "CONFIG")]
    config: Option<PathBuf>,

    /// Output file path (default: auto-generated based on config)
    #[arg(short, long)]
    output: Option<PathBuf>,

    /// Deploy to GitHub Pages after generation
    #[arg(short, long)]
    deploy: bool,

    /// Only validate configuration without generating
    #[arg(long)]
    validate_only: bool,

    /// Verbose output
    #[arg(short, long)]
    verbose: bool,
}

#[derive(Subcommand)]
enum Commands {
    /// Generate installer from configuration
    Generate {
        /// Configuration file path
        config: PathBuf,
        
        /// Output path
        #[arg(short, long)]
        output: Option<PathBuf>,
    },
    
    /// Deploy installer to GitHub Pages
    Deploy {
        /// Installer HTML file to deploy
        installer: PathBuf,
        
        /// GitHub repository (owner/name)
        #[arg(short, long)]
        repo: String,
        
        /// Target branch (default: gh-pages)
        #[arg(short, long, default_value = "gh-pages")]
        branch: String,
    },
    
    /// Create a sample configuration file
    Init {
        /// Output path for sample config
        #[arg(default_value = "installer-config.json")]
        output: PathBuf,
    },
    
    /// Validate a configuration file
    Validate {
        /// Configuration file to validate
        config: PathBuf,
    },
}

#[tokio::main]
async fn main() -> Result<()> {
    let cli = Cli::parse();
    
    // Initialize logger
    if cli.verbose {
        env_logger::Builder::from_env(env_logger::Env::default().default_filter_or("debug"))
            .init();
    } else {
        env_logger::Builder::from_env(env_logger::Env::default().default_filter_or("info"))
            .init();
    }
    
    match cli.command {
        Some(Commands::Generate { config, output }) => {
            generate_installer(config, output).await?;
        }
        Some(Commands::Deploy { installer, repo, branch }) => {
            deploy_installer(installer, repo, branch).await?;
        }
        Some(Commands::Init { output }) => {
            create_sample_config(output)?;
        }
        Some(Commands::Validate { config }) => {
            validate_config(config)?;
        }
        None => {
            // Default behavior when only config file is provided
            if let Some(config_path) = cli.config {
                if cli.validate_only {
                    validate_config(config_path)?;
                } else {
                    let installer_path = generate_installer(config_path.clone(), cli.output).await?;
                    
                    if cli.deploy {
                        // Extract repo info from config for deployment
                        let config = load_config(&config_path)?;
                        if let Some(github) = config.deployment.github {
                            deploy_installer(
                                installer_path,
                                github.repository,
                                github.branch.unwrap_or_else(|| "gh-pages".to_string())
                            ).await?;
                        } else {
                            eprintln!("{}", "No GitHub deployment configuration found".red());
                        }
                    }
                }
            } else {
                eprintln!("{}", "Please provide a configuration file".red());
                std::process::exit(1);
            }
        }
    }
    
    Ok(())
}

fn load_config(path: &Path) -> Result<InstallerConfig> {
    let content = fs::read_to_string(path)
        .with_context(|| format!("Failed to read config file: {}", path.display()))?;
    
    let config: InstallerConfig = serde_json::from_str(&content)
        .with_context(|| "Failed to parse JSON configuration")?;
    
    Ok(config)
}

async fn generate_installer(config_path: PathBuf, output: Option<PathBuf>) -> Result<PathBuf> {
    println!("{} Loading configuration...", "→".cyan());
    let config = load_config(&config_path)?;
    
    println!("{} Validating configuration...", "→".cyan());
    config.validate()?;
    
    let generator = InstallerGenerator::new(config);
    
    println!("{} Generating installer...", "→".cyan());
    let progress = ProgressBar::new_spinner();
    progress.set_style(
        ProgressStyle::default_spinner()
            .template("{spinner:.cyan} {msg}")
            .unwrap()
    );
    progress.set_message("Creating HTML installer...");
    
    let output_path = output.unwrap_or_else(|| {
        let name = generator.config.name.to_lowercase().replace(' ', "-");
        PathBuf::from(format!("{}-installer.html", name))
    });
    
    let html = generator.generate_html()?;
    fs::write(&output_path, html)?;
    
    progress.finish_with_message(format!("✓ Installer generated: {}", output_path.display()));
    
    println!("{} {}", "✅".green(), format!("Successfully generated installer: {}", output_path.display()).green());
    
    Ok(output_path)
}

async fn deploy_installer(installer_path: PathBuf, repo: String, branch: String) -> Result<()> {
    println!("{} Deploying to GitHub Pages...", "→".cyan());
    
    let token = std::env::var("GITHUB_TOKEN")
        .context("GITHUB_TOKEN environment variable not set")?;
    
    let deployer = GitHubDeployer::new(repo, token);
    
    let progress = ProgressBar::new_spinner();
    progress.set_style(
        ProgressStyle::default_spinner()
            .template("{spinner:.cyan} {msg}")
            .unwrap()
    );
    
    progress.set_message("Setting up GitHub Pages...");
    deployer.setup_pages(&branch).await?;
    
    progress.set_message("Uploading installer...");
    let content = fs::read_to_string(&installer_path)?;
    let filename = installer_path.file_name()
        .and_then(|n| n.to_str())
        .unwrap_or("installer.html");
    
    let url = deployer.deploy_file(filename, &content, &branch).await?;
    
    progress.finish_with_message("✓ Deployment complete");
    
    println!("{} {}", "✅".green(), "Successfully deployed to GitHub Pages".green());
    println!("{} {}", "🌐".cyan(), format!("URL: {}", url).bright_cyan());
    
    Ok(())
}

fn create_sample_config(output: PathBuf) -> Result<()> {
    let sample_config = InstallerConfig::sample();
    let json = serde_json::to_string_pretty(&sample_config)?;
    
    fs::write(&output, json)?;
    
    println!("{} {}", "✅".green(), format!("Created sample configuration: {}", output.display()).green());
    println!("{}", "Edit this file to customize your installer".bright_black());
    
    Ok(())
}

fn validate_config(config_path: PathBuf) -> Result<()> {
    println!("{} Validating configuration...", "→".cyan());
    
    let config = load_config(&config_path)?;
    config.validate()?;
    
    println!("{} {}", "✅".green(), "Configuration is valid".green());
    
    // Show summary
    println!("\n{}", "Configuration Summary:".bold());
    println!("  {} {}", "Name:".bright_black(), config.name);
    println!("  {} {}", "Version:".bright_black(), config.version.unwrap_or_else(|| "1.0.0".to_string()));
    println!("  {} {}", "Server Type:".bright_black(), config.server.server_type());
    
    if let Some(github) = config.deployment.github {
        println!("  {} {}", "GitHub Repo:".bright_black(), github.repository);
    }
    
    Ok(())
}