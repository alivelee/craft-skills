---
name: Jina Fetch
description: Fetch web content as clean LLM-friendly markdown using the Jina AI Reader API via the jina CLI. Use when the user asks to fetch, read, or extract content from a URL, or when web_fetch returns incomplete/blocked results. Also supports web search with full content retrieval.
alwaysAllow:
  - Bash
---

# Jina Fetch — Web Content via Jina CLI

Uses the [jina-cli](https://github.com/geekjourneyx/jina-cli) Go-based CLI tool (v1.0.2) wrapping the Jina AI Reader API. The CLI is installed at `~/.local/bin/jina` and the API key is pre-configured in `~/.jina-reader/config.yaml`.

## Quick Reference

```bash
# Ensure jina is on PATH
export PATH="$HOME/.local/bin:$PATH"

# Read a URL
jina read -u "<URL>"

# Search the web
jina search -q "<query>"

# See all config
jina config list
```

## Core Commands

### 1. Fetch a single URL (Read mode)

```bash
jina read -u "https://example.com"
```

Output is JSON by default with `{success, data: {url, title, content}}`. Content is in markdown.

### 2. Web search (Search mode)

```bash
jina search -q "What is the latest Python version?"
```

Searches the web, fetches the top results, and returns their full content — not just snippets.

### 3. Search within a specific site

```bash
jina search -q "AI developments" --site techcrunch.com --site theverge.com
```

### 4. Output as raw markdown (no JSON wrapper)

```bash
jina read -u "https://example.com" --output markdown
```

### 5. Save output to a file

```bash
jina read -u "https://example.com" --output-file result.md
```

### 6. Batch read from URL list

```bash
jina read --file urls.txt
```

## Advanced Options

### Handle JavaScript-heavy / SPA pages

```bash
# Increase timeout for slow pages
jina read -u "<SPA_URL>" --timeout 60

# Wait for a specific element to render
jina read -u "<URL>" --wait-for-selector "#content"

# For SPA with hash-based routing, use POST
jina read -u "https://example.com/#/route" --post
```

### Extract specific page sections

```bash
# Only extract the content matching a CSS selector
jina read -u "https://example.com" --target-selector "article.main"
```

### Enable image captioning

```bash
jina read -u "https://x.com/user/status/123" --with-alt
```
Adds `Image [idx]: [caption]` alt tags for downstream LLMs.

### Bypass cache

```bash
jina read -u "https://example.com" --no-cache
```

### Use a proxy

```bash
jina read -u "https://example.com" --proxy "http://proxy:8080"
```

### Set cookies

```bash
jina read -u "https://example.com" --cookie "session=abc123"
```

## Configuration

Config is stored at `~/.jina-reader/config.yaml`. The API key is already configured.

```bash
# View all config
jina config list

# Change settings
jina config set timeout 60
jina config set with-generated-alt true
jina config set default_output_format markdown

# Get a single value
jina config get api_key
```

**Priority:** CLI flags > env vars > config file > defaults

### Key config options

| Config | Env Var | Default | Description |
|--------|---------|---------|-------------|
| `api_key` | `JINA_API_KEY` | (set) | API key for higher rate limits |
| `timeout` | `JINA_TIMEOUT` | `30` | Request timeout in seconds |
| `with_generated_alt` | `JINA_WITH_GENERATED_ALT` | `false` | Image captioning |
| `default_output_format` | `JINA_OUTPUT_FORMAT` | `markdown` | Output format (json/markdown) |
| `proxy_url` | `JINA_PROXY_URL` | `""` | HTTP proxy |

## Output Formats

### JSON (default)

```json
{
  "success": true,
  "data": {
    "url": "https://example.com",
    "title": "Example Domain",
    "content": "# Example Domain\n\nThis domain is..."
  }
}
```

### Markdown

```
# Example Domain

**Source**: https://example.com
---

# Example Domain

This domain is for use in illustrative examples...
```

## When to use this skill

| Situation | Use |
|-----------|-----|
| Simple static HTML page | `web_fetch` |
| Page blocked or anti-bot protected | **jina read** |
| JavaScript-rendered SPA | **jina read** with `--timeout` / `--post` |
| Need web search with full content | **jina search** |
| Need specific page section | **jina read** with `--target-selector` |
| X/Twitter or social media content | **jina read** with `--with-alt` |
| Batch processing multiple URLs | **jina read** with `--file` |

## Rate Limits

- **With API key**: 500 RPM (Reader), 100 RPM (Search)
- **Caching**: Same URL within 5 minutes returns cached. Use `--no-cache` to bypass.

## Red Flags

**Never:**
- Forget to `export PATH="$HOME/.local/bin:$PATH"` if jina isn't found
- Use without `--timeout` on JavaScript-heavy pages (may get incomplete content)

**Always:**
- Prefer `--target-selector` over fetching entire pages when only specific content is needed
- Use `--with-alt` for pages with important visual content (X/Twitter, charts)
- Fall back to `jina read` when `web_fetch` returns incomplete or blocked results
