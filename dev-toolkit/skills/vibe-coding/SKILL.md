---
name: vibe-coding
description: Plan, checkpoint, and test a build in which an AI coding agent writes most of the code. Use when the user asks how to run such a project, wants to recover from repeated failed AI fixes, or needs instruction files that several coding tools share. Not for ordinary coding requests.
---

# Vibe coding

A way to build software with an AI coding agent and still know what the code does, whether it works, and how to go back.

## Plan before the first edit

1. Ask the agent to write a plan in a Markdown file: the outcome, the parts, and the check that proves each part.
2. Edit the plan. Delete what is not needed. Move later ideas to a separate section so that the agent does not build them now.
3. Build one part at a time. Mark a part complete only after its check passes, then commit it.

The plan file also lets a new session continue the work without the old conversation.

## Use git as the undo button

The undo in an AI tool may not cover files that a shell command changed. Git covers every committed file.

- Start each attempt on its own branch: `git switch -c feature/name`.
- Commit each working step in small pieces.
- Read `git diff` before each commit. Look for edits that you did not ask for.
- To park a bad attempt, run `git stash -u`, which includes new files. `git switch -` returns to the previous branch.
- `git restore .`, `git reset --hard`, and `git clean -fd` destroy uncommitted work. Check `git status` first. Preview a clean with `git clean -nd`.

After several failed attempts, the branch usually holds pieces of each one. When you know the solution, start a branch from main and implement only that.

## Test what the user does

- Write or agree on the test before the change. It tells the agent what must work and what must not move.
- Prefer a few tests that follow a real user path through the app. Add unit tests for calculations, parsing, and permission rules.
- Run the full relevant suite before starting the next part, because an agent can change unrelated logic.
- Do not let the agent delete, skip, or loosen a test to get a pass. Ask why the test fails.
- Open the app and use the changed feature. A passing suite does not show a broken layout.

## Fix bugs without guessing

1. Give the agent the full error, the steps that cause it, and the expected result.
2. Ask for the possible causes and the evidence for each before any edit.
3. If the cause is not visible, add a log line or a failing test that separates the candidates.
4. If a fix fails, remove it before trying the next one.
5. After two or three failures, start a new session with a short brief: the symptom, what was tried, and what each attempt showed. A different model may also help.

## Check before you ship

The person who ships the code is responsible for it. Before release:

- Ask the agent to explain each part that handles money, sign-in, permissions, or personal data, then check the explanation against the code.
- Confirm that every new dependency exists, is the package you meant, and is maintained. Agents sometimes invent package names, and attackers register them.
- Keep secrets out of prompts, code, and client bundles.
- Test access rules as a signed-out user and as the wrong user.
- For a decision that is hard to reverse, get a review from a second model or a person who knows the area.

## Share one instruction file

Put project rules in [`AGENTS.md`](https://agents.md/), which most coding agents read. Add a tool-specific file only for a rule that the shared file cannot express. These conventions were checked in December 2026:

| Tool | Reads `AGENTS.md` | Its own files |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/memory) | Yes, from 2.1.281, when no `CLAUDE.md` or `CLAUDE.local.md` applies | `CLAUDE.md`, `.claude/rules/*.md` |
| [Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md) | Yes | `AGENTS.override.md` |
| Cursor | Yes | `.cursor/rules/*.mdc` |
| [GitHub Copilot](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions) | Yes | `.github/copilot-instructions.md`, `.github/instructions/*.instructions.md` |
| Cline | Yes | `.clinerules/`, `.cline/rules/` |
| Devin Desktop (formerly Windsurf) | Yes | `.devin/rules/*.md` |
| Kiro | Yes | `.kiro/steering/*.md` |
| Antigravity | Yes | `GEMINI.md`, `.agents/rules/*.md` |
| [Aider](https://aider.chat/docs/usage/conventions.html) | Only if listed under `read:` in `.aider.conf.yml` | any file listed there |

If the project already has a `CLAUDE.md`, put `@AGENTS.md` on its first line so that Claude Code loads both. A sentence that says "read AGENTS.md" does not import the file.

Some older setups need to move: the Roo Code extension shut down in May 2026, Continue is no longer developed, and Amazon Q Developer's IDE plugins lose support on April 30, 2027.

## Give the agent better material

- Point to a working example in the same repository and say which part to follow.
- Link or save the current documentation for the library version in use. A model can remember an older API.
- Prefer a stack that you can debug yourself and that has good documentation.
- Split a file that is hard to review. Keep public interfaces stable while the inside changes.
- Paste a screenshot when the fault is visual.
- For an uncertain feature, build a small prototype outside the project first, then implement the lesson cleanly.
- Run two agents at the same time only in separate branches or `git worktree` directories.

## Reference files

Read [Complexity and readability](references/complexity-and-readability.md) before a complexity pass or a substantial branching change.

Read [Invariants and proportional care](references/invariants-and-proportional-care.md) when a change affects stored state, trust boundaries, error recovery, or a reported bug.
