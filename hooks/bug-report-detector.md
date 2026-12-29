---
name: bug-report-detector
event: UserPromptSubmit
description: Detects bug reports and reminds Claude to establish the failure before fixing it
match_patterns:
  - "bug"
  - "bugs"
  - "broken"
  - "not working"
  - "doesn't work"
  - "fails"
  - "failed"
  - "failing"
  - "error"
  - "errors"
  - "crash"
  - "crashes"
  - "crashed"
  - "crashing"
  - "fix"
---

# Bug report detection

When the user's message suggests they are reporting a bug or asking for a fix, remind Claude to establish the failure with evidence before it changes code.

## When it runs

When a prompt contains one of the `match_patterns` above.

## Set it up

Copy this file and [`checklist-hook.py`](checklist-hook.py) to a folder such as `~/.claude/hooks/`. Merge this into `~/.claude/settings.json` for every project, or `.claude/settings.json` for one project, and use the real paths:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3",
            "args": [
              "/absolute/path/to/hooks/checklist-hook.py",
              "/absolute/path/to/hooks/bug-report-detector.md"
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

## Response

First check that the message reports a fault. Words such as "error" and "fix" also appear in ordinary editing requests; if that is the case, ignore this hook. Otherwise:

---

**Bug report detected. Establish the failure first:**

1. Reproduce the bug with the cheapest faithful evidence: an existing test, a focused command, a log, or a new failing test.
2. Confirm that it fails for the reported reason.
3. Fix the cause, not the symptom.
4. Prove the fix with the same evidence.
5. Keep a new regression test only when the bug is likely to recur or affects an important contract, non-obvious logic, or high-impact behavior.

---

## Non-blocking

This hook provides guidance but does not block any tools.
