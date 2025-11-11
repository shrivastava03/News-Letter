#!/usr/bin/env python3
"""
Standalone Weekly Tech Newsletter Generator
Run this script to generate your newsletter - no MCP or desktop app needed!
Filters for ONLY tech-related content using keyword matching
"""

import feedparser
from datetime import datetime, timedelta
import json
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import re

# Load environment variables
load_dotenv()

# Tech RSS Feeds
TECH_FEEDS = {
    "Hacker News": "https://news.ycombinator.com/rss",
    "TechCrunch": "https://techcrunch.com/feed/",
    "Ars Technica": "https://feeds.arstechnica.com/arstechnica/index",
    "The Verge": "https://www.theverge.com/rss/index.xml",
    "MIT Tech Review": "https://www.technologyreview.com/feed/",
    "Dev.to": "https://dev.to/feed",
    "GitHub Blog": "https://github.blog/feed/",
    "Wired": "https://www.wired.com/feed/rss",
}

# Tech-related keywords to filter articles
TECH_KEYWORDS = {
    # Programming & Development
    'python', 'javascript', 'java', 'rust', 'golang', 'typescript', 'kotlin', 'swift',
    'programming', 'code', 'coding', 'developer', 'software', 'api', 'sdk',
    'framework', 'library', 'git', 'github', 'open source', 'repository',
    
    # AI & Machine Learning
    'ai', 'artificial intelligence', 'machine learning', 'deep learning', 'neural network',
    'gpt', 'llm', 'chatgpt', 'claude', 'gemini', 'copilot', 'openai', 'anthropic',
    'transformer', 'model', 'training', 'dataset', 'nlp', 'computer vision',
    
    # Cloud & Infrastructure
    'cloud', 'aws', 'azure', 'google cloud', 'kubernetes', 'docker', 'container',
    'microservices', 'serverless', 'devops', 'ci/cd', 'deployment',
    
    # Web & Mobile
    'web', 'browser', 'chrome', 'firefox', 'safari', 'react', 'vue', 'angular',
    'frontend', 'backend', 'fullstack', 'app', 'mobile', 'ios', 'android',
    'responsive', 'pwa', 'website',
    
    # Databases & Data
    'database', 'sql', 'nosql', 'postgres', 'mysql', 'mongodb', 'redis',
    'data', 'analytics', 'big data', 'data science', 'pandas', 'spark',
    
    # Security & Privacy
    'security', 'cybersecurity', 'encryption', 'vulnerability', 'breach', 'hack',
    'privacy', 'gdpr', 'authentication', 'authorization', 'ssl', 'tls',
    'zero-trust', 'firewall', 'malware', 'ransomware',
    
    # Hardware & Devices
    'chip', 'processor', 'cpu', 'gpu', 'nvidia', 'amd', 'intel', 'arm',
    'semiconductor', 'transistor', 'hardware', 'device', 'smartphone',
    'laptop', 'tablet', 'wearable', 'iot', 'sensor',
    
    # Blockchain & Crypto
    'blockchain', 'cryptocurrency', 'bitcoin', 'ethereum', 'web3', 'nft',
    'smart contract', 'defi', 'crypto', 'wallet',
    
    # Emerging Tech
    'quantum', 'quantum computing', 'vr', 'ar', 'virtual reality', 'augmented reality',
    'metaverse', '5g', '6g', 'robotics', 'automation', 'drone',
    'autonomous', 'self-driving', 'ev', 'electric vehicle',
    
    # Tech Companies & Products
    'apple', 'google', 'microsoft', 'meta', 'facebook', 'amazon', 'netflix',
    'tesla', 'spacex', 'nvidia', 'openai', 'anthropic', 'startup', 'tech company',
    
    # Software & Tools
    'linux', 'windows', 'macos', 'ubuntu', 'vscode', 'ide', 'editor',
    'terminal', 'cli', 'gui', 'operating system', 'os',
    
    # Internet & Networking
    'internet', 'network', 'wifi', 'bandwidth', 'latency', 'cdn',
    'dns', 'http', 'https', 'protocol', 'tcp', 'ip',
    
    # Tech Industry
    'tech', 'technology', 'innovation', 'launch', 'release', 'update',
    'version', 'beta', 'alpha', 'patch', 'bug fix', 'feature',
}

# Words to EXCLUDE (non-tech topics)
EXCLUDE_KEYWORDS = {
    'politics', 'election', 'congress', 'senate', 'president', 'government',
    'sports', 'football', 'basketball', 'soccer', 'baseball',
    'entertainment', 'celebrity', 'movie', 'film', 'music', 'album',
    'fashion', 'style', 'clothing', 'recipe', 'cooking', 'food',
    'weather', 'climate' # unless combined with tech
}

def is_tech_related(title, summary):
    """
    Determine if an article is tech-related based on keywords
    Returns True if article contains tech keywords and no exclude keywords
    """
    text = (title + " " + summary).lower()
    
    # Check for excluded topics first
    for exclude_word in EXCLUDE_KEYWORDS:
        if exclude_word in text:
            # Exception: climate tech is okay
            if exclude_word == 'climate' and any(word in text for word in ['tech', 'technology', 'startup', 'innovation']):
                continue
            return False
    
    # Check for tech keywords
    tech_score = 0
    for keyword in TECH_KEYWORDS:
        if keyword in text:
            tech_score += 1
            if tech_score >= 2:  # At least 2 tech keywords = strong tech relevance
                return True
    
    # Single keyword is okay if it's a strong indicator
    strong_keywords = {'ai', 'software', 'programming', 'developer', 'tech', 'technology', 
                      'startup', 'app', 'code', 'api', 'cloud', 'security', 'chip'}
    if tech_score >= 1:
        for keyword in strong_keywords:
            if keyword in text:
                return True
    
    return False

def fetch_articles(days=7):
    """Fetch articles from RSS feeds from the past N days"""
    print(f"📡 Fetching articles from the past {days} days...")
    
    cutoff_date = datetime.now() - timedelta(days=days)
    all_articles = []
    filtered_count = 0
    
    for source, feed_url in TECH_FEEDS.items():
        try:
            print(f"  → Fetching from {source}...")
            feed = feedparser.parse(feed_url)
            source_count = 0
            source_filtered = 0
            
            for entry in feed.entries:
                # Parse publication date
                pub_date = None
                if hasattr(entry, 'published_parsed') and entry.published_parsed:
                    pub_date = datetime(*entry.published_parsed[:6])
                elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                    pub_date = datetime(*entry.updated_parsed[:6])
                
                # Filter by date
                if pub_date and pub_date >= cutoff_date:
                    title = entry.get('title', 'No title')
                    summary = entry.get('summary', entry.get('description', ''))
                    
                    # Filter for tech-related content
                    if is_tech_related(title, summary):
                        article = {
                            "source": source,
                            "title": title,
                            "link": entry.get('link', ''),
                            "published": pub_date.strftime("%Y-%m-%d %H:%M"),
                            "summary": summary[:300]
                        }
                        all_articles.append(article)
                        source_count += 1
                    else:
                        source_filtered += 1
            
            print(f"    ✓ Got {source_count} tech articles (filtered {source_filtered} non-tech)")
            filtered_count += source_filtered
                    
        except Exception as e:
            print(f"  ⚠️  Error fetching {source}: {e}")
            continue
    
    # Sort by date (newest first)
    all_articles.sort(key=lambda x: x['published'], reverse=True)
    
    print(f"\n✅ Found {len(all_articles)} tech articles (filtered out {filtered_count} non-tech articles)")
    return all_articles

def generate_html_newsletter(articles, title="Weekly Tech Digest"):
    """Generate beautiful HTML newsletter"""
    print(f"📝 Generating newsletter HTML...")
    
    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
            line-height: 1.6;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px 30px;
            border-radius: 12px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .header h1 {{
            margin: 0;
            font-size: 2.8em;
            font-weight: 700;
        }}
        .header .emoji {{
            font-size: 1.2em;
        }}
        .date {{
            opacity: 0.95;
            margin-top: 12px;
            font-size: 1.1em;
        }}
        .stats {{
            background: rgba(255,255,255,0.2);
            padding: 10px 15px;
            border-radius: 8px;
            margin-top: 15px;
            display: inline-block;
        }}
        .filter-note {{
            background: rgba(255,255,255,0.15);
            padding: 8px 12px;
            border-radius: 6px;
            margin-top: 10px;
            font-size: 0.9em;
        }}
        .section {{
            margin-bottom: 40px;
        }}
        .section-title {{
            font-size: 1.8em;
            color: #333;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 3px solid #667eea;
        }}
        .article {{
            background: white;
            padding: 25px;
            margin-bottom: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            transition: transform 0.2s, box-shadow 0.2s;
        }}
        .article:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        }}
        .article h2 {{
            margin-top: 0;
            color: #2d3748;
            font-size: 1.4em;
            line-height: 1.4;
        }}
        .article a {{
            color: #667eea;
            text-decoration: none;
            font-weight: 600;
        }}
        .article a:hover {{
            color: #764ba2;
            text-decoration: underline;
        }}
        .meta {{
            color: #718096;
            font-size: 0.9em;
            margin-bottom: 12px;
            display: flex;
            align-items: center;
            gap: 12px;
            flex-wrap: wrap;
        }}
        .source {{
            display: inline-block;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 4px 12px;
            border-radius: 14px;
            font-size: 0.85em;
            font-weight: 600;
        }}
        .date-badge {{
            color: #718096;
            font-size: 0.9em;
        }}
        .summary {{
            color: #4a5568;
            line-height: 1.7;
            font-size: 1em;
        }}
        .footer {{
            text-align: center;
            color: #718096;
            margin-top: 50px;
            padding: 30px;
            background: white;
            border-radius: 10px;
        }}
        .footer p {{
            margin: 5px 0;
        }}
        @media (max-width: 600px) {{
            body {{
                padding: 10px;
            }}
            .header h1 {{
                font-size: 2em;
            }}
            .article {{
                padding: 20px;
            }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1><span class="emoji">📰</span> {title}</h1>
        <div class="date">Week of {datetime.now().strftime('%B %d, %Y')}</div>
        <div class="stats">📊 {len(articles)} tech articles curated for you</div>
        <div class="filter-note">🎯 Filtered for tech-only content</div>
    </div>
"""
    
    # Group articles by source
    by_source = {}
    for article in articles:
        source = article.get('source', 'Unknown')
        if source not in by_source:
            by_source[source] = []
        by_source[source].append(article)
    
    # Add articles grouped by source
    for source, source_articles in sorted(by_source.items()):
        html += f"""
    <div class="section">
        <h2 class="section-title">{source} ({len(source_articles)} articles)</h2>
"""
        
        for article in source_articles[:5]:  # Top 5 per source
            summary = article.get('summary', 'No summary available')
            if len(summary) > 250:
                summary = summary[:250] + "..."
                
            html += f"""
        <div class="article">
            <h2><a href="{article.get('link', '#')}" target="_blank">{article.get('title', 'No title')}</a></h2>
            <div class="meta">
                <span class="source">{article.get('source', 'Unknown')}</span>
                <span class="date-badge">🗓️ {article.get('published', 'Unknown date')}</span>
            </div>
            <div class="summary">{summary}</div>
        </div>
"""
        
        html += "    </div>\n"
    
    html += """
    <div class="footer">
        <p><strong>Tech Newsletter Generator</strong></p>
        <p>Stay curious, stay updated! 🚀</p>
        <p style="font-size: 0.9em; margin-top: 15px;">
            Generated automatically • 100% Free • Tech-Only Content
        </p>
    </div>
</body>
</html>
"""
    
    return html

def save_newsletter(html, filename=None):
    """Save newsletter to HTML file"""
    if filename is None:
        filename = f"newsletters/newsletter_{datetime.now().strftime('%Y%m%d')}.html"
    
    # Create newsletters directory if it doesn't exist
    os.makedirs(os.path.dirname(filename) if os.path.dirname(filename) else 'newsletters', exist_ok=True)
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"💾 Newsletter saved to: {filename}")
    return filename

def send_email(html, to_email, subject="Your Weekly Tech Newsletter"):
    """Send newsletter via email"""
    from_email = os.getenv("FROM_EMAIL")
    email_password = os.getenv("EMAIL_PASSWORD")
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    
    if not from_email or not email_password:
        print("⚠️  Email not configured. Set FROM_EMAIL and EMAIL_PASSWORD environment variables.")
        return False
    
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = from_email
        msg['To'] = to_email
        
        html_part = MIMEText(html, 'html')
        msg.attach(html_part)
        
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(from_email, email_password)
            server.send_message(msg)
        
        print(f"📧 Newsletter sent successfully to {to_email}")
        return True
    except Exception as e:
        print(f"❌ Error sending email: {e}")
        return False

def main():
    """Main function"""
    print("=" * 60)
    print("🚀 WEEKLY TECH NEWSLETTER GENERATOR")
    print("=" * 60)
    print()
    
    # Fetch articles
    articles = fetch_articles(days=7)
    
    if not articles:
        print("❌ No tech articles found. Try adjusting the date range.")
        return
    
    print()
    
    # Generate newsletter
    html = generate_html_newsletter(articles, title="Weekly Tech Digest")
    
    # Save to file
    filename = save_newsletter(html)
    
    print()
    print("=" * 60)
    print(f"✅ SUCCESS! Newsletter generated with {len(articles)} tech articles")
    print(f"📂 Open this file in your browser: {os.path.abspath(filename)}")
    print("=" * 60)
    
    # Optional: Send email
    send_email_option = os.getenv("SEND_EMAIL", "false").lower() == "true"
    to_email = os.getenv("TO_EMAIL")
    
    if send_email_option and to_email:
        print()
        send_email(html, to_email)

if __name__ == "__main__":
    main()