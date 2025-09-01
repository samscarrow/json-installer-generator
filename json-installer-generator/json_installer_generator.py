#!/usr/bin/env python3
"""
JSON-driven LM Studio Installer Generator
Creates one-click installers and deploys them to GitHub Pages from JSON configuration
"""

import json
import base64
import urllib.parse
import argparse
import logging
import os
import subprocess
import tempfile
import shutil
from typing import Dict, Any, Optional, List
from datetime import datetime
import jsonschema
import requests
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

class InstallerTemplate:
    """HTML template generator for installers"""
    
    @staticmethod
    def get_modern_template() -> str:
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Install {{name}} - LM Studio MCP</title>
    <meta name="description" content="{{description}}">
    <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='0.9em' font-size='90'>🚀</text></svg>">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: {{background}};
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #333;
        }
        
        .container {
            max-width: 600px;
            padding: 20px;
            width: 100%;
        }
        
        .card {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 24px;
            padding: 48px;
            box-shadow: 0 32px 80px rgba(0,0,0,0.15);
            text-align: center;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }
        
        .icon {
            font-size: 4rem;
            margin-bottom: 24px;
        }
        
        h1 {
            color: #1a1a1a;
            margin-bottom: 16px;
            font-size: 2.5rem;
            font-weight: 700;
            line-height: 1.2;
        }
        
        .version {
            display: inline-block;
            background: {{primary_color}};
            color: white;
            padding: 4px 12px;
            border-radius: 16px;
            font-size: 0.85rem;
            font-weight: 500;
            margin-bottom: 20px;
        }
        
        .description {
            color: #666;
            margin-bottom: 32px;
            font-size: 1.1rem;
            line-height: 1.6;
        }
        
        .install-section {
            margin: 32px 0;
        }
        
        .install-btn {
            display: inline-block;
            padding: 18px 36px;
            background: linear-gradient(135deg, {{primary_color}} 0%, {{secondary_color}} 100%);
            color: white;
            text-decoration: none;
            border-radius: 12px;
            font-size: 1.2em;
            font-weight: 600;
            transition: all 0.3s ease;
            border: none;
            cursor: pointer;
            box-shadow: 0 8px 24px rgba(0,0,0,0.1);
        }
        
        .install-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 12px 32px rgba(0,0,0,0.2);
        }
        
        .install-btn:active {
            transform: translateY(0);
        }
        
        .prerequisites {
            background: #f8fafb;
            border-radius: 16px;
            padding: 24px;
            margin: 32px 0;
            text-align: left;
        }
        
        .prerequisites h3 {
            margin-bottom: 16px;
            color: #1a1a1a;
            font-size: 1.2rem;
        }
        
        .prereq-item {
            display: flex;
            align-items: center;
            padding: 8px 0;
            border-bottom: 1px solid #e5e7eb;
        }
        
        .prereq-item:last-child {
            border-bottom: none;
        }
        
        .prereq-icon {
            margin-right: 12px;
            font-size: 1.2rem;
        }
        
        .config-section {
            background: #f8fafb;
            border-radius: 16px;
            padding: 24px;
            margin: 32px 0;
            text-align: left;
        }
        
        .config-section h3 {
            margin-bottom: 16px;
            color: #1a1a1a;
        }
        
        .config-code {
            background: #1a1a1a;
            color: #e5e7eb;
            padding: 20px;
            border-radius: 12px;
            font-family: 'SF Mono', Monaco, 'Cascadia Code', 'Roboto Mono', Consolas, 'Courier New', monospace;
            font-size: 0.9rem;
            overflow-x: auto;
            line-height: 1.5;
        }
        
        .metadata {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin: 32px 0;
            padding: 24px;
            background: #f8fafb;
            border-radius: 16px;
        }
        
        .metadata-item {
            text-align: center;
        }
        
        .metadata-label {
            display: block;
            font-size: 0.85rem;
            color: #666;
            margin-bottom: 4px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .metadata-value {
            font-weight: 600;
            color: #1a1a1a;
        }
        
        .metadata-value a {
            color: {{primary_color}};
            text-decoration: none;
        }
        
        .warning {
            background: linear-gradient(135deg, #fef2f2 0%, #fef7f7 100%);
            border: 1px solid #fecaca;
            color: #991b1b;
            padding: 20px;
            border-radius: 12px;
            margin: 24px 0;
            font-size: 0.95rem;
        }
        
        .success-message {
            background: linear-gradient(135deg, #f0fdf4 0%, #f7fef7 100%);
            border: 1px solid #bbf7d0;
            color: #166534;
            padding: 20px;
            border-radius: 12px;
            margin: 16px 0;
            font-size: 0.95rem;
        }
        
        .tags {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            justify-content: center;
            margin: 24px 0;
        }
        
        .tag {
            background: #e5e7eb;
            color: #374151;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 500;
        }
        
        @media (max-width: 640px) {
            .card {
                padding: 32px 24px;
                margin: 20px;
            }
            
            h1 {
                font-size: 2rem;
            }
            
            .metadata {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="card">
            <div class="icon">🚀</div>
            <h1>{{name}}</h1>
            {{#version}}<div class="version">v{{version}}</div>{{/version}}
            <p class="description">{{description}}</p>
            
            {{#tags}}
            <div class="tags">
                {{#tags}}
                <span class="tag">{{.}}</span>
                {{/tags}}
            </div>
            {{/tags}}
            
            <div class="install-section">
                <a href="{{deeplink}}" class="install-btn" onclick="trackEvent('install_attempt')">
                    📦 Install in LM Studio
                </a>
            </div>
            
            {{#prerequisites}}
            <div class="prerequisites">
                <h3>📋 Prerequisites</h3>
                {{#prerequisites}}
                <div class="prereq-item">
                    <span class="prereq-icon">{{#required}}✅{{/required}}{{^required}}⚪{{/required}}</span>
                    <div>
                        <strong>{{name}}</strong>
                        {{#install_url}}<br><a href="{{install_url}}" target="_blank">Download & Install</a>{{/install_url}}
                    </div>
                </div>
                {{/prerequisites}}
            </div>
            {{/prerequisites}}
            
            <div class="config-section">
                <h3>⚙️ Configuration</h3>
                <div class="config-code">{{config_json}}</div>
            </div>
            
            {{#metadata}}
            <div class="metadata">
                {{#author}}
                <div class="metadata-item">
                    <span class="metadata-label">Author</span>
                    <div class="metadata-value">{{name}}</div>
                </div>
                {{/author}}
                {{#license}}
                <div class="metadata-item">
                    <span class="metadata-label">License</span>
                    <div class="metadata-value">{{license}}</div>
                </div>
                {{/license}}
                {{#homepage}}
                <div class="metadata-item">
                    <span class="metadata-label">Homepage</span>
                    <div class="metadata-value"><a href="{{homepage}}" target="_blank">View</a></div>
                </div>
                {{/homepage}}
                {{#documentation}}
                <div class="metadata-item">
                    <span class="metadata-label">Documentation</span>
                    <div class="metadata-value"><a href="{{documentation}}" target="_blank">Read</a></div>
                </div>
                {{/documentation}}
            </div>
            {{/metadata}}
            
            {{#post_install_messages}}
            {{#post_install_messages}}
            {{#message}}
            <div class="success-message">
                {{content}}
            </div>
            {{/message}}
            {{/post_install_messages}}
            {{/post_install_messages}}
            
            <div class="warning">
                ⚠️ Only install MCP servers from trusted sources. This installer will modify your LM Studio configuration.
            </div>
        </div>
    </div>
    
    {{#analytics}}
    <script>
        // Analytics tracking
        function trackEvent(event) {
            if (typeof gtag !== 'undefined') {
                gtag('event', event, {
                    'custom_map': {'dimension1': '{{name}}'}
                });
            }
            console.log('Event tracked:', event);
        }
        
        // Load Google Analytics if tracking ID provided
        {{#tracking_id}}
        (function() {
            var script = document.createElement('script');
            script.src = 'https://www.googletagmanager.com/gtag/js?id={{tracking_id}}';
            script.async = true;
            document.head.appendChild(script);
            
            window.dataLayer = window.dataLayer || [];
            function gtag(){dataLayer.push(arguments);}
            gtag('js', new Date());
            gtag('config', '{{tracking_id}}');
        })();
        {{/tracking_id}}
    </script>
    {{/analytics}}
</body>
</html>"""

    @staticmethod
    def get_minimal_template() -> str:
        return """<!DOCTYPE html>
<html>
<head>
    <title>{{name}} - LM Studio MCP Installer</title>
    <style>
        body { font-family: system-ui; max-width: 600px; margin: 50px auto; padding: 20px; }
        .install-btn { 
            display: inline-block; padding: 15px 30px; background: #0066cc; 
            color: white; text-decoration: none; border-radius: 8px; margin: 20px 0; 
        }
        .config { background: #f5f5f5; padding: 15px; border-radius: 8px; overflow-x: auto; }
        pre { margin: 0; font-size: 0.9em; }
    </style>
</head>
<body>
    <h1>{{name}}</h1>
    <p>{{description}}</p>
    <a href="{{deeplink}}" class="install-btn">Install in LM Studio</a>
    <div class="config">
        <strong>Configuration:</strong>
        <pre>{{config_json}}</pre>
    </div>
</body>
</html>"""

class JSONInstallerGenerator:
    """Main class for generating installers from JSON configuration"""
    
    def __init__(self, config_file: str):
        """Initialize with configuration file"""
        self.config_file = Path(config_file)
        self.config = self._load_and_validate_config()
        self.deeplink_base = "lmstudio://add_mcp"
        
    def _load_and_validate_config(self) -> Dict[str, Any]:
        """Load and validate JSON configuration"""
        try:
            with open(self.config_file) as f:
                config = json.load(f)
            
            # Load schema for validation
            schema_path = self.config_file.parent / "installer_schema.json"
            if schema_path.exists():
                with open(schema_path) as f:
                    schema = json.load(f)
                jsonschema.validate(config, schema)
                logger.info("✅ Configuration validated against schema")
            
            return config
            
        except FileNotFoundError:
            logger.error(f"Configuration file not found: {self.config_file}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in configuration file: {e}")
            raise
        except jsonschema.ValidationError as e:
            logger.error(f"Configuration validation error: {e.message}")
            raise
    
    def _generate_deeplink(self) -> str:
        """Generate the LM Studio deeplink URL"""
        server_config = self.config["server"]
        
        # Convert server config to MCP format
        if server_config["type"] == "stdio":
            mcp_config = {
                "command": server_config["command"],
                "args": server_config.get("args", [])
            }
            if "env" in server_config:
                mcp_config["env"] = server_config["env"]
                
        elif server_config["type"] == "sse":
            mcp_config = {
                "url": server_config["url"]
            }
            if "headers" in server_config:
                mcp_config["headers"] = server_config["headers"]
        
        # Encode to base64
        config_json = json.dumps(mcp_config)
        config_base64 = base64.b64encode(config_json.encode()).decode()
        
        # Build deeplink
        params = {
            "name": self.config["name"],
            "config": config_base64
        }
        
        query_string = urllib.parse.urlencode(params)
        return f"{self.deeplink_base}?{query_string}"
    
    def _prepare_template_data(self, deeplink: str) -> Dict[str, Any]:
        """Prepare data for template rendering"""
        config = self.config
        
        # Get theme colors with defaults
        theme = config.get("deployment", {}).get("output", {}).get("theme", {})
        primary_color = theme.get("primary_color", "#667eea")
        secondary_color = theme.get("secondary_color", "#764ba2")
        background = theme.get("background", f"linear-gradient(135deg, {primary_color} 0%, {secondary_color} 100%)")
        
        # Format server config for display
        server_config = config["server"].copy()
        config_json = json.dumps(server_config, indent=2)
        
        template_data = {
            "name": config["name"],
            "description": config["description"],
            "version": config.get("version"),
            "deeplink": deeplink,
            "config_json": config_json,
            "primary_color": primary_color,
            "secondary_color": secondary_color,
            "background": background,
            "author": config.get("author"),
            "prerequisites": config.get("features", {}).get("prerequisites"),
            "post_install_messages": [
                msg for msg in config.get("features", {}).get("post_install", [])
                if msg.get("type") == "message"
            ],
            "analytics": config.get("features", {}).get("analytics"),
            "metadata": config.get("metadata"),
            "tags": config.get("metadata", {}).get("tags")
        }
        
        return template_data
    
    def _render_template(self, template: str, data: Dict[str, Any]) -> str:
        """Simple mustache-style template rendering"""
        import re
        
        result = template
        
        # Handle simple variable substitution
        for key, value in data.items():
            if value is not None:
                pattern = f"{{{{ *{key} *}}}}"
                result = re.sub(pattern, str(value), result)
        
        # Handle conditional blocks
        def replace_conditional(match):
            tag = match.group(1)
            content = match.group(2)
            
            if tag.startswith("#"):
                # Positive conditional
                var_name = tag[1:]
                if data.get(var_name):
                    if isinstance(data[var_name], list):
                        # Handle list iteration
                        items_html = ""
                        for item in data[var_name]:
                            item_content = content
                            for item_key, item_value in item.items():
                                item_pattern = f"{{{{ *{item_key} *}}}}"
                                item_content = re.sub(item_pattern, str(item_value), item_content)
                            items_html += item_content
                        return items_html
                    else:
                        return content
            elif tag.startswith("^"):
                # Negative conditional
                var_name = tag[1:]
                if not data.get(var_name):
                    return content
            
            return ""
        
        # Process conditionals
        conditional_pattern = r'{{#([^}]+)}}(.*?){{/[^}]+}}'
        result = re.sub(conditional_pattern, replace_conditional, result, flags=re.DOTALL)
        
        # Remove unresolved template variables
        result = re.sub(r'{{\s*[^}]+\s*}}', '', result)
        
        return result
    
    def generate_installer(self, output_path: Optional[str] = None) -> str:
        """Generate the HTML installer"""
        deeplink = self._generate_deeplink()
        template_data = self._prepare_template_data(deeplink)
        
        # Select template
        template_type = self.config.get("deployment", {}).get("output", {}).get("template", "modern")
        if template_type == "minimal":
            template = InstallerTemplate.get_minimal_template()
        else:
            template = InstallerTemplate.get_modern_template()
        
        # Render template
        html_content = self._render_template(template, template_data)
        
        # Determine output path
        if not output_path:
            filename = self.config.get("deployment", {}).get("output", {}).get("filename")
            if not filename:
                name_slug = self.config["name"].lower().replace(" ", "-")
                filename = f"{name_slug}-installer.html"
            output_path = self.config_file.parent / filename
        
        # Write file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"✅ Installer generated: {output_path}")
        return str(output_path)
    
    def deploy_to_github(self, installer_path: str) -> bool:
        """Deploy installer to GitHub Pages"""
        github_config = self.config.get("deployment", {}).get("github")
        if not github_config:
            logger.error("GitHub deployment configuration not found")
            return False
        
        # Get GitHub token
        token_env = github_config.get("token_env", "GITHUB_TOKEN")
        token = os.getenv(token_env)
        if not token:
            logger.error(f"GitHub token not found in environment variable: {token_env}")
            return False
        
        repo = github_config["repository"]
        branch = github_config.get("branch", "gh-pages")
        path = github_config.get("path", "installers")
        
        try:
            # Read installer content
            with open(installer_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Get filename
            filename = os.path.basename(installer_path)
            file_path = f"{path}/{filename}" if path else filename
            
            # Check if file exists (to get SHA for update)
            headers = {
                "Authorization": f"token {token}",
                "Accept": "application/vnd.github.v3+json",
                "User-Agent": "JSON-Installer-Generator"
            }
            
            get_url = f"https://api.github.com/repos/{repo}/contents/{file_path}"
            get_response = requests.get(get_url, headers=headers, params={"ref": branch})
            
            sha = None
            if get_response.status_code == 200:
                sha = get_response.json()["sha"]
                logger.info(f"File exists, will update (SHA: {sha[:8]}...)")
            
            # Prepare commit data
            commit_data = {
                "message": f"Deploy installer: {self.config['name']} v{self.config.get('version', '1.0.0')}",
                "content": base64.b64encode(content.encode()).decode(),
                "branch": branch
            }
            
            if sha:
                commit_data["sha"] = sha
            
            # Create/update file
            put_response = requests.put(get_url, headers=headers, json=commit_data)
            
            if put_response.status_code in [200, 201]:
                logger.info(f"✅ Successfully deployed to GitHub Pages")
                
                # Generate Pages URL
                username = repo.split('/')[0]
                repo_name = repo.split('/')[1]
                pages_url = f"https://{username}.github.io/{repo_name}/{file_path}"
                logger.info(f"🌐 Installer URL: {pages_url}")
                
                return True
            else:
                logger.error(f"Failed to deploy: {put_response.status_code} - {put_response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Deployment error: {e}")
            return False

def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(description="Generate LM Studio installers from JSON configuration")
    parser.add_argument("config", help="Path to JSON configuration file")
    parser.add_argument("-o", "--output", help="Output HTML file path")
    parser.add_argument("--deploy", action="store_true", help="Deploy to GitHub Pages after generation")
    parser.add_argument("--validate-only", action="store_true", help="Only validate configuration without generating")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        generator = JSONInstallerGenerator(args.config)
        
        if args.validate_only:
            logger.info("✅ Configuration is valid")
            return
        
        # Generate installer
        installer_path = generator.generate_installer(args.output)
        
        # Deploy if requested
        if args.deploy:
            success = generator.deploy_to_github(installer_path)
            if not success:
                exit(1)
        
        logger.info("🎉 Process completed successfully")
        
    except Exception as e:
        logger.error(f"Error: {e}")
        exit(1)

if __name__ == "__main__":
    main()