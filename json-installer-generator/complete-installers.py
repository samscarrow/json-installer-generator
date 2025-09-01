#!/usr/bin/env python3
"""
Generate complete, ready-to-run LM Studio MCP installers
Each installer provides everything needed to run immediately
"""

import json
import os
from pathlib import Path

def create_complete_configs():
    """Create configurations that provide everything needed to run"""
    
    configs = {
        # 1. GitHub Direct Install (UVX) - No local setup needed
        "github-direct.json": {
            "name": "LM Studio MCP (GitHub Direct)",
            "description": "Install directly from GitHub using UVX - no local setup required",
            "version": "2.0.0",
            "author": {
                "name": "Sam Scarrow",
                "email": "sam@scarrow.io"
            },
            "server": {
                "type": "stdio",
                "command": "uvx",
                "args": ["https://github.com/samscarrow/lmstudio-mcp-consolidated"],
                "env": {
                    "LMSTUDIO_API_BASE": "http://localhost:1234/v1"
                }
            },
            "deployment": {
                "github": {
                    "repository": "samscarrow/mcp-servers-lmstudio",
                    "branch": "gh-pages"
                },
                "output": {
                    "filename": "github-direct-installer.html",
                    "template": "modern",
                    "theme": {
                        "primary_color": "#28a745",
                        "secondary_color": "#20c997"
                    }
                }
            },
            "features": {
                "prerequisites": [
                    {
                        "name": "Python 3.8+ (with uvx)",
                        "check_command": "uvx --version",
                        "install_url": "https://github.com/astral-sh/uv",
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
                        "content": "✅ Ready to use! This installs directly from GitHub with no local setup required.",
                        "description": "Success message"
                    }
                ]
            },
            "metadata": {
                "tags": ["github-direct", "uvx", "zero-setup"],
                "category": "ai",
                "license": "MIT"
            }
        },
        
        # 2. Docker Install - Complete containerized solution
        "docker-complete.json": {
            "name": "LM Studio MCP (Docker)",
            "description": "Containerized MCP server - complete isolation with Docker",
            "version": "2.0.0",
            "author": {
                "name": "Sam Scarrow",
                "email": "sam@scarrow.io"
            },
            "server": {
                "type": "stdio",
                "command": "docker",
                "args": [
                    "run", "-i", "--rm", "--network=host",
                    "--name", "lmstudio-mcp-server",
                    "-e", "LMSTUDIO_API_BASE=http://localhost:1234/v1",
                    "ghcr.io/samscarrow/lmstudio-mcp:latest"
                ]
            },
            "deployment": {
                "github": {
                    "repository": "samscarrow/mcp-servers-lmstudio",
                    "branch": "gh-pages"
                },
                "output": {
                    "filename": "docker-installer.html",
                    "template": "modern",
                    "theme": {
                        "primary_color": "#0066cc",
                        "secondary_color": "#0052a3"
                    }
                }
            },
            "features": {
                "prerequisites": [
                    {
                        "name": "Docker Desktop",
                        "check_command": "docker --version",
                        "install_url": "https://docker.com/get-started",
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
                        "content": "🐳 Container ready! The Docker image contains everything needed to run.",
                        "description": "Docker success message"
                    }
                ]
            },
            "metadata": {
                "tags": ["docker", "containerized", "isolated"],
                "category": "ai",
                "license": "MIT"
            }
        },
        
        # 3. One-line installer script
        "one-line-install.json": {
            "name": "LM Studio MCP (One-Line Install)",
            "description": "Automated installer script that sets up everything for you",
            "version": "2.0.0",
            "author": {
                "name": "Sam Scarrow", 
                "email": "sam@scarrow.io"
            },
            "server": {
                "type": "stdio",
                "command": "/bin/bash",
                "args": [
                    "-c",
                    "curl -fsSL https://raw.githubusercontent.com/samscarrow/lmstudio-mcp-consolidated/main/install.sh | bash && ~/.local/bin/lmstudio-mcp"
                ]
            },
            "deployment": {
                "github": {
                    "repository": "samscarrow/mcp-servers-lmstudio",
                    "branch": "gh-pages"
                },
                "output": {
                    "filename": "one-line-installer.html",
                    "template": "modern",
                    "theme": {
                        "primary_color": "#ff6b6b",
                        "secondary_color": "#ee5a52"
                    }
                }
            },
            "features": {
                "prerequisites": [
                    {
                        "name": "bash/curl",
                        "check_command": "curl --version",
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
                        "content": "⚡ Auto-installer will download and set up everything automatically!",
                        "description": "Auto-install message"
                    }
                ]
            },
            "metadata": {
                "tags": ["auto-install", "one-line", "script"],
                "category": "ai",
                "license": "MIT"
            }
        },
        
        # 4. Local development install with absolute paths
        "local-development.json": {
            "name": "LM Studio MCP (Local Development)",
            "description": "For developers who want to run and modify the source code locally",
            "version": "2.0.0",
            "author": {
                "name": "Sam Scarrow",
                "email": "sam@scarrow.io"
            },
            "server": {
                "type": "stdio",
                "command": "python3",
                "args": [
                    "-c",
                    "import subprocess, os; os.chdir(os.path.expanduser('~/lmstudio-mcp')); subprocess.run([os.sys.executable, 'lmstudio_bridge.py'])"
                ],
                "env": {
                    "LMSTUDIO_API_BASE": "http://localhost:1234/v1",
                    "LOG_LEVEL": "DEBUG"
                }
            },
            "deployment": {
                "github": {
                    "repository": "samscarrow/mcp-servers-lmstudio", 
                    "branch": "gh-pages"
                },
                "output": {
                    "filename": "local-dev-installer.html",
                    "template": "modern",
                    "theme": {
                        "primary_color": "#6f42c1",
                        "secondary_color": "#5a359a"
                    }
                }
            },
            "features": {
                "prerequisites": [
                    {
                        "name": "Git",
                        "check_command": "git --version",
                        "install_url": "https://git-scm.com",
                        "required": True
                    },
                    {
                        "name": "Python 3.7+",
                        "check_command": "python3 --version", 
                        "install_url": "https://python.org",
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
                        "content": "🔧 First clone the repo: git clone https://github.com/samscarrow/lmstudio-mcp-consolidated ~/lmstudio-mcp",
                        "description": "Setup instructions"
                    },
                    {
                        "type": "message",
                        "content": "📦 Then install deps: cd ~/lmstudio-mcp && pip install -r requirements.txt",
                        "description": "Dependencies"
                    }
                ]
            },
            "metadata": {
                "tags": ["development", "local", "source-code"],
                "category": "ai",
                "license": "MIT"
            }
        },
        
        # 5. NPX/Node.js version (if available)
        "npx-install.json": {
            "name": "LM Studio MCP (NPX)",
            "description": "Install via NPX for Node.js users - one command setup",
            "version": "2.0.0",
            "author": {
                "name": "Sam Scarrow",
                "email": "sam@scarrow.io"
            },
            "server": {
                "type": "stdio", 
                "command": "npx",
                "args": ["lmstudio-mcp-server@latest"],
                "env": {
                    "LMSTUDIO_API_BASE": "http://localhost:1234/v1"
                }
            },
            "deployment": {
                "github": {
                    "repository": "samscarrow/mcp-servers-lmstudio",
                    "branch": "gh-pages"
                },
                "output": {
                    "filename": "npx-installer.html",
                    "template": "modern",
                    "theme": {
                        "primary_color": "#339933",
                        "secondary_color": "#2d7d32"
                    }
                }
            },
            "features": {
                "prerequisites": [
                    {
                        "name": "Node.js 16+",
                        "check_command": "node --version",
                        "install_url": "https://nodejs.org",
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
                        "content": "📦 NPX will download and run the latest version automatically!",
                        "description": "NPX message"
                    }
                ]
            },
            "metadata": {
                "tags": ["nodejs", "npx", "javascript"],
                "category": "ai", 
                "license": "MIT"
            }
        }
    }
    
    return configs

def generate_all_installers():
    """Generate all complete installer configurations"""
    from json_installer_generator import JSONInstallerGenerator
    
    configs = create_complete_configs()
    generated_urls = []
    
    print("🚀 Generating complete, ready-to-run installers...")
    print("=" * 60)
    
    for config_name, config_data in configs.items():
        print(f"\n📝 Creating {config_name}...")
        
        # Write config file
        with open(config_name, 'w') as f:
            json.dump(config_data, f, indent=2)
        
        try:
            # Generate installer
            generator = JSONInstallerGenerator(config_name)
            installer_path = generator.generate_installer()
            
            # Deploy if token available
            if os.getenv('GITHUB_TOKEN'):
                from github_deployer import DeploymentManager
                manager = DeploymentManager(config_data)
                success, url = manager.deploy_installer(installer_path)
                
                if success:
                    generated_urls.append((config_data['name'], url))
                    print(f"✅ Deployed: {url}")
                else:
                    print(f"❌ Deployment failed for {config_name}")
            else:
                print(f"✅ Generated locally: {installer_path}")
                
        except Exception as e:
            print(f"❌ Error processing {config_name}: {e}")
    
    return generated_urls

def create_installer_index(urls):
    """Create an index page with all the installers"""
    
    index_html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LM Studio MCP Installers</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 1000px;
            margin: 0 auto;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: white;
        }}
        
        .header {{
            text-align: center;
            margin-bottom: 50px;
        }}
        
        .header h1 {{
            font-size: 3rem;
            margin-bottom: 20px;
        }}
        
        .installers-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 30px;
        }}
        
        .installer-card {{
            background: rgba(255, 255, 255, 0.95);
            color: #333;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            transition: transform 0.3s ease;
        }}
        
        .installer-card:hover {{
            transform: translateY(-5px);
        }}
        
        .installer-icon {{
            font-size: 3rem;
            margin-bottom: 20px;
            text-align: center;
        }}
        
        .installer-title {{
            font-size: 1.5rem;
            font-weight: 700;
            margin-bottom: 15px;
            color: #1a1a1a;
        }}
        
        .installer-description {{
            margin-bottom: 25px;
            color: #666;
            line-height: 1.6;
        }}
        
        .install-btn {{
            display: inline-block;
            width: 100%;
            padding: 15px 30px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            text-decoration: none;
            border-radius: 12px;
            text-align: center;
            font-weight: 600;
            transition: all 0.3s ease;
        }}
        
        .install-btn:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 24px rgba(0,0,0,0.2);
        }}
        
        .tags {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 15px;
        }}
        
        .tag {{
            background: #e5e7eb;
            color: #374151;
            padding: 4px 10px;
            border-radius: 12px;
            font-size: 0.8rem;
        }}
        
        .footer {{
            text-align: center;
            margin-top: 50px;
            opacity: 0.8;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🚀 LM Studio MCP Installers</h1>
        <p>Choose your preferred installation method - all provide everything needed to run!</p>
    </div>
    
    <div class="installers-grid">'''
    
    installer_info = [
        {
            "name": "GitHub Direct",
            "icon": "📦",
            "description": "Install directly from GitHub using UVX - no local setup required",
            "tags": ["zero-setup", "uvx", "recommended"],
            "url": f"https://samscarrow.github.io/mcp-servers-lmstudio/github-direct-installer.html"
        },
        {
            "name": "Docker",
            "icon": "🐳", 
            "description": "Containerized solution with complete isolation",
            "tags": ["docker", "isolated", "production"],
            "url": f"https://samscarrow.github.io/mcp-servers-lmstudio/docker-installer.html"
        },
        {
            "name": "One-Line Install",
            "icon": "⚡",
            "description": "Automated script that sets up everything",
            "tags": ["auto-install", "script", "fast"],
            "url": f"https://samscarrow.github.io/mcp-servers-lmstudio/one-line-installer.html"
        },
        {
            "name": "Local Development",
            "icon": "🔧",
            "description": "For developers who want to modify source code",
            "tags": ["development", "source", "customizable"],
            "url": f"https://samscarrow.github.io/mcp-servers-lmstudio/local-dev-installer.html"
        },
        {
            "name": "NPX Install",
            "icon": "📦",
            "description": "For Node.js users - one command setup",
            "tags": ["nodejs", "npm", "javascript"],
            "url": f"https://samscarrow.github.io/mcp-servers-lmstudio/npx-installer.html"
        }
    ]
    
    for installer in installer_info:
        index_html += f'''
        <div class="installer-card">
            <div class="installer-icon">{installer["icon"]}</div>
            <div class="installer-title">{installer["name"]}</div>
            <div class="installer-description">{installer["description"]}</div>
            <a href="{installer["url"]}" class="install-btn">
                Install with {installer["name"]}
            </a>
            <div class="tags">
                {"".join(f'<span class="tag">{tag}</span>' for tag in installer["tags"])}
            </div>
        </div>'''
    
    index_html += '''
    </div>
    
    <div class="footer">
        <p>All installers provide complete, ready-to-run configurations</p>
        <p><small>Generated by JSON Installer Generator</small></p>
    </div>
</body>
</html>'''
    
    return index_html

if __name__ == "__main__":
    # Generate all complete installers
    urls = generate_all_installers()
    
    # Create index page
    index_content = create_installer_index(urls)
    
    with open("installer-index.html", "w") as f:
        f.write(index_content)
    
    print(f"\n🎉 Generated {len(urls)} complete installers!")
    print("📄 Created installer-index.html")
    
    if urls:
        print("\n🌐 Deployed installers:")
        for name, url in urls:
            print(f"   • {name}: {url}")