# Codex capability mapping

Shared skills describe capabilities instead of vendor tool names. Tool names differ between Codex versions and models, so trust your actual tool list when it disagrees with this file.

| Skill action | Codex capability |
|---|---|
| Dispatch a subagent | `spawn_agent` |
| Dispatch independent work in parallel | Several `spawn_agent` calls before you wait |
| Wait for results | `wait_agent` (older versions: `wait`) |
| Send more work to the same subagent | `followup_task` (older versions: `send_input`) |
| Track plan progress | `update_plan` |
| Load a skill | Skills load natively; follow the instructions |
| Read or edit files, run commands | The native file and shell tools |

## Subagents

Current Codex releases enable subagents by default. See [Subagents](https://developers.openai.com/codex/subagents) for the settings.

- **Built-in roles:** `default` (general purpose), `worker` (implementation and fixes), and `explorer` (reading a codebase). A skill's "general-purpose" subagent is `default` or `worker`; its `Explore` subagent is `explorer`.
- **Clean context:** If `spawn_agent` has a `fork_turns` option, set it to `"none"`. A full fork copies your whole session into the subagent.
- **Prompt templates:** When a skill has a template (`implementer-prompt.md`, `task-reviewer-prompt.md`, `code-reviewer.md`), fill every placeholder and send the result as the message.
- **Models:** Set the model and the reasoning effort for each dispatch if the tool allows it. Take the model name from your own list, not from a skill.
- **Waiting:** Do local work while subagents run. When you have none, use one long wait instead of many short ones.

## Worktrees and branches

`superjawn:using-git-worktrees` Step 0 and `superjawn:finishing-a-development-branch` Step 2 detect a linked worktree and a detached HEAD with read-only git commands.

In the Codex app, `git worktree add` leaves the task attached to the original checkout, so its diff and pull request controls show the wrong tree. Look for a native worktree tool first.

When the sandbox blocks a branch or a push (a detached HEAD in a managed worktree), commit the work and tell the user to finish with the app's own controls: "Create branch", or "Hand off to local". You can still run tests, stage files, and suggest the branch name, commit message, and pull request text.
