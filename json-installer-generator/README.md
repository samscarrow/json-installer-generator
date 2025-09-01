# JSON Installer Generator

A powerful tool for generating one-click LM Studio MCP installers from JSON configuration files and automatically deploying them to GitHub Pages.

## Features

- 🚀 **JSON-driven configuration** - Define your installer with a simple JSON file
- 🎨 **Multiple templates** - Modern, minimal, and enterprise design options  
- 🔧 **Schema validation** - Built-in validation ensures configuration correctness
- 📦 **One-click deployment** - Automatic GitHub Pages deployment
- 🛡️ **GitHub integration** - Seamless repository management and Pages setup
- 📊 **Analytics support** - Google Analytics integration for tracking
- 🎯 **Prerequisites checking** - Define and display installation requirements

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create your configuration** (see `example_config.json`):
   ```json
   {
     "name": "My LM Studio MCP Server",
     "description": "A powerful MCP server for LM Studio",
     "server": {
       "type": "stdio",
       "command": "python3",
       "args": ["/path/to/my_server.py"]
     },
     "deployment": {
       "github": {
         "repository": "username/repo-name"
       }
     }
   }
   ```

3. **Generate and deploy:**
   ```bash
   python json_installer_generator.py my_config.json --deploy
   ```

## Configuration Schema

The configuration uses a comprehensive JSON schema with the following sections:

### Required Fields
- `name`: Display name for the installer
- `description`: Description of functionality  
- `server`: MCP server configuration (stdio or SSE)
- `deployment.github.repository`: Target GitHub repository

### Server Configuration

**stdio server:**
```json
{
  "server": {
    "type": "stdio", 
    "command": "python3",
    "args": ["/path/to/server.py"],
    "env": {
      "API_KEY": "value"
    }
  }
}
```

**SSE server:**
```json
{
  "server": {
    "type": "sse",
    "url": "https://api.example.com/mcp",
    "headers": {
      "Authorization": "Bearer token"
    }
  }
}
```

### Deployment Options

```json
{
  "deployment": {
    "github": {
      "repository": "owner/repo",
      "branch": "gh-pages",
      "path": "installers", 
      "token_env": "GITHUB_TOKEN"
    },
    "output": {
      "filename": "custom-installer.html",
      "template": "modern",
      "theme": {
        "primary_color": "#667eea",
        "secondary_color": "#764ba2"
      }
    }
  }
}
```

### Optional Features

```json
{
  "features": {
    "prerequisites": [
      {
        "name": "Python 3.7+",
        "check_command": "python3 --version",
        "install_url": "https://python.org",
        "required": true
      }
    ],
    "post_install": [
      {
        "type": "message",
        "content": "🎉 Installation complete!",
        "description": "Success message"
      }
    ],
    "analytics": {
      "tracking_id": "G-XXXXXXXXXX",
      "events": ["install_attempt", "install_success"]
    }
  }
}
```

## Command Line Usage

```bash
# Generate installer only
python json_installer_generator.py config.json

# Generate and deploy to GitHub Pages  
python json_installer_generator.py config.json --deploy

# Specify custom output path
python json_installer_generator.py config.json -o custom-installer.html

# Validate configuration without generating
python json_installer_generator.py config.json --validate-only

# Verbose output
python json_installer_generator.py config.json -v --deploy
```

## GitHub Pages Setup

The tool automatically handles GitHub Pages setup:

1. **Repository Access** - Validates access to target repository
2. **Branch Creation** - Creates `gh-pages` branch if needed  
3. **Pages Activation** - Enables GitHub Pages on the repository
4. **Index Generation** - Creates landing page for installers
5. **File Deployment** - Uploads installer with proper commit messages

### Required GitHub Token

Set up a GitHub Personal Access Token with `repo` permissions:

```bash
export GITHUB_TOKEN=ghp_xxxxxxxxxxxx
```

Or specify a different environment variable in your config:

```json
{
  "deployment": {
    "github": {
      "token_env": "MY_GITHUB_TOKEN"
    }
  }
}
```

## Templates

### Modern Template (Default)
- Beautiful gradient design
- Responsive layout
- Prerequisites display
- Analytics integration
- Metadata showcase

### Minimal Template  
- Clean, simple design
- Fast loading
- Basic functionality
- Lightweight output

### Enterprise Template (Planned)
- Professional styling
- Advanced features
- Compliance information
- Audit trails

## File Structure

```
json-installer-generator/
├── json_installer_generator.py  # Main generator script
├── github_deployer.py          # GitHub Pages deployment
├── installer_schema.json       # Configuration schema
├── example_config.json         # Example configuration
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Integration with Existing Projects

To integrate with existing LM Studio MCP projects:

1. Copy the generator files to your project
2. Create a configuration JSON file
3. Add deployment to your CI/CD pipeline:

```yaml
# GitHub Actions example
- name: Deploy Installer
  run: |
    python json_installer_generator.py installer_config.json --deploy
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

## Advanced Features

### Custom Themes
Define custom colors and styling:
```json
{
  "deployment": {
    "output": {
      "theme": {
        "primary_color": "#ff6b6b",
        "secondary_color": "#4ecdc4",
        "background": "linear-gradient(45deg, #ff6b6b, #4ecdc4)"
      }
    }
  }
}
```

### Analytics Tracking
Monitor installer usage:
```json
{
  "features": {
    "analytics": {
      "tracking_id": "G-XXXXXXXXXX",
      "events": ["install_attempt", "install_success", "install_error"]
    }
  }
}
```

### Prerequisites Validation
Guide users through setup requirements:
```json
{
  "features": {
    "prerequisites": [
      {
        "name": "Docker",
        "check_command": "docker --version",
        "install_url": "https://docker.com/get-started",
        "required": false
      }
    ]
  }
}
```

## Troubleshooting

### Common Issues

**GitHub token errors:**
- Ensure token has `repo` permissions
- Check token environment variable name
- Verify repository access

**Schema validation fails:**
- Check JSON syntax with validator
- Review required fields in schema  
- Ensure proper nesting structure

**Deployment failures:**
- Verify repository exists
- Check GitHub Pages settings
- Review branch permissions

### Debug Mode

Run with verbose output for detailed information:
```bash
python json_installer_generator.py config.json --deploy -v
```

## Contributing

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality  
4. Update documentation
5. Submit pull request

## License

MIT License - see LICENSE file for details.

## Related Projects

- [LM Studio MCP](https://github.com/infinitimeless/LMStudio-MCP) - Original MCP server
- [MCP Framework](https://github.com/modelcontextprotocol/servers) - Official MCP servers
- [LM Studio](https://lmstudio.ai) - Local LLM runtime