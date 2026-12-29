---
name: pre-commit-review
event: PreToolUse
tools:
  - Bash
description: Show Claude the diff of each commit with a short checklist, and ask the user before a commit that removes a safety rule
---

# Pre-commit review

When Claude runs `git commit`, this hook gives it the diff that the commit captures and a short checklist. Reading the diff is the cheapest place to catch an accidental deletion, a leftover debug line, or a removed guardrail.

## When it runs

On a `Bash` tool call that runs `git commit`, also after `cd`, `git -C`, or `&&`. Every other command passes without output.

The hook reads the diff that the command will commit:

| Command | Diff |
|---|---|
| `git commit` | Staged changes |
| `git commit -a` | Staged and unstaged changes to tracked files |
| `git commit <path>` | Staged and unstaged changes to all tracked files |
| `git add ... && git commit` | The same, and a list of untracked files |

The last two can show more than the commit takes, because the hook runs before Git changes anything. For the same reason, a `git rm` or `git mv` in the same command is listed by name, without its content, and does not trigger the question below. Run it as a separate command first to get the full review.

A diff over 200 lines is cut, with its full length noted. An amended commit shows only the new changes.

## What happens

- **An ordinary commit proceeds.** Claude Code delivers the diff together with the result of the command, so Claude reads it after a local commit and before a push. If something is wrong, Claude tells you and corrects it.
- **A commit that removes a safety rule asks you first.** The hook looks for removed lines with words such as "no exceptions", "mandatory", "must not", or "do not push", and shows them to you. A line that only moved does not count.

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
