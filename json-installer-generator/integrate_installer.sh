#!/bin/bash
# Integration script for existing LM Studio MCP projects
# Add this to your CI/CD pipeline or run manually

# 1. Ensure the JSON config exists
if [ ! -f "installer_config.json" ]; then
    echo "❌ installer_config.json not found"
    echo "Create one using the schema in json-installer-generator/"
    exit 1
fi

# 2. Generate and deploy installer
python json-installer-generator/json_installer_generator.py \
    installer_config.json \
    --deploy \
    --verbose

# 3. Update README with installer link (optional)
if [ $? -eq 0 ]; then
    echo "✅ Installer deployed successfully"
    echo "Add the GitHub Pages link to your README.md"
else
    echo "❌ Deployment failed"
    exit 1
fi
