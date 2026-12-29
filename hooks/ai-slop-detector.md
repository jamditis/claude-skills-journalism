---
name: ai-slop-detector
description: Warn about AI-generated writing patterns that erode reader trust
event: PostToolUse
tools: [Write, Edit]
---

# AI slop detector hook

After writing or editing content, scan for phrases and patterns that readers associate with AI text, and flag them.

## When it runs

After Claude writes or edits a `.md`, `.txt`, or `.html` file. The script skips project documents such as `README.md` and `AGENTS.md`, and tool folders such as `.git` and `node_modules`.

## Set it up

Copy this file and [`checklist-hook.py`](checklist-hook.py) to a folder such as `~/.claude/hooks/`. Merge this into `~/.claude/settings.json` for every project, or `.claude/settings.json` for one project, and use the real paths:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "python3",
            "args": [
              "/absolute/path/to/hooks/checklist-hook.py",
              "/absolute/path/to/hooks/ai-slop-detector.md"
            ],
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

On Windows, set `command` to `py`. The script needs Python 3 and nothing else. It gives Claude a short pointer to this checklist; Claude reads the file and does the check.

## What to detect

### Banned words

| Word | Severity |
|------|----------|
| delve | High |
| realm | High |
| tapestry | High |
| landscape (metaphorical) | Medium |
| leverage (as verb) | Medium |
| utilize | Medium |
| robust | Medium |
| seamless | Medium |
| comprehensive | Low |
| cutting-edge | Low |
| holistic | Low |
| synergy | High |
| paradigm | Medium |

### Banned phrases

**Throat-clearing:**
- "It's important to note that..."
- "In today's [X] landscape..."
- "Let's dive/delve into..."
- "Without further ado..."

**Empty hedges:**
- "At the end of the day..."
- "When it comes to..."
- "In terms of..."

**AI enthusiasm:**
- "This is a game-changer"
- "...and that's a good thing!"
- "Here's the thing:"

### Banned structures

**Sentence starters:**
- "So," (when not answering a question)
- "Now," (when not about time)
- "Basically,"
- "Essentially,"

### Patterns

- Lists of near-synonyms: "comprehensive, sophisticated, and robust"
- The "Not just X—it's Y" construction
- "Fundamentally transforms" or "fundamental shift"
- Title Case In Headlines When Sentence Case Expected

## Output format

If patterns found, add a note:

```
⚠️ AI writing patterns detected:
- Line [X]: "delve" → consider: examine, explore, look at
- Line [X]: "In today's landscape" → delete throat-clearing
- Line [X]: Title Case heading → use sentence case

These patterns can erode reader trust. Consider revising.
```

## Non-blocking

This hook provides warnings only. It does not prevent the write/edit from completing. The purpose is awareness, the writer decides whether to revise.

## Skip conditions

Skip this check for:
- Code files
- Configuration files
- Data files (JSON, YAML, CSV)
- Files in node_modules, .git, venv, etc.
- Content quoted from external sources (check for quotation marks)

## Severity levels

- **High:** Readers often associate it with AI text; replace it
- **Medium:** Common in AI text, with legitimate uses
- **Low:** Overused, and often fine in context

These patterns are a style guide, not proof. People use every one of these words. Do not use this list to accuse a writer of using AI.

Only flag high and medium severity items. Low severity items can be mentioned if there are multiple.

## Examples

**Flagged:**
```
In today's rapidly evolving digital landscape, it's crucial to
delve into how these robust tools can help journalists leverage
cutting-edge technology.
```
→ Multiple issues: "In today's...landscape," "delve," "robust," "leverage," "cutting-edge"

**Flagged:**
```
## Getting Started With Your Project
```
→ Title Case heading; should be "Getting started with your project"

**Clean:**
```
AI tools do three things well: drafting, research, and analysis.
Here's when to use each.
```
