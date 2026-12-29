---
name: finishing-a-development-branch
description: Use when implementation is complete, all tests pass, and you need to decide how to integrate the work
---
<!--
Adapted from obra/superpowers finishing-a-development-branch skill (v5.0.7,
updated from v7.1.0), MIT-licensed, copyright 2025 Jesse Vincent. Modifications
copyright 2026 Joe Amditis.
Consumer category: no research phase. The pull request rules in Option 2 are local.
See CREDITS.md.
-->

# Finishing a Development Branch

## Overview

**Core principle:** Verify tests → Check the workspace → Present options → Execute the choice → Clean up.

**Announce at start:** "I'm using the finishing-a-development-branch skill to complete this work."

## Files that were never committed

A file that was never committed exists only in this worktree. Git history cannot bring it back. "Clean up", "remove the worktree" and "delete the branch" do not cover these files. Do not remove them with `rm`, `git clean`, `git stash`, `git restore`, or `git worktree remove --force` until your human partner decides about these specific files. If they do not answer, keep the files and the worktree, finish the rest, and end with the file list and the question.

## Step 1: Verify tests

Run the project's full test suite on the tree you are about to integrate. If tests fail, show the failures and stop. The options come after a green suite.

## Step 2: Check the workspace

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" && pwd -P)
printf 'git dir:  %s\ncommon:   %s\nworktree: %s\nbranch:   %s\n' \
  "$GIT_DIR" "$GIT_COMMON" "$(git rev-parse --show-toplevel)" "$(git branch --show-current)"
git worktree list --porcelain | head -1   # the main checkout
git status --porcelain -uall
git status --porcelain --ignored | grep '^!!'
find .superpowers -type f ! -name .gitignore 2>/dev/null
```

Write these values down. Step 5 runs from another directory.

- **The two directories differ:** You are in a linked worktree.
- **The branch line is empty:** This is a detached HEAD, which the client manages. Offer only options 2 and 3, and do not remove the workspace.
- **One of the last three commands prints files:** They exist only here. `git worktree remove` refuses to run for the files from the first command, but it deletes ignored files (the `!!` lines), such as `.env.local`, a local database, or the logs in `.superpowers/`, without a warning. You may ignore directories that an install or a build creates again, such as `node_modules/`. You may delete the journal or workspace of the plan you just finished, after its rulings and deferred findings are in the pull request or your final message. Everything else needs a decision.

## Step 3: Determine the base branch

The base is the branch this work forked from. The plan, the conversation, or the pull request usually names it. If nothing does, ask: "This branch split from <best guess> - is that correct?" A merge into the wrong base is expensive to undo.

## Step 4: Present options

Present exactly these options, without extra explanation, and wait for the answer:

```
Implementation complete. What would you like to do?

1. Merge back to <base-branch> locally
2. Push and create a Pull Request
3. Keep the branch as-is (I'll handle it later)

Which option?
```

Do not offer to discard the work. That happens only when your human partner asks for it.

## Step 5: Execute the choice

### Option 1: Merge locally

Run this from the main checkout, because a branch cannot be checked out in two worktrees:

```bash
cd <main-checkout>
git status --short            # stop if this checkout has other work in it
git checkout <base-branch>
git pull --ff-only
git merge <feature-branch>
<test command>
```

If tests fail on the merged result, stop and investigate. Keep the branch and the worktree. Nothing has been pushed.

If they pass, clean up the worktree (Step 6), and then run `git branch -d <feature-branch>`.

### Option 2: Push and create a pull request

Before you push:

- Keep the PR to one concern. Split unrelated changes into separate PRs, or stack them.
- Get the independent cross-provider review on the exact head (see superjawn:requesting-code-review).
- Run the checks locally first. Push once when the branch is ready, so hosted CI runs once.

```bash
git push -u origin <feature-branch>
# From a detached HEAD: git push origin HEAD:refs/heads/<new-branch>
gh pr create --base <base-branch> --title "<title>" --body-file <file>
```

Follow the repository's PR template. If it has none, write a summary (2-3 bullets of what changed), how it was verified, and `Refs #<issue>`. Copy the deferred findings and rulings from the plan's execution under "Deferred items", because that list outlives the session.

Use `Refs #n` when the repository deploys after merge, and close the issue only after a live check. Use a closing keyword only when merge itself makes the change live. For a stacked PR, state its parent PR, base branch, and position in the stack.

Merging is a separate decision. Do not merge a PR without the owner's explicit approval for that PR.

Keep the worktree. Review feedback gets fixed there.

### Option 3: Keep as-is

Report: "Keeping branch <name>. Worktree preserved at <path>."

### Discard, only on request

Confirm first:

```
This will permanently delete:
- Branch <name>
- All commits: <commit-list>
- Worktree at <path>
- Files that were never committed: <file-list>

Type 'discard' to confirm.
```

Wait for that exact word. Then clean up the worktree (Step 6) and run `git branch -D <feature-branch>`. Git does not delete a branch that is checked out, so in a normal checkout run `git switch <base-branch>` first. If changed files block the switch and the confirmation named them, use `git switch --discard-changes <base-branch>`. Delete the untracked files that the confirmation named one by one.

## Step 6: Clean up the worktree

Do this only after a local merge, a confirmed discard, or a merged PR.

- **Normal checkout:** There is no worktree to remove.
- **A native tool made the worktree:** Use that tool's exit or remove action (in Claude Code: `ExitWorktree`).
- **The worktree is under `.worktrees/`, `worktrees/`, or the directory your instructions name:** Run Step 2's three file checks again. When they print nothing that needs a decision, run this from the main checkout:

```bash
git worktree remove <worktree-path>
```

- **Any other worktree:** Leave it. Another tool or person made it.

If files still need a decision, show the list and ask:

```
These files in <path> were never committed and exist nowhere else:

<file list>

a. Commit them to <branch>, then I remove the worktree
b. Move them to <main-checkout>, then I remove the worktree
c. Delete them permanently
d. Leave the worktree as it is
```

After a confirmed discard, the list in that confirmation already covers the files it named.

## Quick reference

| Option | Merge | Push | Worktree | Branch |
|--------|-------|------|----------|--------|
| 1. Merge locally | Yes | No | Remove | Delete |
| 2. Create PR | No | Yes | Keep | Keep |
| 3. Keep as-is | No | No | Keep | Keep |
| Discard (on request) | No | No | Remove | Force delete |

## Red flags

**Never:**
- Merge without verifying tests on the result
- Force-push without an explicit request. A rejected push means the remote moved, so investigate.
- Use `--force` because a worktree removal was refused. The refusal means that files exist only there.
- Treat "merged" as "live" when a deploy step remains

## Reference files

Read [Claims and cleanup](references/claims-and-cleanup.md) when releasing claims, handling stacked pull requests, or cleaning up after merge.
