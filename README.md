# Craft Skills

Reusable [Craft Agent](https://thecraftagents.com/) skills.

| Skill | Description |
|-------|-------------|
| [craft-docs](./craft-docs) | Read, search, create, update, move, and delete Craft documents, blocks, folders, daily notes, tasks, and collections via MCP or Connect API v1. |
| [github-repo-analysis](./github-repo-analysis) | Analyze GitHub repositories: structure, languages, activity, and insights. |
| [jina-fetch](./jina-fetch) | Fetch web content as clean LLM-friendly markdown via Jina AI Reader CLI. |
| [link-summary](./link-summary) | Fetch and summarize web links into concise notes. |
| [llm-wiki](./llm-wiki) | Build and maintain a persistent personal knowledge base in Obsidian using the LLM Wiki pattern. |
| [photo-mag-to-xhs](./photo-mag-to-xhs) | Convert photography magazine articles into viral Xiaohongshu posts with 3:4 gallery-style cards. |
| [pymobiledevice3-device-operator](./pymobiledevice3-device-operator) | Operate iOS/iPadOS devices with pymobiledevice3 (diagnostics, logs, crash/sysdiagnose, files, apps, backups, DVT, WebInspector). |
| [tennis-paper-to-xhs](./tennis-paper-to-xhs) | Convert academic tennis research papers into viral Xiaohongshu posts with 3:4 cards and structured copy. |
| [translate-book](./translate-book) | Translate books (PDF/DOCX/EPUB) into any language using parallel sub-agents. |
| [youtube-summarizer](./youtube-summarizer) | Extract YouTube transcripts and generate detailed summaries with the STAR + R-I-S-E framework. |
| [youtube-transcript-summary](./youtube-transcript-summary) | Fetch YouTube transcripts and produce bilingual (EN/ZH) summaries. |

## Usage

Copy a skill folder into your Craft Agent workspace `skills/` directory (or your project's `.agents/skills/`), then invoke it by name, e.g. `[skill:youtube-transcript-summary]`.

Each skill folder contains a `SKILL.md` (instructions) and an `icon.svg`.
