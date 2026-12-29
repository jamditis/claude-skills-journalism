---
name: pre-publish-checklist
description: Remind the user about verification, legal review, and publication checks after Claude edits copy
event: Stop
---

# Pre-publish checklist hook

When completing a task that appears to involve journalism content ready for publication, display a reminder checklist.

## When it runs

When Claude ends a turn in which it wrote or edited copy: a `.md`, `.txt`, or `.html` file that is not a project document such as `README.md`. It shows you a one-line reminder with the path of this file. It does not start another turn.

## Set it up

Copy this file and [`checklist-hook.py`](checklist-hook.py) to a folder such as `~/.claude/hooks/`. Merge this into `~/.claude/settings.json` for every project, or `.claude/settings.json` for one project, and use the real paths:

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3",
            "args": [
              "/absolute/path/to/hooks/checklist-hook.py",
              "/absolute/path/to/hooks/pre-publish-checklist.md"
            ],
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

On Windows, set `command` to `py`. The script needs Python 3 and nothing else. It reads the session transcript on your computer to find the edited file.

## Checklist

```
📋 Pre-publish checklist

Before publication, verify:

### Accuracy
- [ ] All facts independently verified
- [ ] Statistics sourced and double-checked
- [ ] Quotes accurate (check against recording/transcript)
- [ ] Names and titles correct
- [ ] Dates and numbers accurate

### Fairness
- [ ] All relevant parties contacted for comment
- [ ] Response deadline was reasonable
- [ ] Opposing viewpoints fairly represented
- [ ] No cherry-picked quotes or data

### Legal
- [ ] No defamation risk (statements supported by evidence)
- [ ] No privacy violations
- [ ] Copyright/fair use reviewed for images
- [ ] Confidential sources properly protected

### Style
- [ ] AP Style applied
- [ ] No AI-generated patterns ("delve," "landscape," etc.)
- [ ] Headline is accurate (not clickbait)
- [ ] Appropriate length for format

### Metadata
- [ ] SEO elements filled
- [ ] Categories/tags applied
- [ ] Author byline correct
- [ ] Publication date set

### Final
- [ ] Editor has reviewed
- [ ] Copy edit complete
- [ ] One more read-through for typos

This is a reminder, not a blocker. Use your judgment.
```

## Non-blocking

This hook is purely informational. It reminds the user but does not prevent task completion or require confirmation.

## Purpose

Journalists working with AI assistance may move faster than traditional workflows. This hook serves as a "pause and verify" moment before publication, encouraging the verification habits that maintain credibility.

The goal is not to slow down or annoy, it's to build in a systematic reminder of professional standards.
