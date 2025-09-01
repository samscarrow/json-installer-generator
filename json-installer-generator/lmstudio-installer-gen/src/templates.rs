pub const MODERN_TEMPLATE: &str = r#"<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Install {{ name }} - LM Studio MCP</title>
    <meta name="description" content="{{ description }}">
    <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='0.9em' font-size='90'>🚀</text></svg>">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: {{ background | default(value="linear-gradient(135deg, #667eea 0%, #764ba2 100%)") }};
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
            background: {{ primary_color }};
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
            background: linear-gradient(135deg, {{ primary_color }} 0%, {{ secondary_color }} 100%);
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
        
        {% if prerequisites %}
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
        {% endif %}
        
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
        
        {% if tags or license or homepage or documentation or support %}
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
            color: {{ primary_color }};
            text-decoration: none;
        }
        {% endif %}
        
        {% if post_install_messages %}
        .success-message {
            background: linear-gradient(135deg, #f0fdf4 0%, #f7fef7 100%);
            border: 1px solid #bbf7d0;
            color: #166534;
            padding: 20px;
            border-radius: 12px;
            margin: 16px 0;
            font-size: 0.95rem;
        }
        {% endif %}
        
        {% if tags %}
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
        {% endif %}
        
        .warning {
            background: linear-gradient(135deg, #fef2f2 0%, #fef7f7 100%);
            border: 1px solid #fecaca;
            color: #991b1b;
            padding: 20px;
            border-radius: 12px;
            margin: 24px 0;
            font-size: 0.95rem;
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
    {% if tracking_id %}
    <script async src="https://www.googletagmanager.com/gtag/js?id={{ tracking_id }}"></script>
    <script>
        window.dataLayer = window.dataLayer || [];
        function gtag(){dataLayer.push(arguments);}
        gtag('js', new Date());
        gtag('config', '{{ tracking_id }}');
        
        function trackEvent(eventName) {
            gtag('event', eventName, {
                'event_category': 'MCP_Installer',
                'event_label': '{{ name }}'
            });
        }
    </script>
    {% endif %}
</head>
<body>
    <div class="container">
        <div class="card">
            <div class="icon">🚀</div>
            <h1>{{ name }}</h1>
            {% if version %}
            <span class="version">v{{ version }}</span>
            {% endif %}
            
            <p class="description">{{ description }}</p>
            
            {% if author_name %}
            <div style="margin: 16px 0; color: #666;">
                by {% if author_url %}<a href="{{ author_url }}" style="color: {{ primary_color }}; text-decoration: none;">{{ author_name }}</a>{% else %}{{ author_name }}{% endif %}
            </div>
            {% endif %}
            
            <div class="install-section">
                <a href="{{ deeplink }}" class="install-btn" {% if tracking_id %}onclick="trackEvent('install_attempt')"{% endif %}>
                    📦 Install in LM Studio
                </a>
            </div>
            
            {% if prerequisites %}
            <div class="prerequisites">
                <h3>📋 Prerequisites</h3>
                {% for prereq in prerequisites %}
                <div class="prereq-item">
                    <span class="prereq-icon">{% if prereq.required %}⚠️{% else %}💡{% endif %}</span>
                    <div>
                        <strong>{{ prereq.name }}</strong>
                        {% if prereq.install_url %}
                        - <a href="{{ prereq.install_url }}" target="_blank" style="color: {{ primary_color }};">Install</a>
                        {% endif %}
                    </div>
                </div>
                {% endfor %}
            </div>
            {% endif %}
            
            <div class="config-section">
                <h3>⚙️ Configuration</h3>
                <div class="config-code">{{ config_json }}</div>
            </div>
            
            {% if post_install_messages %}
            <div class="success-message">
                {% for message in post_install_messages %}
                <div>{{ message }}</div>
                {% endfor %}
            </div>
            {% endif %}
            
            {% if tags or license or homepage or documentation or support %}
            <div class="metadata">
                {% if license %}
                <div class="metadata-item">
                    <span class="metadata-label">License</span>
                    <span class="metadata-value">{{ license }}</span>
                </div>
                {% endif %}
                
                {% if homepage %}
                <div class="metadata-item">
                    <span class="metadata-label">Homepage</span>
                    <span class="metadata-value"><a href="{{ homepage }}" target="_blank">Visit</a></span>
                </div>
                {% endif %}
                
                {% if documentation %}
                <div class="metadata-item">
                    <span class="metadata-label">Docs</span>
                    <span class="metadata-value"><a href="{{ documentation }}" target="_blank">Read</a></span>
                </div>
                {% endif %}
                
                {% if support %}
                <div class="metadata-item">
                    <span class="metadata-label">Support</span>
                    <span class="metadata-value"><a href="{{ support }}" target="_blank">Get Help</a></span>
                </div>
                {% endif %}
            </div>
            {% endif %}
            
            {% if tags %}
            <div class="tags">
                {% for tag in tags %}
                <span class="tag">{{ tag }}</span>
                {% endfor %}
            </div>
            {% endif %}
            
            <div class="warning">
                ⚠️ Only install MCP servers from trusted sources. This installer will modify your LM Studio configuration.
            </div>
        </div>
    </div>
</body>
</html>"#;

pub const MINIMAL_TEMPLATE: &str = r#"<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ name }} - LM Studio MCP</title>
    <style>
        body {
            font-family: system-ui, -apple-system, sans-serif;
            max-width: 600px;
            margin: 50px auto;
            padding: 20px;
            background: #f5f5f5;
        }
        .container {
            background: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            margin-bottom: 10px;
        }
        .description {
            color: #666;
            margin-bottom: 30px;
        }
        .install-btn {
            display: inline-block;
            padding: 12px 24px;
            background: {{ primary_color }};
            color: white;
            text-decoration: none;
            border-radius: 6px;
            font-weight: 500;
        }
        .install-btn:hover {
            opacity: 0.9;
        }
        .config {
            background: #f8f8f8;
            padding: 15px;
            border-radius: 4px;
            margin-top: 30px;
            font-family: monospace;
            font-size: 0.9em;
            overflow-x: auto;
        }
        .warning {
            background: #fff3cd;
            border: 1px solid #ffc107;
            color: #856404;
            padding: 10px;
            border-radius: 4px;
            margin-top: 20px;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>{{ name }}</h1>
        <p class="description">{{ description }}</p>
        
        <a href="{{ deeplink }}" class="install-btn">Install in LM Studio</a>
        
        <pre class="config">{{ config_json }}</pre>
        
        <div class="warning">
            ⚠️ Only install MCP servers from trusted sources.
        </div>
    </div>
</body>
</html>"#;