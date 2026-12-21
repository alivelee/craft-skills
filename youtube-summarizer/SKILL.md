---
name: youtube-summarizer
description: This skill should be used when the user needs to extract transcripts from YouTube videos and generate comprehensive, detailed summaries using intelligent analysis frameworks.
---

# youtube-summarizer

## Purpose

This skill extracts transcripts from YouTube videos and generates comprehensive, verbose summaries using the STAR + R-I-S-E framework. It validates video availability, extracts transcripts using the `youtube-transcript-api` Python library, and produces detailed documentation capturing all insights, arguments, and key points.

The skill is designed for users who need thorough content analysis and reference documentation from educational videos, lectures, tutorials, or informational content.

**Original author:** Eric Andrade ([claude-superskills](https://github.com/ericgandrade/claude-superskills)), MIT License. Adapted for Craft Agent.

## When to Use This Skill

This skill should be used when:

- User provides a YouTube video URL and wants a detailed summary
- User needs to document video content for reference without rewatching
- User wants to extract insights, key points, and arguments from educational content
- User needs transcripts from YouTube videos for analysis
- User asks to "summarize", "resume", or "extract content" from YouTube videos
- User wants comprehensive documentation prioritizing completeness over brevity

## Step 0: Environment Detection & Setup

Before processing, detect the execution environment to choose the correct transcript extraction strategy.

### Environment Detection

```bash
# Test 1: Can we run local Python?
python3 --version 2>/dev/null
PYTHON_AVAILABLE=$?

# Test 2: Is youtube-transcript-api installed?
python3 -c "import youtube_transcript_api" 2>/dev/null
LIB_AVAILABLE=$?
```

Three modes are supported, tried in order:

| Mode | Condition | Strategy |
|------|-----------|----------|
| **A — Python/CLI** | Python 3 available + library installed | `youtube-transcript-api` (full featured) |
| **B — WebFetch** | No Python OR sandboxed environment | Fetch YouTube page → extract transcript from embedded JSON |
| **C — Manual** | YouTube blocked at network level | Ask user to paste transcript text directly |

### Mode A Setup (Python available, library missing)

This skill ships with a dedicated virtual environment at `.venv/` inside the skill folder, with `youtube-transcript-api` already installed. **Use the venv's Python for all transcript commands** — the system `python3` may not have the library:

```bash
# Resolve the skill directory (contains this SKILL.md), then:
PY="$SKILL_DIR/.venv/bin/python"

# If the venv is missing or broken, recreate it:
python3 -m venv "$SKILL_DIR/.venv"
"$SKILL_DIR/.venv/bin/pip" install youtube-transcript-api
```

### Mode B Setup (Sandboxed / no Python)

Use WebFetch to extract the transcript embedded in the YouTube page HTML. YouTube embeds full caption track URLs in `ytInitialPlayerResponse` JSON inside the page source.

Steps:
1. WebFetch `https://www.youtube.com/watch?v=VIDEO_ID`
2. Extract `ytInitialPlayerResponse` JSON block from the HTML using regex
3. Parse `captions.playerCaptionsTracklistRenderer.captionTracks[0].baseUrl`
4. WebFetch that URL to retrieve the transcript XML
5. Parse XML `<text>` elements into plain text

If the YouTube page itself is blocked (proxy/sandbox restriction), fall through to Mode C.

### Mode C Setup (Network blocked)

Inform the user clearly:

```
⚠️  YouTube is not accessible in this environment.

Options:
1. Run this skill in an environment with network access to YouTube.
2. Paste the video transcript text directly into this chat — the skill will summarize whatever text you provide.
3. Copy the transcript from youtube.com/watch?v=VIDEO_ID → click "..." → "Show transcript" → paste here.
```

## Main Workflow

### Progress Tracking Guidelines

Throughout the workflow, display a visual progress gauge before each step to keep the user informed. The gauge format is:

```bash
echo "[████░░░░░░░░░░░░░░░░] 20% - Step 1/5: Validating URL"
```

**Format specifications:**
- 20 characters wide (use █ for filled, ░ for empty)
- Percentage increments: Step 1=20%, Step 2=40%, Step 3=60%, Step 4=80%, Step 5=100%
- Step counter showing current/total (e.g., "Step 3/5")
- Brief description of current phase

**Display the initial status box before Step 1:**

```
╔══════════════════════════════════════════════════════════════╗
║     📹  YOUTUBE SUMMARIZER - Processing Video                ║
╠══════════════════════════════════════════════════════════════╣
║ → Step 1: Validating URL                 [IN PROGRESS]       ║
║ ○ Step 2: Checking Availability                              ║
║ ○ Step 3: Extracting Transcript                              ║
║ ○ Step 4: Generating Summary                                 ║
║ ○ Step 5: Formatting Output                                  ║
╠══════════════════════════════════════════════════════════════╣
║ Progress: ██████░░░░░░░░░░░░░░░░░░░░░░░░  20%               ║
╚══════════════════════════════════════════════════════════════╝
```

### Step 1: Validate YouTube URL

**Objective:** Extract video ID and validate URL format.

**Supported URL Formats:**
- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`
- `https://m.youtube.com/watch?v=VIDEO_ID`

**Actions:**

```bash
# Extract video ID using regex or URL parsing
URL="$USER_PROVIDED_URL"

# Pattern 1: youtube.com/watch?v=VIDEO_ID
if echo "$URL" | grep -qE 'youtube\.com/watch\?v='; then
    VIDEO_ID=$(echo "$URL" | sed -E 's/.*[?&]v=([^&]+).*/\1/')
# Pattern 2: youtu.be/VIDEO_ID
elif echo "$URL" | grep -qE 'youtu\.be/'; then
    VIDEO_ID=$(echo "$URL" | sed -E 's/.*youtu\.be\/([^?]+).*/\1/')
else
    echo "❌ Invalid YouTube URL format"
    exit 1
fi

echo "📹 Video ID extracted: $VIDEO_ID"
```

**If URL is invalid:**

```
❌ Invalid YouTube URL

Please provide a valid YouTube URL in one of these formats:
- https://www.youtube.com/watch?v=VIDEO_ID
- https://youtu.be/VIDEO_ID

Example: https://www.youtube.com/watch?v=dQw4w9WgXcQ
```

### Step 2: Check Video & Transcript Availability

**Progress:**
```bash
echo "[████████░░░░░░░░░░░░] 40% - Step 2/5: Checking Availability"
```

**Objective:** Verify video exists and transcript is accessible using the detected mode.

**Mode A (Python):**

```bash
# Use the helper script in this skill folder with the venv Python:
"$SKILL_DIR/.venv/bin/python" scripts/extract-transcript.py VIDEO_ID --list
```

**Mode B (WebFetch):**

Use WebFetch to load `https://www.youtube.com/watch?v=VIDEO_ID`. Search the HTML for the string `"captionTracks"` to confirm captions are available. If the page is inaccessible or no `captionTracks` key is found, fall through to Mode C.

**Error Handling:**

| Error | Message | Action |
|-------|---------|--------|
| Video not found | "❌ Video does not exist or is private" | Ask user to verify URL |
| Transcripts disabled | "❌ Transcripts are disabled for this video" | Cannot proceed |
| No transcript available | "❌ No transcript found" | Cannot proceed |
| YouTube blocked (sandbox) | "⚠️ YouTube is not accessible in this environment" | Switch to Mode C |

### Step 3: Extract Transcript

**Progress:**
```bash
echo "[████████████░░░░░░░░] 60% - Step 3/5: Extracting Transcript"
```

**Objective:** Retrieve transcript text using the active mode.

**Mode A (Python):**

```bash
# Use the helper script in this skill folder with the venv Python:
"$SKILL_DIR/.venv/bin/python" scripts/extract-transcript.py VIDEO_ID > /tmp/transcript_VIDEO_ID.txt
```

**Mode B (WebFetch):**

1. WebFetch the YouTube video page: `https://www.youtube.com/watch?v=VIDEO_ID`
2. Locate the `ytInitialPlayerResponse` JSON block in the HTML
3. Extract `captions.playerCaptionsTracklistRenderer.captionTracks[0].baseUrl`
4. WebFetch that caption URL (returns XML with `<text>` elements)
5. Strip XML tags and join `<text>` segments into plain text

If the page load fails or no caption track URL is found, switch to Mode C.

**Mode C (Manual):**

Ask the user to provide the transcript:

```
⚠️  YouTube is not accessible in this environment (proxy/sandbox restriction).

To proceed, paste the video transcript text directly into this chat.
To get it: go to youtube.com/watch?v=VIDEO_ID → click "..." below the video → "Show transcript" → copy all text.
```

Accept any plain text the user pastes and proceed directly to Step 4.

**Transcript Processing (all modes):**

- Combine all segments into coherent text
- Preserve punctuation and formatting where available
- Remove `[Music]`, `[Applause]` and other auto-generated noise markers

### Step 4: Generate Comprehensive Summary

**Progress:**
```bash
echo "[████████████████░░░░] 80% - Step 4/5: Generating Summary"
```

**Objective:** Apply the STAR + R-I-S-E framework to create a detailed summary.

**Actions:**

1. Load the full transcript text
2. Analyze the transcript thoroughly — identify topics, structure, arguments, examples, data
3. Generate a structured Markdown summary following the output structure in Step 5
4. Prioritize **completeness over brevity** — the summary should be verbose and detailed

**Summarization Guidelines (STAR + R-I-S-E):**

- **STAR**: Capture the Situation, Task, Action, Results presented in the video
- **R-I-S-E**:
  - **R**elevance: why this content matters, who it is for
  - **I**nsights: key takeaways, non-obvious points, expert opinions
  - **S**tructure: organize by topics/subtopics, follow the video's flow
  - **E**xamples: concrete examples, data, quotes, code, case studies mentioned

### Step 5: Format and Present Output

**Progress:**
```bash
echo "[████████████████████] 100% - Step 5/5: Formatting Output"
```

**Objective:** Deliver the summary in clean, well-structured Markdown.

**Output Structure:**

```markdown
# [Video Title]

**Channel:** [Channel Name]  
**Duration:** [Duration]  
**URL:** [https://youtube.com/watch?v=VIDEO_ID]  
**Published:** [Date if available]

---

## 📊 Executive Summary
[High-level overview, 2-3 paragraphs]

---

## 📝 Detailed Summary
### [Topic 1]
[Comprehensive explanation with examples, data, quotes]

#### [Subtopic 1.1]
[Detailed breakdown]

### [Topic 2]
[Continued detailed analysis]

---

## 💡 Key Insights
- **Insight 1:** [Explanation]
- **Insight 2:** [Explanation]

---

## 📚 Concepts and Terminology
- **[Term 1]:** [Definition and context]
- **[Term 2]:** [Definition and context]

---

## 🔗 Resources Mentioned
- [Resource 1]
- [Resource 2]

---

## 📌 Conclusion
[Final synthesis and key takeaways]
```

**Save Options:**

After presenting the summary, offer to save it:

```
What would you like to save?
→ Summary only (Markdown file)
→ Summary + raw transcript
→ Transcript only (plain text)
→ Save to Obsidian vault (folder auto-created by content)
→ Display only (no file)
```

Files are saved as `summary-{VIDEO_ID}-{YYYY-MM-DD}.md` or `transcript-{VIDEO_ID}-{YYYY-MM-DD}.txt` in the session data folder.

**Obsidian Vault save workflow** (when the user asks to save to their Obsidian vault, or the `obsidian-vault` source is configured):

1. Read the source guide at `~/.craft-agent/workspaces/{workspace}/sources/obsidian-vault/guide.md` to learn the vault path and top-level folder taxonomy (e.g. `01-技术编程`, `04-阅读笔记`).
2. **Create a new folder named after the video's content/topic** inside the most fitting top-level category — e.g. a video about Hyprland/QuickShell ricing goes to `01-技术编程/Linux桌面定制-Hyprland与QuickShell/`. Use the video title and summary themes to name the folder concisely.
3. Save a **single Markdown file** named after the video title (e.g. `{Title} - 视频摘要.md`) containing, in order:
   - **YAML frontmatter** for Obsidian: `type: youtube-summary`, `title`, `source` (video URL), `video_id`, `date` (today), and `tags` (5-8 topic tags derived from the content).
   - The full structured summary (metadata header → Executive Summary → Detailed Summary → Key Insights → Concepts and Terminology → Resources Mentioned → Conclusion).
   - The **raw transcript appended at the end** under a `## 📄 原始字幕` heading.
4. Report the saved file to the user as a clickable markdown link.
5. If the user's vault structure differs from the guide, follow the actual folders found on disk.

## Error Handling

| Error | Likely Cause | Action |
|-------|-------------|--------|
| Invalid YouTube URL format | URL is not a recognized youtube.com or youtu.be pattern | Show valid URL formats, ask user to provide correct URL |
| Video not found or private | Video was removed, made private, or URL is wrong | Inform user, ask for a public video URL |
| Transcripts disabled | Creator disabled transcripts on this video | Inform user transcripts are unavailable; suggest manual transcription |
| No transcript found | Video has no auto-generated or manual transcript | Inform user; suggest trying a different video |
| `youtube-transcript-api` not installed | Python dependency missing | Recreate the venv: `python3 -m venv .venv && ./.venv/bin/pip install youtube-transcript-api` |
| YouTube blocked — proxy/sandbox error | Sandboxed environment without YouTube access | Switch to Mode B (WebFetch); if also blocked, switch to Mode C (manual paste) |
| Network error / timeout | Internet connectivity issue or YouTube rate-limiting | Retry once; if it persists, inform user and ask to try again later |
| Transcript in unexpected language | Video is in a language not in the preferred list | Report detected language; proceed with available transcript |

## Bundled Files

- `scripts/extract-transcript.py` — Extract or list transcripts for a video ID: `"$SKILL_DIR/.venv/bin/python" scripts/extract-transcript.py VIDEO_ID [lang|--list]` (a pre-configured `.venv` ships with this skill; `$SKILL_DIR` = the folder containing SKILL.md)
- `scripts/install-dependencies.sh` — Recreate the venv and install `youtube-transcript-api`
- `requirements.txt` — Python dependency pin list

**Version:** 1.2.0 (adapted)
**Original Author:** Eric Andrade — [claude-superskills](https://github.com/ericgandrade/claude-superskills)
**License:** MIT
