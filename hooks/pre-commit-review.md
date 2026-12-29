---
name: pre-commit-review
event: PreToolUse
tools:
  - Bash
description: Show Claude the changes at each commit with a short checklist, and ask the user first when a change removes a safety rule
---

# Pre-commit review

When Claude runs `git commit`, this hook gives it the staged and unstaged changes and a short checklist. Reading the diff is the cheapest place to catch an accidental deletion, a leftover debug line, or a removed guardrail.

## When it runs

On a `Bash` tool call that runs `git commit`, also after `cd`, `git -C`, or `&&`. Every other command passes without output.

The hook shows the staged changes and the unstaged changes to tracked files, under separate labels. It does not work out which of the unstaged changes the command takes, so some of them may not be in the commit.

The hook runs before Git changes anything. When the same command runs `git add`, `git rm`, or `git mv` first, the hook lists that step and the untracked files by name. A removal by `git rm` in the same command does not trigger the question below. Run it as a separate command first to get the full review.

A diff over 200 lines is cut, with its full length noted. An amended commit shows only the new changes.

## What happens

- **An ordinary commit proceeds.** Claude Code delivers the diff together with the result of the command, so Claude reads it after a local commit and before a push. If something is wrong, Claude tells you and corrects it.
- **A removed safety rule asks you first.** The hook looks for removed lines, staged or unstaged, with words such as "no exceptions", "mandatory", "must not", or "do not push", and shows them to you. A line that moved within the same file does not count.

The checklist:

1. Every removed line was removed on purpose.
2. No debug line, secret, or unrelated change is included.
3. The message explains why, not only what.

This hook is a review aid, not a secret scanner or a security boundary. It fails open: if it cannot read a command, the commit proceeds and the reason goes to stderr.

## Set it up

Copy [`pre-commit-review.py`](pre-commit-review.py) to a folder such as `~/.claude/hooks/`. Merge this into `~/.claude/settings.json` with the real path:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "if": "Bash(git *)",
            "command": "python3",
            "args": ["/absolute/path/to/hooks/pre-commit-review.py"],
            "timeout": 15
          }
        ]
      }
    ]
  }
}
```

On Windows, set `command` to `py`. The script needs Python 3 and Git.

To confirm every commit yourself, add `"ask": ["Bash(git commit *)"]` to `permissions` in the same file.
