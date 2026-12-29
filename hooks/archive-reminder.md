---
name: archive-reminder
description: Remind to archive URLs when citing web sources in journalism content
event: PostToolUse
tools: [Write, Edit]
content_pattern: 'https?://'
---

# Archive reminder hook

After writing content with URLs, remind to archive web sources for permanence and evidence preservation.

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
              "/absolute/path/to/hooks/archive-reminder.md"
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

## Why archive?

- **Link rot**: Pew Research Center found that [a quarter of the web pages that existed between 2013 and 2023](https://www.pewresearch.org/data-labs/2024/05/17/when-online-content-disappears/) were gone by October 2023
- **Content changes**: Pages are edited, sometimes to remove information
- **Evidence**: Archives provide timestamped proof of what was published
- **Legal**: An archived page can support a claim, but a court may ask who can authenticate it

## What to flag

### News article citations

```
⚠️ Archive: https://example.com/news/article
   → Save to the Wayback Machine and one more archive
```

### Social media posts

```
⚠️ Archive: https://x.com/user/status/123
   → High deletion risk - archive immediately
```

### Government pages

```
⚠️ Archive: https://agency.gov/data/report.pdf
   → Government sites change with administrations
```

### Corporate statements

```
⚠️ Archive: https://company.com/press-release
   → Companies often remove old statements
```

## Archive services

Suggest multiple archives for redundancy:

| Service | URL | Best for |
|---------|-----|----------|
| Wayback Machine | web.archive.org | General web pages |
| Perma.cc | perma.cc | Legal/academic (requires account) |
| Ghost Archive | ghostarchive.org | Social media |

Do not rely on Archive.today (also archive.ph and archive.is) for a citation. Wikipedia stopped accepting its links in February 2026. For evidence, also keep a local copy with the capture time and a hash.

## Output format

```
⚠️ Archive reminder:

URLs in this content should be archived:

- [URL 1]: [archive status if known]
- [URL 2]: Not yet archived

Quick archive links:
- Wayback: https://web.archive.org/save/[URL]
- Ghost Archive: https://ghostarchive.org/

Archived versions protect against link rot and content changes.
```

## Archive citation format

When archived, cite both:

```markdown
Original: https://example.com/article
Archived: https://web.archive.org/web/20260129/https://example.com/article
```

Or inline:

```markdown
According to [the report](https://example.com/report) ([archived](https://web.archive.org/web/20260129/https://example.com/report))...
```

## Priority levels

| Source type | Archive priority |
|-------------|------------------|
| Social media | **Immediate** - high deletion risk |
| Government | **High** - changes with administrations |
| News sites | **Medium** - paywalls may block later |
| Academic | **Low** - usually stable (DOIs preferred) |
| Wikipedia | **Skip** - use permalink instead |

## Integration with web-archiving skill

This hook pairs with the web-archiving skill, which provides detailed archiving workflows. The hook reminds; the skill provides methods.

## Non-blocking

This hook suggests archiving but doesn't require it. Breaking news may not allow time for archiving, that's okay, archive when possible.

## Skip conditions

Skip archive reminders for:

- Internal links (same domain)
- Known permanent identifiers (DOIs, ISBNs)
- Wikipedia (use permanent links instead)
- Already-archived URLs (web.archive.org, perma.cc, ghostarchive.org)
- Code repositories (GitHub, GitLab - generally stable)
