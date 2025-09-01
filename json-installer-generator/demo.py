#!/usr/bin/env python3
"""
Complete demonstration of the JSON Installer Generator
Shows the full workflow from JSON config to deployed installer
"""

import os
import json
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def create_sample_configs():
    """Create sample configurations for different use cases"""
    
    configs = {
        "lmstudio-concurrent.json": {
            "name": "LM Studio Concurrent MCP",
            "description": "Advanced concurrent multi-agent MCP server with memory safety and async support",
            "version": "2.0.0",
            "author": {
                "name": "Sam Scarrow",
                "email": "sam@scarrow.io",
                "url": "https://github.com/samscarrow"
            },
            "server": {
                "type": "stdio",
                "command": "python3",
                "args": ["/path/to/lmstudio_bridge.py"],
                "env": {
                    "LMSTUDIO_API_BASE": "http://localhost:1234/v1",
                    "LOG_LEVEL": "INFO",
                    "MAX_CONCURRENT": "5"
                }
            },
            "deployment": {
                "github": {
                    "repository": "samscarrow/lmstudio-installers",
                    "branch": "gh-pages",
                    "path": "installers"
                },
                "output": {
                    "template": "modern",
                    "theme": {
                        "primary_color": "#667eea",
                        "secondary_color": "#764ba2"
                    }
                }
            },
            "features": {
                "prerequisites": [
                    {
                        "name": "Python 3.7+",
                        "check_command": "python3 --version",
                        "install_url": "https://python.org/downloads",
                        "required": True
                    },
                    {
                        "name": "LM Studio",
                        "install_url": "https://lmstudio.ai",
                        "required": True
                    }
                ],
                "post_install": [
                    {
                        "type": "message",
                        "content": "🎉 Installation complete! Start LM Studio and load a model to begin.",
                        "description": "Success message"
                    }
                ],
                "analytics": {
                    "tracking_id": "G-EXAMPLE123",
                    "events": ["install_attempt", "install_success"]
                }
            },
            "metadata": {
                "tags": ["ai", "llm", "concurrent", "async", "memory-safe"],
                "category": "ai",
                "license": "MIT",
                "homepage": "https://github.com/samscarrow/lmstudio-mcp",
                "documentation": "https://github.com/samscarrow/lmstudio-mcp/blob/main/README.md"
            }
        },
        
        "minimal-server.json": {
            "name": "Simple MCP Server",
            "description": "A basic MCP server for LM Studio integration",
            "version": "1.0.0",
            "author": {
                "name": "Developer"
            },
            "server": {
                "type": "stdio",
                "command": "node",
                "args": ["server.js"]
            },
            "deployment": {
                "github": {
                    "repository": "user/repo"
                },
                "output": {
                    "template": "minimal"
                }
            },
            "metadata": {
                "tags": ["basic", "nodejs"],
                "category": "utility",
                "license": "MIT"
            }
        },
        
        "remote-sse.json": {
            "name": "Remote SSE MCP Server", 
            "description": "Connect to a remote MCP server via Server-Sent Events",
            "version": "1.0.0",
            "author": {
                "name": "Remote Services Inc"
            },
            "server": {
                "type": "sse",
                "url": "https://api.example.com/mcp/stream",
                "headers": {
                    "Authorization": "Bearer your-token-here",
                    "X-API-Version": "v1"
                }
            },
            "deployment": {
                "github": {
                    "repository": "company/mcp-installers"
                },
                "output": {
                    "template": "modern",
                    "theme": {
                        "primary_color": "#ff6b6b",
                        "secondary_color": "#4ecdc4"
                    }
                }
            },
            "features": {
                "prerequisites": [
                    {
                        "name": "Internet Connection",
                        "required": True
                    },
                    {
                        "name": "API Token",
                        "required": True
                    }
                ]
            },
            "metadata": {
                "tags": ["remote", "sse", "cloud"],
                "category": "integration",
                "license": "Commercial"
            }
        }
    }
    
    # Write config files
    for filename, config in configs.items():
        with open(filename, 'w') as f:
            json.dump(config, f, indent=2)
        logger.info(f"✅ Created sample config: {filename}")
    
    return list(configs.keys())

def demonstrate_generation(config_files):
    """Demonstrate installer generation for all configs"""
    from json_installer_generator import JSONInstallerGenerator
    
    logger.info("\n🚀 Demonstrating installer generation...")
    
    generated_files = []
    
    for config_file in config_files:
        try:
            logger.info(f"\n📝 Processing {config_file}...")
            
            generator = JSONInstallerGenerator(config_file)
            
            # Generate installer
            output_name = config_file.replace('.json', '-installer.html')
            installer_path = generator.generate_installer(output_name)
            generated_files.append(installer_path)
            
            # Show some stats
            with open(installer_path) as f:
                content = f.read()
            
            logger.info(f"📊 Generated {len(content):,} character installer")
            
            # Extract deeplink for demo
            deeplink = generator._generate_deeplink()
            logger.info(f"🔗 Deeplink: {deeplink[:80]}...")
            
        except Exception as e:
            logger.error(f"❌ Failed to process {config_file}: {e}")
    
    return generated_files

def demonstrate_validation():
    """Demonstrate configuration validation"""
    logger.info("\n🧪 Demonstrating validation...")
    
    # Create an invalid config
    invalid_config = {
        "name": "Incomplete Config",
        "description": "Missing required fields"
        # Missing server and deployment
    }
    
    with open("invalid-config.json", 'w') as f:
        json.dump(invalid_config, f, indent=2)
    
    try:
        from json_installer_generator import JSONInstallerGenerator
        generator = JSONInstallerGenerator("invalid-config.json")
        generator._generate_deeplink()  # This should fail
        logger.error("❌ Validation should have caught the error")
    except Exception as e:
        logger.info(f"✅ Validation properly caught error: {type(e).__name__}")
    
    # Clean up
    os.unlink("invalid-config.json")

def show_deployment_example():
    """Show how deployment would work (without actually deploying)"""
    logger.info("\n🚀 Deployment Example (simulation)...")
    
    logger.info("To deploy an installer to GitHub Pages, you would:")
    logger.info("1. Set up a GitHub repository for hosting installers")
    logger.info("2. Create a GitHub Personal Access Token with 'repo' permissions")
    logger.info("3. Set the token as an environment variable:")
    logger.info("   export GITHUB_TOKEN=ghp_xxxxxxxxxxxx")
    logger.info("4. Run the generator with --deploy flag:")
    logger.info("   python json_installer_generator.py config.json --deploy")
    logger.info("")
    logger.info("The tool will automatically:")
    logger.info("- Create/update the gh-pages branch")
    logger.info("- Enable GitHub Pages if not already enabled")
    logger.info("- Upload the installer with proper commit messages")
    logger.info("- Provide the GitHub Pages URL for sharing")

def create_integration_example():
    """Create an example of how to integrate with existing projects"""
    
    integration_script = '''#!/bin/bash
# Integration script for existing LM Studio MCP projects
# Add this to your CI/CD pipeline or run manually

# 1. Ensure the JSON config exists
if [ ! -f "installer_config.json" ]; then
    echo "❌ installer_config.json not found"
    echo "Create one using the schema in json-installer-generator/"
    exit 1
fi

# 2. Generate and deploy installer
python json-installer-generator/json_installer_generator.py \\
    installer_config.json \\
    --deploy \\
    --verbose

# 3. Update README with installer link (optional)
if [ $? -eq 0 ]; then
    echo "✅ Installer deployed successfully"
    echo "Add the GitHub Pages link to your README.md"
else
    echo "❌ Deployment failed"
    exit 1
fi
'''
    
    with open("integrate_installer.sh", 'w') as f:
        f.write(integration_script)
    
    os.chmod("integrate_installer.sh", 0o755)
    logger.info("✅ Created integration script: integrate_installer.sh")

def main():
    """Run the complete demonstration"""
    logger.info("🎯 JSON Installer Generator - Complete Demonstration")
    logger.info("="*60)
    
    # Create sample configurations
    config_files = create_sample_configs()
    
    # Demonstrate validation
    demonstrate_validation()
    
    # Generate installers
    generated_files = demonstrate_generation(config_files)
    
    # Show deployment info
    show_deployment_example()
    
    # Create integration example
    create_integration_example()
    
    # Summary
    logger.info("\n" + "="*60)
    logger.info("🎉 Demonstration Complete!")
    logger.info("="*60)
    logger.info(f"📁 Generated {len(generated_files)} installer files:")
    for file_path in generated_files:
        logger.info(f"   - {file_path}")
    
    logger.info(f"\n📁 Created {len(config_files)} sample configurations:")
    for config_file in config_files:
        logger.info(f"   - {config_file}")
    
    logger.info("\n🚀 Next Steps:")
    logger.info("1. Customize the JSON configurations for your MCP servers")
    logger.info("2. Set up GitHub repository and token for deployment")
    logger.info("3. Run: python json_installer_generator.py your-config.json --deploy")
    logger.info("4. Share the GitHub Pages URL with users")
    
    logger.info("\n📖 For more information, see README.md")

if __name__ == "__main__":
    main()