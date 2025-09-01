# lmstudio-installer-gen

Generate one-click LM Studio MCP installers from JSON configuration files.

## Features

- 🚀 Generate beautiful HTML installers from JSON
- 🎨 Multiple templates (Modern, Minimal)
- 📦 Automatic deeplink generation for LM Studio
- 🌐 GitHub Pages deployment support
- 🔧 CLI with validation and testing
- 📝 JSON schema validation
- 🎯 Support for stdio and SSE server types

## Installation

```bash
cargo install lmstudio-installer-gen
```

## Quick Start

1. Create a sample configuration:
```bash
lmstudio-installer-gen init
```

2. Edit `installer-config.json` to customize your installer

3. Generate the installer:
```bash
lmstudio-installer-gen generate installer-config.json
```

4. (Optional) Deploy to GitHub Pages:
```bash
export GITHUB_TOKEN=your_token_here
lmstudio-installer-gen deploy your-installer.html --repo owner/repo
```

## Configuration Format

```json
{
  "name": "My LM Studio MCP Server",
  "description": "A powerful MCP server for LM Studio integration",
  "version": "1.0.0",
  "author": {
    "name": "Your Name",
    "email": "your.email@example.com",
    "url": "https://github.com/yourusername"
  },
  "server": {
    "type": "stdio",
    "command": "python3",
    "args": ["/path/to/your/server.py"],
    "env": {
      "LMSTUDIO_API_BASE": "http://localhost:1234/v1"
    }
  },
  "deployment": {
    "github": {
      "repository": "username/repository",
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
        "required": true
      }
    ],
    "post_install": [
      {
        "type": "message",
        "content": "🎉 Installation complete!"
      }
    ]
  },
  "metadata": {
    "tags": ["ai", "llm", "mcp"],
    "license": "MIT",
    "homepage": "https://github.com/yourusername/your-mcp-server"
  }
}
```

## CLI Commands

### Generate an installer
```bash
lmstudio-installer-gen generate config.json -o output.html
```

### Validate configuration
```bash
lmstudio-installer-gen validate config.json
```

### Deploy to GitHub Pages
```bash
lmstudio-installer-gen deploy installer.html --repo owner/repo
```

### Create sample config
```bash
lmstudio-installer-gen init
```

## Server Types

### Stdio Server
```json
{
  "server": {
    "type": "stdio",
    "command": "python3",
    "args": ["server.py"],
    "env": {
      "API_KEY": "value"
    }
  }
}
```

### SSE Server
```json
{
  "server": {
    "type": "sse",
    "url": "https://api.example.com/sse",
    "headers": {
      "Authorization": "Bearer token"
    }
  }
}
```

## Templates

- **Modern**: Beautiful gradient design with cards and animations
- **Minimal**: Clean, simple design focused on functionality

## License

MIT

## Author

Sam Scarrow <sam@scarrow.io>