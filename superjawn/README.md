# superjawn

Agent Skills derived from [obra/superpowers](https://github.com/obra/superpowers) by Jesse Vincent. The first port used v5.0.7. The skills were last compared with v7.1.0 in December 2026, and [CREDITS.md](CREDITS.md) lists what came from it.

The main difference is where research happens. It belongs where work starts without an earlier artifact: `brainstorming`, `systematic-debugging`, and `writing-skills`. `executing-plans` has a short freshness check for plans that may be out of date, and `subagent-driven-development` uses the same check. The other skills trust the artifact they receive. See [the architecture document](https://github.com/jamditis/claude-skills-journalism/blob/master/specs/2026-05-05-superjawn-research-phases-design.md) for the full reasoning.

## Skills

| Skill | Category | Use it to |
|---|---|---|
| `using-superjawn` | Consumer | Find and load the right skill |
| `brainstorming` | Research | Turn an idea into an approved design |
| `writing-plans` | Consumer | Turn a design into a plan with tasks |
| `using-git-worktrees` | Consumer | Isolate the work from the current checkout |
| `executing-plans` | Freshness check | Execute a plan yourself, with one review at the end |
| `subagent-driven-development` | Consumer | Execute a plan with one subagent and one review for each task |
| `dispatching-parallel-agents` | Consumer | Work on unrelated problems at the same time |
| `systematic-debugging` | Research | Find the root cause before a fix |
| `verification-before-completion` | Consumer | Prove a claim before making it |
| `requesting-code-review` | Consumer | Get an independent review of an exact snapshot |
| `receiving-code-review` | Consumer | Check review feedback before acting on it |
| `finishing-a-development-branch` | Consumer | Merge, open a pull request, or keep the branch |
| `writing-skills` | Research | Write a skill and test that it changes behavior |

`test-driven-development` was removed in 2.0.0. Tests now follow evidence-first bug fixing and proportional testing; see the 2.0.0 note in [CREDITS.md](CREDITS.md).

## Standalone by default

You do not need the `superpowers` plugin or any other plugin. Do not enable `superpowers` and `superjawn` together, because their skills answer the same requests. To go back to the original, run `/plugin install superpowers@claude-plugins-official`.

## How each category works

**Research (3 skills).** The research phase runs by default. It uses subagents (in Claude Code: `Explore` for the codebase and `general-purpose` for the web) and records its findings in a file. To skip it, the agent must write down a valid reason.

**Freshness check (1 skill).** The check is skipped by default. It runs when a plan comes from an earlier session, when a task depends on an external API or service, or when work starts from `main` or `master`. The result goes to `.superpowers/exec-journal-<plan-slug>.md`.

**Consumer (9 skills).** These have no research phase.

## Local files

Journals, debugging logs, and mockups go to `.superpowers/` in your project. The skills add a `.gitignore` there, so git ignores them. They stay on your computer until you delete them, and removing a worktree deletes the ones inside it.

## Credits

See [CREDITS.md](CREDITS.md). MIT License.
