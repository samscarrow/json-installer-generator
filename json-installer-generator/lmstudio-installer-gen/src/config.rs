use anyhow::{bail, Result};
use serde::{Deserialize, Serialize};
use std::collections::HashMap;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct InstallerConfig {
    pub name: String,
    pub description: String,
    pub version: Option<String>,
    pub author: Option<Author>,
    pub server: ServerConfig,
    pub deployment: DeploymentConfig,
    pub features: Option<Features>,
    pub metadata: Option<Metadata>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Author {
    pub name: String,
    pub email: Option<String>,
    pub url: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "type")]
pub enum ServerConfig {
    #[serde(rename = "stdio")]
    Stdio {
        command: String,
        args: Option<Vec<String>>,
        env: Option<HashMap<String, String>>,
    },
    #[serde(rename = "sse")]
    Sse {
        url: String,
        headers: Option<HashMap<String, String>>,
    },
}

impl ServerConfig {
    pub fn server_type(&self) -> &str {
        match self {
            ServerConfig::Stdio { .. } => "stdio",
            ServerConfig::Sse { .. } => "sse",
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DeploymentConfig {
    pub github: Option<GitHubConfig>,
    pub output: Option<OutputConfig>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GitHubConfig {
    pub repository: String,
    pub branch: Option<String>,
    pub path: Option<String>,
    pub token_env: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct OutputConfig {
    pub filename: Option<String>,
    pub template: Option<TemplateType>,
    pub theme: Option<Theme>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum TemplateType {
    Modern,
    Minimal,
    Enterprise,
}

impl Default for TemplateType {
    fn default() -> Self {
        TemplateType::Modern
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Theme {
    pub primary_color: Option<String>,
    pub secondary_color: Option<String>,
    pub background: Option<String>,
}

impl Default for Theme {
    fn default() -> Self {
        Theme {
            primary_color: Some("#667eea".to_string()),
            secondary_color: Some("#764ba2".to_string()),
            background: None,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Features {
    pub prerequisites: Option<Vec<Prerequisite>>,
    pub post_install: Option<Vec<PostInstallAction>>,
    pub analytics: Option<Analytics>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Prerequisite {
    pub name: String,
    pub check_command: Option<String>,
    pub install_url: Option<String>,
    pub required: Option<bool>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "type")]
pub enum PostInstallAction {
    #[serde(rename = "message")]
    Message {
        content: String,
        description: Option<String>,
    },
    #[serde(rename = "url")]
    Url {
        content: String,
        description: Option<String>,
    },
    #[serde(rename = "command")]
    Command {
        content: String,
        description: Option<String>,
    },
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Analytics {
    pub tracking_id: String,
    pub events: Option<Vec<String>>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Metadata {
    pub tags: Option<Vec<String>>,
    pub category: Option<String>,
    pub license: Option<String>,
    pub homepage: Option<String>,
    pub documentation: Option<String>,
    pub support: Option<String>,
}

impl InstallerConfig {
    pub fn validate(&self) -> Result<()> {
        // Validate required fields
        if self.name.is_empty() {
            bail!("Name is required");
        }
        
        if self.description.is_empty() {
            bail!("Description is required");
        }
        
        // Validate server configuration
        match &self.server {
            ServerConfig::Stdio { command, .. } => {
                if command.is_empty() {
                    bail!("Command is required for stdio server");
                }
            }
            ServerConfig::Sse { url, .. } => {
                if url.is_empty() {
                    bail!("URL is required for SSE server");
                }
                if !url.starts_with("http://") && !url.starts_with("https://") {
                    bail!("SSE URL must start with http:// or https://");
                }
            }
        }
        
        // Validate GitHub configuration if deployment is specified
        if let Some(github) = &self.deployment.github {
            if github.repository.is_empty() {
                bail!("GitHub repository is required for deployment");
            }
            if !github.repository.contains('/') {
                bail!("GitHub repository must be in format owner/repo");
            }
        }
        
        // Validate theme colors if specified
        if let Some(output) = &self.deployment.output {
            if let Some(theme) = &output.theme {
                if let Some(color) = &theme.primary_color {
                    if !is_valid_color(color) {
                        bail!("Invalid primary color format: {}", color);
                    }
                }
                if let Some(color) = &theme.secondary_color {
                    if !is_valid_color(color) {
                        bail!("Invalid secondary color format: {}", color);
                    }
                }
            }
        }
        
        Ok(())
    }
    
    pub fn sample() -> Self {
        InstallerConfig {
            name: "My LM Studio MCP Server".to_string(),
            description: "A powerful MCP server for LM Studio integration".to_string(),
            version: Some("1.0.0".to_string()),
            author: Some(Author {
                name: "Your Name".to_string(),
                email: Some("your.email@example.com".to_string()),
                url: Some("https://github.com/yourusername".to_string()),
            }),
            server: ServerConfig::Stdio {
                command: "python3".to_string(),
                args: Some(vec!["/path/to/your/server.py".to_string()]),
                env: Some({
                    let mut env = HashMap::new();
                    env.insert("LMSTUDIO_API_BASE".to_string(), "http://localhost:1234/v1".to_string());
                    env
                }),
            },
            deployment: DeploymentConfig {
                github: Some(GitHubConfig {
                    repository: "username/repository".to_string(),
                    branch: Some("gh-pages".to_string()),
                    path: Some("installers".to_string()),
                    token_env: Some("GITHUB_TOKEN".to_string()),
                }),
                output: Some(OutputConfig {
                    filename: None,
                    template: Some(TemplateType::Modern),
                    theme: Some(Theme::default()),
                }),
            },
            features: Some(Features {
                prerequisites: Some(vec![
                    Prerequisite {
                        name: "Python 3.7+".to_string(),
                        check_command: Some("python3 --version".to_string()),
                        install_url: Some("https://python.org/downloads".to_string()),
                        required: Some(true),
                    },
                    Prerequisite {
                        name: "LM Studio".to_string(),
                        check_command: None,
                        install_url: Some("https://lmstudio.ai".to_string()),
                        required: Some(true),
                    },
                ]),
                post_install: Some(vec![
                    PostInstallAction::Message {
                        content: "🎉 Installation complete! Start LM Studio with a model loaded.".to_string(),
                        description: Some("Success message".to_string()),
                    },
                ]),
                analytics: None,
            }),
            metadata: Some(Metadata {
                tags: Some(vec!["ai".to_string(), "llm".to_string(), "mcp".to_string()]),
                category: Some("ai".to_string()),
                license: Some("MIT".to_string()),
                homepage: Some("https://github.com/yourusername/your-mcp-server".to_string()),
                documentation: None,
                support: None,
            }),
        }
    }
}

fn is_valid_color(color: &str) -> bool {
    // Check if it's a hex color
    if color.starts_with('#') {
        let hex = &color[1..];
        return hex.len() == 6 && hex.chars().all(|c| c.is_ascii_hexdigit());
    }
    
    // Allow CSS color names and functions
    color.starts_with("rgb(") || 
    color.starts_with("rgba(") || 
    color.starts_with("hsl(") || 
    color.starts_with("hsla(") ||
    color.starts_with("linear-gradient(") ||
    // Common CSS color names
    matches!(color, "white" | "black" | "red" | "green" | "blue" | "yellow" | 
             "cyan" | "magenta" | "gray" | "grey" | "transparent")
}