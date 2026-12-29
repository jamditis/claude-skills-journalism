---
name: deadline-tracker
description: Surface upcoming deadlines from editorial workflow at session start
event: SessionStart
watch_files:
  - "deadlines.md"
  - "deadlines.yaml"
  - "editorial/deadlines.yaml"
  - "editorial-calendar.md"
  - "assignments.md"
  - "story-tracker.md"
  - ".claude/deadlines.json"
---

# Deadline tracker hook

At the start of a session, check for and surface upcoming deadlines from editorial workflow files.

## When it runs

At the start of a new session, if the project has one of the `watch_files` above. The script gives Claude today's date and the files that it found.

## Set it up

Copy this file and [`checklist-hook.py`](checklist-hook.py) to a folder such as `~/.claude/hooks/`. Merge this into `~/.claude/settings.json` for every project, or `.claude/settings.json` for one project, and use the real paths:

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|clear",
        "hooks": [
          {
            "type": "command",
            "command": "python3",
            "args": [
              "/absolute/path/to/hooks/checklist-hook.py",
              "/absolute/path/to/hooks/deadline-tracker.md"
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

## What to look for

### Deadline patterns in content

Look for patterns like:

```markdown
**Deadline:** January 30, 2026
**Due:** 5pm Friday
**Publish date:** Feb 1
- [ ] Due: [date]
```

### Time-sensitive items

```markdown
- FOIA response due: [date]
- Embargo lifts: [date/time]
- Event date: [date]
- Source callback by: [date]
```

## Output format

At session start, if deadlines found:

```
📅 Upcoming deadlines:

TODAY:
- [Story slug]: Draft due 5pm

THIS WEEK:
- [Story slug]: Publish Wednesday
- [FOIA request]: Response deadline Friday

UPCOMING:
- [Event]: Feb 15
- [Embargo]: Lifts Feb 10 at 12:01am ET

Would you like to focus on any of these?
```

## Deadline file format

If project uses a dedicated deadline file, suggested format:

```yaml
# deadlines.yaml
deadlines:
  - slug: city-budget-story
    type: draft
    due: 2026-01-30T17:00:00
    assignee: reporter-name

  - slug: council-meeting
    type: publish
    due: 2026-02-01T06:00:00

  - slug: foia-police-records
    type: response-due
    due: 2026-02-17
    notes: "20 working days from the Jan. 16 request"
```

## Integration with editorial-workflow skill

This hook complements the editorial-workflow skill by:

1. Reading deadline data the skill helps create
2. Surfacing time-sensitive items proactively
3. Helping journalists prioritize session work

## Silence conditions

Don't show deadline reminder if:

- All deadlines are more than 2 weeks out
- User is clearly working on something else

## Customization

Add your own file to `watch_files`. Put other preferences in the project's `CLAUDE.md` or `AGENTS.md`:

```markdown
## Deadline tracking

Deadline file: `editorial/deadlines.yaml`
Alert window: 7 days
Exclude types: [meeting, call]
```

## Non-blocking

This is informational. The hook surfaces deadlines but doesn't prevent any actions. Journalists manage their own time.

## Privacy note

Deadline information may be sensitive (story slugs, source names). The script sends nothing itself, but Claude reads the file, so its content goes to the model provider. Keep confidential source names out of deadline files.
