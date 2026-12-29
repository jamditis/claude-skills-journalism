# Gemini CLI capability mapping

Shared skills describe capabilities instead of vendor tool names. Use the platform equivalent:

| Skill references | Gemini CLI equivalent |
|-----------------|----------------------|
| `Read` (file reading) | `read_file` |
| `Write` (file creation) | `write_file` |
| `Edit` (file editing) | `replace` |
| `Bash` (run commands) | `run_shell_command` |
| `Grep` (search file content) | `grep_search` |
| `Glob` (search files by name) | `glob` |
| Task tracking | `write_todos` |
| Load a skill | `activate_skill` |
| `WebSearch` | `google_web_search` |
| `WebFetch` | `web_fetch` |
| Dispatch a subagent | The `generalist` subagent (`codebase_investigator` for reading a codebase) |

## Subagents

Gemini CLI offers each subagent to the model as a tool, and the user can call one with `@generalist`. Fill a skill's prompt template and send it to `generalist`. See [Subagents](https://github.com/google-gemini/gemini-cli/blob/main/docs/core/subagents.md).

## Antigravity CLI

Free accounts and Google AI Pro and Ultra plans moved from Gemini CLI to Antigravity CLI (`agy`) on June 18, 2026. Its tool names differ from this table, so use its own tool list there. See the [transition post](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/).

## Additional Gemini CLI tools

These capabilities are client-specific and are not shared skill requirements:

| Tool | Purpose |
|------|---------|
| `list_directory` | List files and subdirectories |
| `ask_user` | Request structured input from the user |
| `tracker_create_task` | Rich task management (create, update, list, visualize) |
| `enter_plan_mode` / `exit_plan_mode` | Switch to read-only research mode before making changes |
