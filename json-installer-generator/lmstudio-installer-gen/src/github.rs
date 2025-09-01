use anyhow::{bail, Context, Result};
use reqwest::{header, Client};
use serde::{Deserialize, Serialize};
use serde_json::json;

pub struct GitHubDeployer {
    client: Client,
    owner: String,
    repo: String,
    token: String,
}

#[derive(Debug, Serialize, Deserialize)]
struct GitHubContent {
    content: String,
    encoding: String,
    sha: Option<String>,
}

#[derive(Debug, Serialize, Deserialize)]
struct GitHubCommit {
    sha: String,
}

#[derive(Debug, Serialize, Deserialize)]
struct GitHubRef {
    #[serde(rename = "ref")]
    reference: String,
    object: GitHubCommit,
}

#[derive(Debug, Serialize, Deserialize)]
struct GitHubPages {
    url: String,
    status: Option<String>,
    cname: Option<String>,
    custom_404: bool,
    html_url: Option<String>,
    source: GitHubPagesSource,
}

#[derive(Debug, Serialize, Deserialize)]
struct GitHubPagesSource {
    branch: String,
    path: String,
}

impl GitHubDeployer {
    pub fn new(repository: String, token: String) -> Self {
        let parts: Vec<&str> = repository.split('/').collect();
        if parts.len() != 2 {
            panic!("Invalid repository format. Expected owner/repo");
        }
        
        let client = Client::new();
        
        GitHubDeployer {
            client,
            owner: parts[0].to_string(),
            repo: parts[1].to_string(),
            token,
        }
    }
    
    pub async fn setup_pages(&self, branch: &str) -> Result<()> {
        // Check if branch exists, create if not
        let branch_exists = self.branch_exists(branch).await?;
        
        if !branch_exists {
            println!("Creating branch: {}", branch);
            self.create_branch(branch).await?;
        }
        
        // Enable GitHub Pages if not already enabled
        let pages_enabled = self.is_pages_enabled().await?;
        
        if !pages_enabled {
            println!("Enabling GitHub Pages...");
            self.enable_pages(branch).await?;
        }
        
        Ok(())
    }
    
    pub async fn deploy_file(&self, filename: &str, content: &str, branch: &str) -> Result<String> {
        let path = format!("{}", filename);
        
        // Check if file exists and get SHA if it does
        let existing_sha = self.get_file_sha(&path, branch).await.ok();
        
        // Create or update file
        let url = format!(
            "https://api.github.com/repos/{}/{}/contents/{}",
            self.owner, self.repo, path
        );
        
        let content_base64 = base64::Engine::encode(
            &base64::engine::general_purpose::STANDARD,
            content.as_bytes()
        );
        
        let mut body = json!({
            "message": format!("Deploy installer: {}", filename),
            "content": content_base64,
            "branch": branch
        });
        
        if let Some(sha) = existing_sha {
            body["sha"] = json!(sha);
        }
        
        let response = self.client
            .put(&url)
            .header(header::AUTHORIZATION, format!("token {}", self.token))
            .header(header::USER_AGENT, "lmstudio-installer-gen")
            .header(header::ACCEPT, "application/vnd.github.v3+json")
            .json(&body)
            .send()
            .await?;
        
        if !response.status().is_success() {
            let error_text = response.text().await?;
            bail!("Failed to deploy file: {}", error_text);
        }
        
        // Return the GitHub Pages URL
        let pages_url = format!(
            "https://{}.github.io/{}/{}",
            self.owner, self.repo, filename
        );
        
        Ok(pages_url)
    }
    
    async fn branch_exists(&self, branch: &str) -> Result<bool> {
        let url = format!(
            "https://api.github.com/repos/{}/{}/git/refs/heads/{}",
            self.owner, self.repo, branch
        );
        
        let response = self.client
            .get(&url)
            .header(header::AUTHORIZATION, format!("token {}", self.token))
            .header(header::USER_AGENT, "lmstudio-installer-gen")
            .send()
            .await?;
        
        Ok(response.status().is_success())
    }
    
    async fn create_branch(&self, branch: &str) -> Result<()> {
        // Get default branch SHA
        let default_branch = self.get_default_branch().await?;
        let sha = self.get_branch_sha(&default_branch).await?;
        
        // Create new branch
        let url = format!(
            "https://api.github.com/repos/{}/{}/git/refs",
            self.owner, self.repo
        );
        
        let body = json!({
            "ref": format!("refs/heads/{}", branch),
            "sha": sha
        });
        
        let response = self.client
            .post(&url)
            .header(header::AUTHORIZATION, format!("token {}", self.token))
            .header(header::USER_AGENT, "lmstudio-installer-gen")
            .json(&body)
            .send()
            .await?;
        
        if !response.status().is_success() {
            let error_text = response.text().await?;
            bail!("Failed to create branch: {}", error_text);
        }
        
        // Create initial commit with index.html if branch is gh-pages
        if branch == "gh-pages" {
            let index_content = r#"<!DOCTYPE html>
<html>
<head>
    <title>LM Studio MCP Installers</title>
    <meta charset="UTF-8">
    <style>
        body { font-family: system-ui; max-width: 800px; margin: 50px auto; padding: 20px; }
        h1 { color: #333; }
        .installer { background: #f5f5f5; padding: 15px; margin: 10px 0; border-radius: 8px; }
        a { color: #667eea; text-decoration: none; }
        a:hover { text-decoration: underline; }
    </style>
</head>
<body>
    <h1>LM Studio MCP Installers</h1>
    <p>One-click installers for LM Studio MCP servers.</p>
</body>
</html>"#;
            
            self.deploy_file("index.html", index_content, branch).await?;
        }
        
        Ok(())
    }
    
    async fn get_default_branch(&self) -> Result<String> {
        let url = format!(
            "https://api.github.com/repos/{}/{}",
            self.owner, self.repo
        );
        
        let response = self.client
            .get(&url)
            .header(header::AUTHORIZATION, format!("token {}", self.token))
            .header(header::USER_AGENT, "lmstudio-installer-gen")
            .send()
            .await?;
        
        if !response.status().is_success() {
            bail!("Failed to get repository info");
        }
        
        let repo_info: serde_json::Value = response.json().await?;
        let default_branch = repo_info["default_branch"]
            .as_str()
            .context("Failed to get default branch")?
            .to_string();
        
        Ok(default_branch)
    }
    
    async fn get_branch_sha(&self, branch: &str) -> Result<String> {
        let url = format!(
            "https://api.github.com/repos/{}/{}/git/refs/heads/{}",
            self.owner, self.repo, branch
        );
        
        let response = self.client
            .get(&url)
            .header(header::AUTHORIZATION, format!("token {}", self.token))
            .header(header::USER_AGENT, "lmstudio-installer-gen")
            .send()
            .await?;
        
        if !response.status().is_success() {
            bail!("Failed to get branch SHA");
        }
        
        let ref_info: GitHubRef = response.json().await?;
        Ok(ref_info.object.sha)
    }
    
    async fn get_file_sha(&self, path: &str, branch: &str) -> Result<String> {
        let url = format!(
            "https://api.github.com/repos/{}/{}/contents/{}?ref={}",
            self.owner, self.repo, path, branch
        );
        
        let response = self.client
            .get(&url)
            .header(header::AUTHORIZATION, format!("token {}", self.token))
            .header(header::USER_AGENT, "lmstudio-installer-gen")
            .send()
            .await?;
        
        if !response.status().is_success() {
            bail!("File does not exist");
        }
        
        let file_info: serde_json::Value = response.json().await?;
        let sha = file_info["sha"]
            .as_str()
            .context("Failed to get file SHA")?
            .to_string();
        
        Ok(sha)
    }
    
    async fn is_pages_enabled(&self) -> Result<bool> {
        let url = format!(
            "https://api.github.com/repos/{}/{}/pages",
            self.owner, self.repo
        );
        
        let response = self.client
            .get(&url)
            .header(header::AUTHORIZATION, format!("token {}", self.token))
            .header(header::USER_AGENT, "lmstudio-installer-gen")
            .send()
            .await?;
        
        Ok(response.status().is_success())
    }
    
    async fn enable_pages(&self, branch: &str) -> Result<()> {
        let url = format!(
            "https://api.github.com/repos/{}/{}/pages",
            self.owner, self.repo
        );
        
        let body = json!({
            "source": {
                "branch": branch,
                "path": "/"
            },
            "build_type": "legacy"
        });
        
        let response = self.client
            .post(&url)
            .header(header::AUTHORIZATION, format!("token {}", self.token))
            .header(header::USER_AGENT, "lmstudio-installer-gen")
            .header(header::ACCEPT, "application/vnd.github.v3+json")
            .json(&body)
            .send()
            .await?;
        
        if !response.status().is_success() {
            let error_text = response.text().await?;
            bail!("Failed to enable GitHub Pages: {}", error_text);
        }
        
        Ok(())
    }
}