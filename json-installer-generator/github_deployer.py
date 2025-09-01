#!/usr/bin/env python3
"""
GitHub Pages Deployment Module
Handles automated deployment of installers to GitHub Pages
"""

import os
import json
import base64
import logging
import requests
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)

class GitHubDeployer:
    """Handle GitHub Pages deployment for installers"""
    
    def __init__(self, repo: str, token: Optional[str] = None):
        """Initialize GitHub deployer
        
        Args:
            repo: Repository in format owner/repo
            token: GitHub personal access token
        """
        self.repo = repo
        self.token = token or os.getenv("GITHUB_TOKEN")
        
        if not self.token:
            raise ValueError("GitHub token required for deployment")
        
        self.headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "JSON-Installer-Generator/1.0"
        }
        
        self.base_url = f"https://api.github.com/repos/{repo}"
        
    def check_repository_access(self) -> bool:
        """Check if repository exists and we have access"""
        response = requests.get(self.base_url, headers=self.headers)
        return response.status_code == 200
    
    def ensure_pages_enabled(self) -> bool:
        """Ensure GitHub Pages is enabled for the repository"""
        pages_url = f"{self.base_url}/pages"
        response = requests.get(pages_url, headers=self.headers)
        
        if response.status_code == 200:
            logger.info("GitHub Pages already enabled")
            return True
        elif response.status_code == 404:
            # Try to enable Pages
            logger.info("Enabling GitHub Pages...")
            pages_config = {
                "source": {
                    "branch": "gh-pages",
                    "path": "/"
                }
            }
            
            create_response = requests.post(pages_url, headers=self.headers, json=pages_config)
            if create_response.status_code == 201:
                logger.info("✅ GitHub Pages enabled")
                return True
            else:
                logger.error(f"Failed to enable GitHub Pages: {create_response.text}")
                return False
        else:
            logger.error(f"Error checking Pages status: {response.status_code}")
            return False
    
    def ensure_branch_exists(self, branch: str = "gh-pages") -> bool:
        """Ensure the target branch exists"""
        # Check if branch exists
        refs_url = f"{self.base_url}/git/refs/heads/{branch}"
        response = requests.get(refs_url, headers=self.headers)
        
        if response.status_code == 200:
            logger.info(f"Branch '{branch}' already exists")
            return True
        elif response.status_code == 404:
            # Create branch from main/master
            logger.info(f"Creating branch '{branch}'...")
            
            # Get main branch SHA
            main_ref_url = f"{self.base_url}/git/refs/heads/main"
            main_response = requests.get(main_ref_url, headers=self.headers)
            
            if main_response.status_code == 404:
                # Try master branch
                main_ref_url = f"{self.base_url}/git/refs/heads/master"
                main_response = requests.get(main_ref_url, headers=self.headers)
            
            if main_response.status_code != 200:
                logger.error("Cannot find main or master branch to create gh-pages from")
                return False
            
            main_sha = main_response.json()["object"]["sha"]
            
            # Create new branch
            create_data = {
                "ref": f"refs/heads/{branch}",
                "sha": main_sha
            }
            
            create_url = f"{self.base_url}/git/refs"
            create_response = requests.post(create_url, headers=self.headers, json=create_data)
            
            if create_response.status_code == 201:
                logger.info(f"✅ Branch '{branch}' created")
                return True
            else:
                logger.error(f"Failed to create branch: {create_response.text}")
                return False
        else:
            logger.error(f"Error checking branch: {response.status_code}")
            return False
    
    def get_file_info(self, path: str, branch: str = "gh-pages") -> Optional[Dict]:
        """Get file information if it exists"""
        file_url = f"{self.base_url}/contents/{path}"
        response = requests.get(file_url, headers=self.headers, params={"ref": branch})
        
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            return None
        else:
            logger.warning(f"Error getting file info: {response.status_code}")
            return None
    
    def deploy_file(self, file_path: str, content: str, target_path: str, 
                   branch: str = "gh-pages", commit_message: Optional[str] = None) -> bool:
        """Deploy a single file to GitHub Pages
        
        Args:
            file_path: Local file path
            content: File content as string
            target_path: Path in repository
            branch: Target branch
            commit_message: Custom commit message
            
        Returns:
            True if successful, False otherwise
        """
        if not commit_message:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            commit_message = f"Deploy installer: {os.path.basename(file_path)} ({timestamp})"
        
        # Get existing file info
        existing_file = self.get_file_info(target_path, branch)
        
        # Prepare commit data
        commit_data = {
            "message": commit_message,
            "content": base64.b64encode(content.encode()).decode(),
            "branch": branch
        }
        
        if existing_file:
            commit_data["sha"] = existing_file["sha"]
            logger.info(f"Updating existing file: {target_path}")
        else:
            logger.info(f"Creating new file: {target_path}")
        
        # Create/update file
        file_url = f"{self.base_url}/contents/{target_path}"
        response = requests.put(file_url, headers=self.headers, json=commit_data)
        
        if response.status_code in [200, 201]:
            logger.info(f"✅ Successfully deployed {target_path}")
            return True
        else:
            logger.error(f"Failed to deploy file: {response.status_code} - {response.text}")
            return False
    
    def deploy_multiple_files(self, files: List[Tuple[str, str, str]], 
                             branch: str = "gh-pages") -> bool:
        """Deploy multiple files in a single commit
        
        Args:
            files: List of (local_path, content, target_path) tuples
            branch: Target branch
            
        Returns:
            True if all files deployed successfully
        """
        success_count = 0
        
        for local_path, content, target_path in files:
            if self.deploy_file(local_path, content, target_path, branch):
                success_count += 1
        
        return success_count == len(files)
    
    def get_pages_url(self, file_path: str) -> str:
        """Generate the GitHub Pages URL for a deployed file"""
        owner, repo_name = self.repo.split('/')
        return f"https://{owner}.github.io/{repo_name}/{file_path}"
    
    def setup_pages_infrastructure(self) -> bool:
        """Set up GitHub Pages infrastructure (branch, pages, etc.)"""
        logger.info("Setting up GitHub Pages infrastructure...")
        
        # Check repository access
        if not self.check_repository_access():
            logger.error("Cannot access repository or repository doesn't exist")
            return False
        
        # Ensure gh-pages branch exists
        if not self.ensure_branch_exists("gh-pages"):
            return False
        
        # Ensure Pages is enabled
        if not self.ensure_pages_enabled():
            return False
        
        # Create basic index.html if it doesn't exist
        index_content = self._generate_index_page()
        index_exists = self.get_file_info("index.html", "gh-pages")
        
        if not index_exists:
            logger.info("Creating index page...")
            self.deploy_file("index.html", index_content, "index.html", "gh-pages", 
                           "Initialize GitHub Pages with installer index")
        
        logger.info("✅ GitHub Pages infrastructure ready")
        return True
    
    def _generate_index_page(self) -> str:
        """Generate a basic index page for the installers"""
        return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LM Studio MCP Installers</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: white;
        }}
        .card {{
            background: rgba(255, 255, 255, 0.95);
            color: #333;
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }}
        h1 {{
            text-align: center;
            margin-bottom: 30px;
        }}
        .installer-list {{
            margin-top: 30px;
        }}
        .installer-item {{
            background: #f8f9fa;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 15px;
            border-left: 4px solid #667eea;
        }}
        .installer-link {{
            color: #667eea;
            text-decoration: none;
            font-weight: 600;
        }}
        .installer-link:hover {{
            text-decoration: underline;
        }}
    </style>
</head>
<body>
    <div class="card">
        <h1>🚀 LM Studio MCP Installers</h1>
        <p>Welcome to the LM Studio MCP installer repository. This page hosts one-click installers for various MCP servers.</p>
        
        <div class="installer-list">
            <div class="installer-item">
                <h3>📦 Available Installers</h3>
                <p>Installers will appear here as they are deployed. Check the <code>/installers</code> directory for available installers.</p>
            </div>
        </div>
        
        <p><small>Generated automatically by JSON Installer Generator • Repository: {self.repo}</small></p>
    </div>
</body>
</html>'''

class DeploymentManager:
    """Manage the complete deployment workflow"""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize with configuration"""
        self.config = config
        self.github_config = config.get("deployment", {}).get("github", {})
        
        if not self.github_config:
            raise ValueError("GitHub deployment configuration required")
        
        self.deployer = GitHubDeployer(
            repo=self.github_config["repository"],
            token=os.getenv(self.github_config.get("token_env", "GITHUB_TOKEN"))
        )
    
    def deploy_installer(self, installer_path: str) -> Tuple[bool, Optional[str]]:
        """Deploy installer and return success status and URL
        
        Returns:
            Tuple of (success, url) where url is the GitHub Pages URL
        """
        try:
            # Setup infrastructure
            if not self.deployer.setup_pages_infrastructure():
                return False, None
            
            # Read installer content
            with open(installer_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Determine target path
            path_prefix = self.github_config.get("path", "installers")
            filename = os.path.basename(installer_path)
            target_path = f"{path_prefix}/{filename}" if path_prefix else filename
            
            # Deploy file
            branch = self.github_config.get("branch", "gh-pages")
            commit_message = f"Deploy installer: {self.config['name']} v{self.config.get('version', '1.0.0')}"
            
            success = self.deployer.deploy_file(
                installer_path, content, target_path, branch, commit_message
            )
            
            if success:
                url = self.deployer.get_pages_url(target_path)
                return True, url
            else:
                return False, None
                
        except Exception as e:
            logger.error(f"Deployment failed: {e}")
            return False, None

if __name__ == "__main__":
    # Example usage
    logging.basicConfig(level=logging.INFO)
    
    # Test deployment setup
    deployer = GitHubDeployer("samscarrow/lmstudio-installers")
    success = deployer.setup_pages_infrastructure()
    print(f"Setup successful: {success}")