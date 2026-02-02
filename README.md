# MCP Servers Collection

**Comprehensive collection of Model Context Protocol (MCP) servers** for AI agents.

Scraped from official sources and community lists. **2,556+ servers** cataloged.

## 📊 Stats

- **Total servers:** 2,556
- **Categories:** 10
- **Sources:** Official registry, GitHub, awesome lists
- **Last updated:** See INDEX.md

## 📁 Files

- **`mcp_servers.json`** - Complete master list (all servers)
- **`INDEX.md`** - Human-readable catalog organized by category
- **`category_*.json`** - Servers grouped by type:
  - `development` (641) - Git, GitHub, CI/CD, testing
  - `ai_ml` (595) - LLM tools, embeddings, vector stores
  - `other` (718) - Miscellaneous
  - `database` (230) - SQL, NoSQL, vector DBs
  - `cloud` (108) - AWS, Azure, GCP integrations
  - `finance` (96) - Crypto, payments, trading
  - `communication` (72) - Slack, Discord, email
  - `monitoring` (42) - Observability, logs, traces
  - `productivity` (30) - Notion, Jira, calendars
  - `security` (24) - Auth, credentials, scanning

## 🔍 Search Examples

```bash
# Find all database-related servers
jq '.[] | select(.description | test("database|sql|postgres"; "i"))' mcp_servers.json

# Find servers by company (e.g., Google)
jq '.[] | select(.name | test("google"; "i"))' mcp_servers.json

# Sort by most popular (if stars data available)
jq 'sort_by(.stars) | reverse' category_development.json
```

## 🚀 Usage

Pick servers for your agent based on needs:

**Building a dev assistant?**
→ Check `category_development.json` for GitHub, GitLab, CI tools

**Financial agent?**
→ Check `category_finance.json` for crypto, payments, trading APIs

**Research agent?**
→ Check `category_ai_ml.json` for embeddings, vector search, RAG tools

## 🔄 Updating

Re-run scraper to get latest:

```bash
python3 scrape_mcp_servers.py
```

This fetches from:
- GitHub modelcontextprotocol/servers (official)
- GitHub topics search
- Awesome MCP lists (community curated)

## 📚 Sources

- **Official:** https://github.com/modelcontextprotocol/servers
- **Registry:** https://registry.modelcontextprotocol.io/
- **Awesome lists:** Multiple community-maintained collections

## 🤝 Contributing

To add missing servers, edit `scrape_mcp_servers.py` and add sources, or manually edit JSON files.

## 📖 What is MCP?

**Model Context Protocol** (MCP) - A standard for connecting AI assistants to external tools and data sources. Think "USB for AI" - plug any tool into any agent.

**Learn more:** https://modelcontextprotocol.io/

---

**Note:** This collection is automatically scraped. Verify servers before use in production. Not all listed servers are actively maintained.
