#!/usr/bin/env python3
"""
MCP Servers Scraper
Collects MCP servers from various sources and saves locally
"""

import json
import re
import subprocess
from pathlib import Path
from typing import List, Dict
from datetime import datetime


def scrape_github_awesome_mcp():
    """Scrape from modelcontextprotocol/servers README"""
    print("📥 Fetching modelcontextprotocol/servers README...")
    
    result = subprocess.run(
        ["curl", "-s", "https://raw.githubusercontent.com/modelcontextprotocol/servers/main/README.md"],
        capture_output=True,
        text=True
    )
    
    readme = result.stdout
    servers = []
    
    # Extract server entries (looking for markdown links with descriptions)
    # Pattern: [Name](url) - description
    pattern = r'\[([^\]]+)\]\((https://[^\)]+)\)\s*-?\s*([^\n]+)'
    
    for match in re.finditer(pattern, readme):
        name = match.group(1).strip()
        url = match.group(2).strip()
        description = match.group(3).strip()
        
        # Skip generic links (navigation, etc.)
        if any(skip in name.lower() for skip in ['here', 'click', 'read more', 'documentation']):
            continue
        
        servers.append({
            "name": name,
            "url": url,
            "description": description,
            "source": "modelcontextprotocol/servers",
            "scraped_at": datetime.utcnow().isoformat()
        })
    
    print(f"✅ Found {len(servers)} servers from GitHub README")
    return servers


def scrape_github_topics():
    """Search GitHub for repos tagged with mcp-server"""
    print("📥 Searching GitHub topics...")
    
    # Use gh CLI to search
    result = subprocess.run(
        [
            "gh",
            "search",
            "repos",
            "--topic",
            "mcp-server",
            "--limit",
            "100",
            "--json",
            "name,url,description,stargazersCount",
        ],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        print(f"❌ GitHub search failed: {result.stderr}")
        return []
    
    try:
        repos = json.loads(result.stdout)
        servers = []
        
        for repo in repos:
            servers.append({
                "name": repo.get("name", ""),
                "url": repo.get("url", ""),
                "description": repo.get("description", ""),
                "stars": repo.get("stargazersCount", 0),
                "source": "github_topics",
                "scraped_at": datetime.utcnow().isoformat()
            })
        
        print(f"✅ Found {len(servers)} servers from GitHub topics")
        return servers
    except json.JSONDecodeError:
        print("❌ Failed to parse GitHub response")
        return []


def scrape_awesome_mcp_lists():
    """Check for awesome-mcp repositories"""
    print("📥 Looking for awesome-mcp lists...")
    
    awesome_urls = [
        "https://raw.githubusercontent.com/wong2/awesome-mcp-servers/main/README.md",
        "https://raw.githubusercontent.com/punkpeye/awesome-mcp-servers/main/README.md"
    ]
    
    servers = []
    
    for url in awesome_urls:
        try:
            result = subprocess.run(
                ["curl", "-s", url],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0 and result.stdout:
                # Extract links
                pattern = r'\[([^\]]+)\]\((https://[^\)]+)\)\s*-?\s*([^\n]*)'
                
                for match in re.finditer(pattern, result.stdout):
                    name = match.group(1).strip()
                    server_url = match.group(2).strip()
                    desc = match.group(3).strip()
                    
                    if 'github.com' in server_url or 'npmjs.com' in server_url:
                        servers.append({
                            "name": name,
                            "url": server_url,
                            "description": desc,
                            "source": f"awesome_list:{url.split('/')[-3]}",
                            "scraped_at": datetime.utcnow().isoformat()
                        })
                
                print(f"✅ Found {len([s for s in servers if url.split('/')[-3] in s['source']])} from {url.split('/')[-3]}")
        except Exception as e:
            print(f"⚠️  Failed to fetch {url}: {e}")
    
    return servers


def deduplicate_servers(servers: List[Dict]) -> List[Dict]:
    """Remove duplicates based on URL"""
    seen_urls = set()
    unique = []
    
    for server in servers:
        url = server.get("url", "").lower()
        if url and url not in seen_urls:
            seen_urls.add(url)
            unique.append(server)
    
    print(f"📊 Deduplication: {len(servers)} → {len(unique)} unique servers")
    return unique


def categorize_servers(servers: List[Dict]) -> Dict[str, List[Dict]]:
    """Categorize servers by type"""
    categories = {
        "database": [],
        "cloud": [],
        "development": [],
        "finance": [],
        "communication": [],
        "ai_ml": [],
        "monitoring": [],
        "security": [],
        "productivity": [],
        "other": []
    }
    
    keywords = {
        "database": ["database", "sql", "postgres", "mongo", "redis", "sqlite", "db"],
        "cloud": ["aws", "azure", "gcp", "cloud", "s3", "cloudflare"],
        "development": ["git", "github", "gitlab", "code", "ci", "build", "test"],
        "finance": ["payment", "crypto", "blockchain", "finance", "trading"],
        "communication": ["slack", "discord", "email", "sms", "chat"],
        "ai_ml": ["ml", "ai", "llm", "embeddings", "vector"],
        "monitoring": ["observability", "monitoring", "logs", "trace", "metrics"],
        "security": ["security", "auth", "oauth", "credential"],
        "productivity": ["notion", "confluence", "jira", "task", "calendar"]
    }
    
    for server in servers:
        text = (server.get("name", "") + " " + server.get("description", "")).lower()
        
        categorized = False
        for category, terms in keywords.items():
            if any(term in text for term in terms):
                categories[category].append(server)
                categorized = True
                break
        
        if not categorized:
            categories["other"].append(server)
    
    return categories


def main():
    """Main scraper"""
    print("🕷️  MCP Servers Scraper\n")
    
    all_servers = []
    
    # Scrape from multiple sources
    all_servers.extend(scrape_github_awesome_mcp())
    all_servers.extend(scrape_github_topics())
    all_servers.extend(scrape_awesome_mcp_lists())
    
    # Deduplicate
    unique_servers = deduplicate_servers(all_servers)
    
    # Categorize
    categorized = categorize_servers(unique_servers)
    
    # Save master list
    output_dir = Path(__file__).parent
    
    with open(output_dir / "mcp_servers.json", "w") as f:
        json.dump(unique_servers, f, indent=2)
    
    print(f"\n💾 Saved {len(unique_servers)} servers to mcp_servers.json")
    
    # Save by category
    for category, servers in categorized.items():
        if servers:
            with open(output_dir / f"category_{category}.json", "w") as f:
                json.dump(servers, f, indent=2)
            print(f"   📁 {category}: {len(servers)} servers")
    
    # Generate markdown index
    with open(output_dir / "INDEX.md", "w") as f:
        f.write("# MCP Servers Collection\n\n")
        f.write(f"**Total servers:** {len(unique_servers)}\n")
        f.write(f"**Last updated:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}\n\n")
        
        f.write("## Categories\n\n")
        for category, servers in sorted(categorized.items(), key=lambda x: len(x[1]), reverse=True):
            if servers:
                f.write(f"### {category.title()} ({len(servers)})\n\n")
                for server in sorted(servers, key=lambda s: s.get("name", "").lower()):
                    name = server.get("name", "Unknown")
                    url = server.get("url", "")
                    desc = server.get("description", "")
                    f.write(f"- **[{name}]({url})** - {desc}\n")
                f.write("\n")
    
    print(f"\n📝 Generated INDEX.md")
    print(f"\n✅ Done! Collected {len(unique_servers)} MCP servers")
    print(f"\nData saved in: {output_dir}")


if __name__ == "__main__":
    main()
