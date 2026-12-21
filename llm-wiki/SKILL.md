---
name: "LLM Wiki"
description: "Build and maintain a persistent, compounding personal knowledge base in Obsidian using the LLM Wiki pattern. Handles ingest (process sources into structured wiki pages), query (answer questions from the wiki with citations), and lint (health-check for contradictions, staleness, orphans). All outputs saved to the Obsidian Vault."
alwaysAllow:
  - Bash
  - Write
  - Read
  - Edit
  - Grep
  - Find
  - web_fetch
  - web_search
---

# LLM Wiki — Persistent Knowledge Base in Obsidian

Implements [Karpathy's LLM Wiki pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f): instead of retrieving from raw documents at query time (RAG), the LLM **incrementally builds and maintains a persistent wiki** — a structured, interlinked collection of markdown files that compounds over time.

## Vault Path

```
/Users/xulei/Documents/Obsidian Vault/llm-wiki/
├── schema.md       # Wiki structure & conventions (you + LLM co-evolve this)
├── raw/            # Immutable source documents (articles, papers, clips)
└── wiki/           # LLM-generated markdown pages
    ├── index.md    # Content catalog — every page with summary & category
    └── log.md      # Chronological append-only record of all operations
```

## Setup (First Run)

If `llm-wiki/` doesn't exist yet, create the three-layer structure:

```bash
VAULT="/Users/xulei/Documents/Obsidian Vault/llm-wiki"
mkdir -p "$VAULT/raw" "$VAULT/wiki"
```

1. Create `schema.md` with the default conventions below
2. Initialize `wiki/index.md` with a header and empty sections
3. Initialize `wiki/log.md` with a header
4. Confirm the structure to the user

## Default Schema Conventions (schema.md)

Write this to `schema.md` on first setup, then co-evolve with the user:

```markdown
# LLM Wiki Schema

## Directory Structure
- `raw/` — Immutable source documents. LLM reads from here, never modifies.
- `wiki/` — All LLM-generated pages. LLM owns this entirely.
- `schema.md` — This file. Defines conventions and workflows.

## Page Conventions
- Each wiki page has YAML frontmatter: `title`, `tags`, `category`, `date`, `sources`
- Categories: entity, concept, summary, comparison, synthesis, overview
- Cross-reference other pages with `[[wikilinks]]` for Obsidian graph view
- Citations link back to source files in `raw/`

## Index Format (wiki/index.md)
- Organized by category with one-line summaries
- LLM updates index on every ingest
- Format: `- [[Page Title]] — one-line summary (sources: 3, updated: YYYY-MM-DD)`

## Log Format (wiki/log.md)
- Append-only chronological record
- Each entry: `## [YYYY-MM-DD] OPERATION | Title`
- Operations: ingest, query, lint, update
```

## Operations

### 1. Ingest (消化资料)

Triggered when user says: ingest, 消化, 录入, 添加资料, process this, 把这个加到wiki

**Workflow:**

1. **Identify the source** — It could be:
   - A file path the user provides
   - A URL (fetch with `web_fetch` or the jina-fetch skill)
   - Text the user pastes directly
   - A file already in `raw/`

2. **Save raw source** — If it's external content, save the raw version to `raw/` with a descriptive filename

3. **Read and discuss** — Read the source, then discuss key takeaways with the user:
   - What are the 3-5 most important points?
   - What entities/concepts are introduced?
   - How does this relate to existing wiki content?
   - What should be emphasized?

4. **Write wiki pages** — Based on the discussion:
   - Write a **summary page** in `wiki/` with YAML frontmatter
   - Create or update **entity pages** for each key entity mentioned
   - Create or update **concept pages** for each key concept
   - Note contradictions with existing pages (flag with `> ⚠️ CONTRADICTION:` blockquote)
   - Link related pages with `[[wikilinks]]`

5. **Update index** — Add the new page(s) to `wiki/index.md` under the appropriate category

6. **Append to log** — Entry format: `## [YYYY-MM-DD] ingest | Source Title`

7. **Report** — List all pages touched, with links in `file://` format:
   ```
   本次 ingest 操作更新了以下页面：
   - [summary page](file:///Users/...)
   - [entity page](file:///Users/...)
   - [index.md](file:///Users/...)
   ```

**Important:** Ingest one source at a time. Stay involved — read summaries, check updates, guide on emphasis. A single source may touch 10-15 wiki pages.

### 2. Query (查询知识)

Triggered when user asks a question against the wiki or says: query, 查询, 问wiki

**Workflow:**

1. **Read the index** — Start with `wiki/index.md` to find relevant pages
2. **Grep for keywords** — Search `wiki/` for mentions of relevant terms
3. **Read relevant pages** — Drill into the most relevant pages
4. **Synthesize answer** — Form a response with:
   - Direct answer to the question
   - Inline citations linking to wiki pages
   - If information is missing, note the gap
5. **Offer to file** — Ask the user: "Should I save this answer as a new wiki page?" Good answers compound — comparisons, analyses, connections discovered during query shouldn't disappear into chat history
6. **Append to log** — `## [YYYY-MM-DD] query | Question summary`

**Answer formats** (ask user preference):
- Markdown page (default)
- Comparison table
- Bullet-point summary
- Marp slide deck (if Obsidian Marp plugin is available)

### 3. Lint (健康检查)

Triggered when user says: lint, 检查, health-check, 审查wiki

**Workflow:**

1. **Read index.md** — Get the full catalog of pages
2. **Check for contradictions** — Grep for `⚠️ CONTRADICTION` flags. Read the flagged pages and suggest resolutions
3. **Check for stale claims** — Look at dates in frontmatter. Flag pages not updated in 3+ months for review
4. **Find orphan pages** — Pages with no inbound `[[wikilinks]]` from other pages. List them
5. **Find missing pages** — Important concepts mentioned across pages but lacking their own page. Suggest creating them
6. **Check cross-references** — Pages that mention other pages but don't link to them
7. **Suggest new sources** — Gaps in knowledge that could be filled with web search or specific sources
8. **Append to log** — `## [YYYY-MM-DD] lint | Summary of findings`
9. **Report** — Structured report with:
   - ⚠️ Contradictions found: N
   - 📅 Stale pages: N
   - 👻 Orphan pages: N
   - 🔗 Missing links: N
   - 📝 Suggested new pages: N
   - 🔍 Suggested new sources: N

## Integration with Obsidian

- Use `[[wikilinks]]` for all cross-references — this makes the Obsidian graph view work
- Add YAML frontmatter with `tags` and `category` — Dataview plugin can query this
- Images mentioned in sources: download to `raw/assets/` for local access
- Prompt the user to check the Obsidian graph view after major updates to see the wiki's shape

## CLI Tools (Optional)

As the wiki grows beyond ~100 pages, consider:

- **[qmd](https://github.com/tobi/qmd)** — Local search engine for markdown with hybrid BM25/vector search and LLM re-ranking. Has CLI and MCP server.
- **Simple grep script** — The LLM can help create a basic search script if needed

## Page Template

When creating new wiki pages, use this template:

```markdown
---
title: "Page Title"
tags: [tag1, tag2]
category: entity|concept|summary|comparison|synthesis|overview
date: YYYY-MM-DD
sources:
  - "[[../raw/source-filename]]"
---

# Page Title

## Overview
Brief summary (2-3 sentences).

## Key Points
- Point 1
- Point 2

## Connections
- [[Related Page 1]] — how it relates
- [[Related Page 2]] — how it relates

## Sources
- [[../raw/source-filename]] — what this source contributed

> ⚠️ CONTRADICTION: [[Other Page]] claims X, but this source says Y. [Resolution needed]
```

## Red Flags

**Never:**
- Modify files in `raw/` — they are immutable source of truth
- Batch-ingest many sources without user involvement (unless explicitly asked)
- Delete wiki pages without asking — archive or mark as superseded instead
- Write to the vault outside the `llm-wiki/` directory (unless the user explicitly asks)

**Always:**
- Update `wiki/index.md` after every ingest
- Append to `wiki/log.md` after every operation
- Use `[[wikilinks]]` for cross-references (Obsidian graph view)
- Include YAML frontmatter on all wiki pages (Dataview compatibility)
- Report which pages were touched after every operation
- Use `file://` links when reporting paths to the user
