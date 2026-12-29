---
name: ap-style-check
description: Flag common AP Style violations in written content
event: PostToolUse
tools: [Write, Edit]
---

# AP Style check hook

After writing or editing content, scan for common AP Style violations and flag them.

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
              "/absolute/path/to/hooks/ap-style-check.md"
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

## What to check

The AP Stylebook is a paid reference and changes during the year. Check a disputed rule there, and let your newsroom's own style guide win.

### Numbers
- Numbers one through nine should be spelled out
- Exception: ages, percentages, addresses, and money use numerals
- Use "%" with a numeral ("15%"), and "percent" or "percentage" in casual use without one

### Dates and times
- Months with dates should be abbreviated: Jan., Feb., Aug., Sept., Oct., Nov., Dec.
- March, April, May, June, July are never abbreviated
- Times should use a.m./p.m. format: "9 a.m." not "9:00 AM"
- "Noon" and "midnight" not "12 p.m." or "12 a.m."

### Titles
- Formal titles before names should be capitalized: "Mayor Jane Smith"
- Titles after names or alone should be lowercase: "Jane Smith, the mayor"

### Common word choices
- "More than" and "over" are both acceptable for quantities. Follow your newsroom's preference
- "Fewer" for countable items, "less" for mass nouns
- "Said" for attribution, not "stated," "remarked," "noted"

### Formatting
- Headlines should use sentence case, not title case
- No exclamation points in hard news
- Paragraphs should be short (1-3 sentences for news)

## Output format

If violations found, add a note:

```
⚠️ AP Style check:
- Line [X]: [issue] → [suggestion]
- Line [X]: [issue] → [suggestion]

These are non-blocking suggestions. Review before publication.
```

## Non-blocking

This hook provides suggestions only. It does not prevent the write/edit from completing. The goal is awareness, not enforcement.

## Skip conditions

Skip this check for:
- Code files
- Configuration files
- Data files (JSON, YAML, CSV)
- Files in node_modules, .git, venv, etc.

## Examples

**Flagged:**
```
"The mayor stated that 15 percent of residents..."
```
→ "stated" should be "said"; "15 percent" should be "15%"

**Flagged:**
```
"The meeting starts at 9:00 AM on October 15th."
```
→ "9:00 AM" should be "9 a.m."; "October" should be "Oct." with a date; ordinal "15th" should be "15"

**Clean:**
```
"The meeting starts at 9 a.m. Oct. 15."
```
