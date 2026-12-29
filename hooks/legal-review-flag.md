---
name: legal-review-flag
description: Flag potentially defamatory or legally risky content for review
event: PostToolUse
tools: [Write, Edit]
---

# Legal review flag hook

After writing content, flag statements that may carry legal risk and should be reviewed before publication.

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
              "/absolute/path/to/hooks/legal-review-flag.md"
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

## What to flag

### Defamation risk

Statements that could be defamatory if false:

```
⚠️ Legal flag: "Smith embezzled funds" - Is this proven? Source?
```

**High-risk patterns:**
- Accusations of crimes
- Allegations of dishonesty, fraud, corruption
- Claims about professional incompetence
- Statements damaging to reputation

### Privacy concerns

```
⚠️ Legal flag: Medical information disclosed - Is this newsworthy? Consent?
```

**Sensitive areas:**
- Medical/health information
- Sexual history or orientation
- Financial details of private individuals
- Minor children's identities
- Home addresses (safety concern)

### Confidential sources

```
⚠️ Legal flag: Source could be identified from details provided
```

**Check for:**
- Details that narrow down who the source could be
- Information only a few people would know
- Job titles or departments with few employees

### Pre-trial publicity

```
⚠️ Legal flag: Detailed crime allegations before trial - Fair trial concerns?
```

### Copyright

```
⚠️ Legal flag: Extended quote from copyrighted work - Fair use applies?
```

## Risk levels

| Level | Description | Action |
|-------|-------------|--------|
| **High** | Accusations of crime, fraud | Must have documentation |
| **Medium** | Negative characterizations | Should have multiple sources |
| **Low** | Potentially embarrassing facts | Consider newsworthiness |

## Output format

```
⚠️ Legal review flags:

HIGH RISK:
- Line [X]: Accusation of [crime/misconduct] - Ensure documentation exists

MEDIUM RISK:
- Line [X]: Characterization of [person] - Verify with multiple sources

PRIVACY:
- Line [X]: [Type of information] - Confirm newsworthiness justifies disclosure

Consider legal review before publication for flagged items.
```

## Defense reminders

This is a prompt for a lawyer or editor, not legal advice. The usual defenses in the United States are below; other countries differ, and some put the burden of proof on the publisher.

- **Truth**: The statement is substantially true, and you can show it
- **Fair report**: An accurate and fair account of an official proceeding or record, with attribution
- **Opinion**: It does not state or imply a false fact. The label "opinion" alone does not protect a statement
- **Public figure**: A public official or figure must prove actual malice, which means knowledge that the statement was false or reckless disregard for the truth

## Non-blocking

This hook flags for review but doesn't prevent publication. Journalists and editors make the final call, ideally with legal counsel for high-risk items.

## Skip conditions

Skip for:
- Clearly fictional content
- Content about the writer themselves
