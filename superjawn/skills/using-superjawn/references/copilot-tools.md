# Copilot CLI capability mapping

Shared skills describe capabilities instead of vendor tool names. Use the platform equivalent:

| Skill references | Copilot CLI equivalent |
|-----------------|----------------------|
| `Read` (file reading) | `view` |
| `Write` (file creation) | `create` |
| `Edit` (file editing) | `edit` (some models: `apply_patch`) |
| `Bash` (run commands) | `bash` |
| `Grep` (search file content) | `grep` |
| `Glob` (search files by name) | `glob` |
| Load a skill | `skill` |
| `WebFetch` | `web_fetch` |
| Dispatch a subagent | `task` (see [Agent types](#agent-types)) |
| Parallel independent work | Multiple `task` calls |
| Worker status or output | `read_agent` / `list_agents` |
| Send more work to the same subagent | `write_agent` |
| Ask the user a question | `ask_user` |
| Task tracking | `sql` with the built-in `todos` table |
| `WebSearch` | No equivalent, use `web_fetch` with a search engine URL |
| `EnterPlanMode` / `ExitPlanMode` | No equivalent, stay in the main session |

## Agent types

Copilot CLI's `task` tool accepts an `agent_type` parameter:

| Skill role | Copilot CLI equivalent |
|-------------------|----------------------|
| `general-purpose` | `"general-purpose"` |
| `Explore` | `"explore"` |
| Code reviewer | `"general-purpose"` with the filled `code-reviewer.md` template |

Copilot CLI also has its own `code-review`, `security-review`, and `research` agents. A custom agent does not receive `AGENTS.md` or other instruction files by default, so put the rules it needs in the prompt.

## Async shell sessions

Copilot CLI supports persistent async shell sessions. Treat this as a client-specific capability, not a shared skill requirement:

| Tool | Purpose |
|------|---------|
| `bash` with `async: true` | Start a long-running command in the background |
| `write_bash` | Send input to a running async session |
| `read_bash` | Read output from an async session |
| `stop_bash` | Terminate an async session |
| `list_bash` | List all active shell sessions |

See the [Copilot CLI command reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference) for the current list. On Windows, the shell tools end in `_powershell`.
