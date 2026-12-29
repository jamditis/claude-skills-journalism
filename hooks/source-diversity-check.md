---
name: source-diversity-check
description: Note when sources in an article may lack diversity of perspective
event: PostToolUse
tools: [Write, Edit]
content_pattern: '["“]'
---

# Source diversity check hook

After writing content with multiple sources, check whether the sourcing reflects diverse perspectives.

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
              "/absolute/path/to/hooks/source-diversity-check.md"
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

### Single-perspective sourcing

```
⚠️ All sources appear to share same viewpoint
   Consider: Are opposing/different perspectives represented?
```

### Authority imbalance

```
⚠️ Sources are all officials/institutions
   Consider: Are affected community members included?
```

### Gender balance

Use only what the story or the source says. Do not guess gender, race, or another trait from a name, a job, or a photo.

```
⚠️ The story identifies every quoted source as a man
   Consider: Does the topic warrant other perspectives?
```

### Expertise diversity

```
⚠️ All experts from same institution/background
   Consider: Would different expertise add value?
```

## Source diversity checklist

```
📋 Source diversity considerations:

Perspective:
- [ ] Multiple viewpoints on contentious issues
- [ ] Critics and supporters both represented
- [ ] Affected parties have voice, not just officials

Demographics:
- [ ] Gender diversity in expert sources
- [ ] Geographic diversity where relevant
- [ ] Age diversity where relevant

Authority levels:
- [ ] Official sources (government, institutions)
- [ ] Expert sources (academics, specialists)
- [ ] Community sources (affected individuals)
- [ ] Advocacy sources (organizations, activists)

Context:
- [ ] Historical context sources
- [ ] Data/research sources
- [ ] On-the-ground observers
```

## Output format

```
⚠️ Source diversity note:

This piece includes [X] quoted sources. Consider:

- All sources appear to be [observation]
- Missing perspective: [suggestion]

Diverse sourcing strengthens journalism and serves readers better.
```

## When diversity matters most

| Story type | Key diversity considerations |
|------------|------------------------------|
| Policy stories | Affected communities, not just officials |
| Expert roundups | Different institutions, methodologies |
| Conflict coverage | All parties to the dispute |
| Community stories | Range of community members |
| Business stories | Workers, not just executives |

## When it matters less

- Breaking news (get what you can, expand later)
- Single-source profiles (by design)
- Direct quotes from documents/statements
- Historical pieces with limited living sources

## Important caveats

This hook raises awareness but:

- **Not a quota system** - Quality matters more than counting
- **Context matters** - Some stories legitimately focus on one perspective
- **Not about false balance** - Don't platform bad-faith actors for "diversity"
- **Time pressure is real** - Do what you can, note limitations

## Non-blocking

This hook prompts reflection, not requirements. Journalists make editorial decisions about sourcing based on the story's needs.

## Skip conditions

Skip for:
- Single-source stories (profiles, interviews)
- Breaking news with limited sourcing time
- Opinion/commentary pieces
- Aggregation of other reporting
