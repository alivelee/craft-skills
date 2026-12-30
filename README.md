# Craft Skills

Reusable [Craft Agent](https://thecraftagents.com/) skills.

| Skill | Description |
|-------|-------------|
| [craft-docs](./craft-docs) | Read, search, create, update, move, and delete Craft documents, blocks, folders, daily notes, tasks, and collections via MCP or Connect API v1. |
| [github-repo-analysis](./github-repo-analysis) | Analyze GitHub repositories: structure, languages, activity, and insights. |
| [ip-as-logo](./ip-as-logo) | Create original square logos in two styles: Mascot (simple personified IP characters) and App Icon (luminous contemporary app artwork with soft dimensional depth). |
| [jina-fetch](./jina-fetch) | Fetch web content as clean LLM-friendly markdown via Jina AI Reader CLI. |
| [link-summary](./link-summary) | Fetch and summarize web links into concise notes. |
| [llm-wiki](./llm-wiki) | Build and maintain a persistent personal knowledge base in Obsidian using the LLM Wiki pattern. |
| [photo-mag-to-xhs](./photo-mag-to-xhs) | Convert photography magazine articles into viral Xiaohongshu posts with 3:4 gallery-style cards. |
| [pymobiledevice3-device-operator](./pymobiledevice3-device-operator) | Operate iOS/iPadOS devices with pymobiledevice3 (diagnostics, logs, crash/sysdiagnose, files, apps, backups, DVT, WebInspector). |
| [taste-skill](./taste-skill) | Design, build, or critique distinctive interfaces with brief-specific art direction, typography, spacing, and visual craft (from Leonxlnx/taste-skill). |
| [tennis-paper-to-xhs](./tennis-paper-to-xhs) | Convert academic tennis research papers into viral Xiaohongshu posts with 3:4 cards and structured copy. |
| [translate-book](./translate-book) | Translate books (PDF/DOCX/EPUB) into any language using parallel sub-agents. |
| [youtube-transcript-summary](./youtube-transcript-summary) | Extract YouTube transcripts (bundled script + yt-dlp/WebFetch fallbacks) and produce STAR + R-I-S-E Chinese summaries with full EN/ZH bilingual subtitles, auto-saving to Obsidian or Craft. |

## Usage

Copy a skill folder into your Craft Agent workspace `skills/` directory (or your project's `.agents/skills/`), then invoke it by name, e.g. `[skill:youtube-transcript-summary]`.

Each skill folder contains a `SKILL.md` (instructions) and an `icon.svg`.
