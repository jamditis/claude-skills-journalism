---
name: claude-md-updater
description: Turn lessons from the current session into an edit of AGENTS.md or CLAUDE.md, shown as a diff for approval first. Use when the user asks to save a lesson, remember something for the project, or update its instruction file.
---

# Project instruction updater

Analyze the current conversation to identify information worth persisting in the project's instruction file, then propose the edits for approval before writing anything.

Resolve the target before drafting:

1. If only one of `AGENTS.md` and `CLAUDE.md` exists, update that one.
2. If both exist and either imports the other, update the imported file.
3. If both exist and neither imports the other, ask which one is canonical. By default, Claude Code reads only `CLAUDE.md` in this case, and Codex reads only `AGENTS.md`.
4. If neither exists, create `AGENTS.md`.
5. In a subdirectory with its own instruction file, put a rule that applies only there in that file.

Claude Code 2.1.277 and later [reads `AGENTS.md`](https://code.claude.com/docs/en/memory#agents-md) when there is no `CLAUDE.md`, `.claude/CLAUDE.md`, or `CLAUDE.local.md` in the working directory or above it. Propose a one-line `CLAUDE.md` that contains `@AGENTS.md` only if someone on the project uses an older version, keeps a `CLAUDE.local.md`, or has a `CLAUDE.md` in a parent directory.

## What to look for

### 1. Hard-won lessons
- Debugging sessions that revealed non-obvious causes
- Workarounds for platform or tool limitations
- Anti-patterns discovered through failure
- "The real problem was..." moments

### 2. New infrastructure
- New services deployed
- New endpoints or URLs
- New file paths or directories
- New credentials or tokens (reference only, never the values)

### 3. New workflows
- Commands that solve recurring problems
- Multi-step processes that work well
- Integration patterns between systems

### 4. Updated information
- Changed ports, IPs, or URLs
- New capabilities added to existing systems
- Deprecated or removed features

## Analysis process

1. **Review the conversation** for a cause that took time to find, a correction from the user, a new or changed path or service, and a command that finally worked. Confirm each one against the repository or the command output; a guess from early in the session is not a lesson.

2. **Categorize findings.** Only durable facts belong in the project instruction file:
   - Hard-won lessons go to the "Hard-won lessons" section
   - Infrastructure changes update the relevant section
   - New workflows go to the appropriate section
   - Transient, session-specific notes do **not** go in the project instruction file (see "What not to persist")

3. **Build the exact diff.** Produce a unified diff against the resolved instruction file showing the precise lines and sections to add or change. This diff is what the user approves, not a summary of it.

4. **Present the diff for approval** and write nothing until the user approves.

## Output format

Show the exact patch first, then a short summary grouped by category:

````
## Proposed project instruction updates

```diff
--- a/AGENTS.md
+++ b/AGENTS.md
@@ section being changed @@
 existing context line
+new durable lesson, infra fact, or workflow
```

Summary of the diff above:
- Hard-won lessons: [one line, if any]
- Infrastructure updates: [one line, if any]
- New workflows: [one line, if any]

Apply this diff? Nothing is written until you approve.
````

## What not to persist

The project instruction file is shared by the team, checked into git, and loaded into every session. Use it for facts that stay true, not a running log. Keep these items out:

- Transient "what we did today" session summaries
- Anything that changes frequently
- Personal preferences of one user
- Facts that the code, its configuration, or git history already shows
- Rules that a linter, test, or hook can enforce

Personal notes belong in the client's memory feature (in Claude Code, auto
memory at `~/.claude/projects/<project>/memory/`) or in the user's own
instruction file (`~/.claude/CLAUDE.md` or `~/.codex/AGENTS.md`).

Claude Code also reads a gitignored `CLAUDE.local.md`. In a project without a
`CLAUDE.md`, adding one stops Claude Code from reading `AGENTS.md`. Offer it
only when the project has a `CLAUDE.md` that imports `AGENTS.md`.

## Rules

1. **Never add sensitive values.** Reference where a credential is stored; never include the actual token.
2. **Keep it concise.** Target under 200 lines. When you add a line, look for one that is out of date and can go.
3. **Avoid duplication.** Check whether the information already exists before adding it.
4. **Match the existing style.** Follow the tone and format of the current file.
5. **Write instructions, not stories.** Say what to do and, in a few words, why. Leave out dates and the history of the bug.
