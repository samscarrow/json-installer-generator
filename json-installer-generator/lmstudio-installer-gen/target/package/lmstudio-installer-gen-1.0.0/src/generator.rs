use anyhow::Result;
use base64::{Engine as _, engine::general_purpose::STANDARD as BASE64};
use serde_json;
use tera::{Context, Tera};
use urlencoding::encode;

use crate::config::{InstallerConfig, ServerConfig, TemplateType};
use crate::templates;

pub struct InstallerGenerator {
    pub config: InstallerConfig,
    tera: Tera,
}

impl InstallerGenerator {
    pub fn new(config: InstallerConfig) -> Self {
        let mut tera = Tera::default();
        
        // Add templates
        tera.add_raw_template("modern", templates::MODERN_TEMPLATE)
            .expect("Failed to add modern template");
        tera.add_raw_template("minimal", templates::MINIMAL_TEMPLATE)
            .expect("Failed to add minimal template");
        
        InstallerGenerator { config, tera }
    }
    
    pub fn generate_html(&self) -> Result<String> {
        // Generate deeplink
        let deeplink = self.generate_deeplink()?;
        
        // Prepare template context
        let mut context = Context::new();
        context.insert("name", &self.config.name);
        context.insert("description", &self.config.description);
        context.insert("deeplink", &deeplink);
        
        // Add version if present
        if let Some(version) = &self.config.version {
            context.insert("version", version);
        }
        
        // Add author if present
        if let Some(author) = &self.config.author {
            context.insert("author_name", &author.name);
            if let Some(email) = &author.email {
                context.insert("author_email", email);
            }
            if let Some(url) = &author.url {
                context.insert("author_url", url);
            }
        }
        
        // Add theme
        let theme = self.get_theme();
        context.insert("primary_color", &theme.0);
        context.insert("secondary_color", &theme.1);
        context.insert("background", &theme.2);
        
        // Add server configuration display
        let config_json = self.get_config_display()?;
        context.insert("config_json", &config_json);
        
        // Add prerequisites
        if let Some(features) = &self.config.features {
            if let Some(prerequisites) = &features.prerequisites {
                context.insert("prerequisites", prerequisites);
            }
            
            // Add post-install messages
            if let Some(post_install) = &features.post_install {
                let messages: Vec<_> = post_install.iter()
                    .filter_map(|action| {
                        match action {
                            crate::config::PostInstallAction::Message { content, .. } => Some(content.clone()),
                            _ => None,
                        }
                    })
                    .collect();
                if !messages.is_empty() {
                    context.insert("post_install_messages", &messages);
                }
            }
            
            // Add analytics
            if let Some(analytics) = &features.analytics {
                context.insert("tracking_id", &analytics.tracking_id);
                if let Some(events) = &analytics.events {
                    context.insert("analytics_events", events);
                }
            }
        }
        
        // Add metadata
        if let Some(metadata) = &self.config.metadata {
            if let Some(tags) = &metadata.tags {
                context.insert("tags", tags);
            }
            if let Some(license) = &metadata.license {
                context.insert("license", license);
            }
            if let Some(homepage) = &metadata.homepage {
                context.insert("homepage", homepage);
            }
            if let Some(documentation) = &metadata.documentation {
                context.insert("documentation", documentation);
            }
            if let Some(support) = &metadata.support {
                context.insert("support", support);
            }
        }
        
        // Select template
        let template_name = self.get_template_name();
        
        // Render template
        let html = self.tera.render(template_name, &context)?;
        
        Ok(html)
    }
    
    fn generate_deeplink(&self) -> Result<String> {
        // Create MCP configuration
        let mcp_config = match &self.config.server {
            ServerConfig::Stdio { command, args, env } => {
                let mut config = serde_json::json!({
                    "command": command
                });
                
                if let Some(args) = args {
                    config["args"] = serde_json::json!(args);
                }
                
                if let Some(env) = env {
                    config["env"] = serde_json::json!(env);
                }
                
                config
            }
            ServerConfig::Sse { url, headers } => {
                let mut config = serde_json::json!({
                    "url": url
                });
                
                if let Some(headers) = headers {
                    config["headers"] = serde_json::json!(headers);
                }
                
                config
            }
        };
        
        // Convert to JSON and encode to base64
        let config_json = serde_json::to_string(&mcp_config)?;
        let config_base64 = BASE64.encode(config_json.as_bytes());
        
        // Build deeplink URL
        let name_encoded = encode(&self.config.name);
        let deeplink = format!(
            "lmstudio://add_mcp?name={}&config={}",
            name_encoded,
            config_base64
        );
        
        Ok(deeplink)
    }
    
    fn get_config_display(&self) -> Result<String> {
        let config = match &self.config.server {
            ServerConfig::Stdio { command, args, env } => {
                let mut config = serde_json::json!({
                    "type": "stdio",
                    "command": command
                });
                
                if let Some(args) = args {
                    config["args"] = serde_json::json!(args);
                }
                
                if let Some(env) = env {
                    config["env"] = serde_json::json!(env);
                }
                
                config
            }
            ServerConfig::Sse { url, headers } => {
                let mut config = serde_json::json!({
                    "type": "sse",
                    "url": url
                });
                
                if let Some(headers) = headers {
                    config["headers"] = serde_json::json!(headers);
                }
                
                config
            }
        };
        
        Ok(serde_json::to_string_pretty(&config)?)
    }
    
    fn get_theme(&self) -> (String, String, String) {
        let default_theme = crate::config::Theme::default();
        
        let theme = self.config.deployment.output.as_ref()
            .and_then(|o| o.theme.as_ref())
            .unwrap_or(&default_theme);
        
        let primary = theme.primary_color.as_ref()
            .unwrap_or(&default_theme.primary_color.as_ref().unwrap())
            .clone();
            
        let secondary = theme.secondary_color.as_ref()
            .unwrap_or(&default_theme.secondary_color.as_ref().unwrap())
            .clone();
            
        let background = theme.background.as_ref()
            .map(|b| b.clone())
            .unwrap_or_else(|| format!("linear-gradient(135deg, {} 0%, {} 100%)", primary, secondary));
        
        (primary, secondary, background)
    }
    
    fn get_template_name(&self) -> &str {
        let template_type = self.config.deployment.output.as_ref()
            .and_then(|o| o.template.as_ref())
            .unwrap_or(&TemplateType::Modern);
        
        match template_type {
            TemplateType::Modern => "modern",
            TemplateType::Minimal => "minimal",
            TemplateType::Enterprise => "modern", // Use modern for now
        }
    }
}