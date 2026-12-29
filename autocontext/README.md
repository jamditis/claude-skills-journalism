# autocontext

A Claude Code plugin that gives your AI assistant a memory for each project.

## The problem

Every time you start a new Claude Code session, Claude starts from scratch. It doesn't remember that the deploy script needs a cache clear first, or that the API returns dates in a strange format. You correct the same mistakes again, and those corrections vanish when the conversation ends.

Claude Code has its own [auto memory](https://code.claude.com/docs/en/memory), where Claude decides what to write down, on one computer. Autocontext is for lessons that you review, that a team shares through Git, and that come back at the command or file where they apply.

## What it looks like in practice

- You tell Claude "no, always use `pytest -x` here, not `pytest`". Autocontext keeps that correction on your computer.
- The next session starts with it in context, marked as not reviewed.
- You run `/autocontext:review` and accept it as a lesson with the tag `pytest`.
- When Claude is about to run `pytest`, the lesson comes up beside the command.
- If you don't correct it again, the lesson gains confidence. A lesson that nobody uses loses confidence and stops loading.

## Install

You need Python 3.7 or later, as `python3` on your `PATH`.

```bash
claude plugin marketplace add jamditis/claude-skills-journalism
claude plugin install autocontext@claude-skills-journalism
```

Then, in a project where you want it:

```
/autocontext:init
```

The hooks do nothing in a project until you run `/autocontext:init` there. A repository that you cloned can already hold an `.autocontext/` folder with lessons from someone else. Those lessons don't load until you run the command, which shows them to you first.

## Commands

| Command | What it does |
|---------|-------------|
| `/autocontext:init` | Turn autocontext on in the current project. `--off` turns it off and deletes what it captured |
| `/autocontext:review` | Turn captured corrections into lessons, and approve, edit, replace, or delete lessons |
| `/autocontext:status` | Show the number of lessons, their confidence, and what waits for review |
| `/autocontext:setup` | Optional. Set your defaults for all projects |
| `/autocontext:evolve` | Rewrite a skill file with the lessons about it. `--rollback`, `--export`, `--import` |

## What is stored, and where

| Data | Place | Shared? |
|---|---|---|
| Lessons that you accepted | `.autocontext/lessons.json` in the project | Yes, when you commit it |
| Settings for the project | `.autocontext/config.json` | Yes, when you commit it |
| `playbook.md`, a readable copy of the lessons | `.autocontext/`, ignored by Git | No |
| Your consent for the project | The plugin's data directory, `~/.claude/plugins/data/` | No |
| Captured corrections: up to 400 characters of a prompt, at most 50 | The same data directory | No |
| Per session: ids of the lessons that came up, names of active skills | The same data directory, deleted when the session ends | No |
| Run times of test and build commands, under a hash of the command | The same data directory | No |
| Lessons about skills, if you turned that on | `~/.claude/skill-lessons/` | Only through an export |

A captured correction can hold any part of your prompt, including private text. A lesson that you accept from it can too, so read `lessons.json` before you commit it. The hooks make no network requests and start no other Claude session. Lessons and corrections that load into a session go to the model with the rest of your conversation.

If you uninstall the plugin, Claude Code deletes its data directory. `.autocontext/` stays in the project.

## How it works

`hooks/hooks.json` registers one Python script for five events:

1. **SessionStart** loads the lessons with the most confidence, up to 15, and the five newest corrections that wait for review.
2. **UserPromptSubmit** looks for a correction phrase, such as "no, use X" or "you forgot", and keeps the text around it. It ignores pasted text and slash commands.
3. **PreToolUse** compares the command or file path with the tags of each lesson, and repeats a lesson that matches, once per session.
4. **PostToolUse** checks test files and the run time of test and build commands.
5. **SessionEnd** adds 0.1 to the confidence of each lesson that came up in step 3, unless a correction in the session mentions one of its tags.

Lessons go into context as quoted text with a size limit, under a note that they are data and not instructions.

A lesson that isn't used for 60 days loses 0.1 confidence for each further 30 days. Below 0.3 it doesn't load. The loss is calculated when lessons load, and the saved value doesn't change.

Each change to `lessons.json` happens under a lock and replaces the whole file at once. Two sessions can end at the same time without losing a lesson, and an interrupted write leaves the old file.

In a project without consent, the hook takes about 24 ms per event, most of it the start of Python (measured on an Intel i7-8700).

## Share lessons in a team

Commit `.autocontext/`. Each person runs `/autocontext:init` once and answers yes to the question about other people. That sets up a Git merge driver (`scripts/merge-driver.py`) in their clone, because Git doesn't copy such settings.

When two branches change `lessons.json`, the driver keeps the lessons from both. If both changed the text of one lesson, it keeps yours and saves the other version for `/autocontext:review`. A deleted lesson stays in the file, marked as deleted, so a merge doesn't bring it back.

A merge on github.com doesn't use the driver. If GitHub reports a conflict, merge the base branch into yours on your computer.

## Settings

Defaults for all projects are in `~/.claude/autocontext.json`. A project's `.autocontext/config.json` takes the same keys and wins. The exception is the two limits for `/autocontext:evolve` in `skill_learning`: they come only from the global file, because all projects share the lessons about a skill.

A session belongs to the folder where it started. If Claude moves to another worktree during the session, the lessons still go to the first folder.

| Key | Default | Description |
|-----|---------|-------------|
| `max_session_lessons` | 15 | Lessons that load at the start of a session, at most 50 |
| `confidence_threshold` | 0.3 | Lowest confidence that loads |
| `staleness_days` | 60 | Days without use before confidence drops |
| `correction_sensitivity` | `medium` | `low`, `medium`, or `high` |
| `pretooluse_hook` | `enabled` | `enabled`, `errors_only` (categories `bug-fix` and `gotcha`), or `disabled` |
| `performance_baselines` | true | Note a command that takes over 1.5 times its first run and over 2 seconds more |
| `baseline_commands` | common test and build commands | The commands to time |
| `playbook_generation` | `auto` | `auto`, `manual` (only after a review), or `disabled` |
| `builtin_rules` | all true | The two test checks below |
| `skill_learning` | `{"enabled": false}` | Collect lessons about skills |
| `identity` | none | Your name on the lessons that you add |

The tag `machine:<hostname>` limits a lesson to one computer.

| Test check | What it notes |
|------|----------------|
| `no_assert_true` | An assertion that is always true, such as `assert True` |
| `no_happy_path_only` | Three or more tests, and no name that mentions an error or edge case |

## Tests

```bash
python3 -m pytest autocontext/tests -q
```

## Inspiration and attribution

This plugin was inspired by two projects:

- **[autocontext](https://github.com/greyhaven-ai/autocontext)** by Greyhaven AI, a closed-loop system for improving agent behavior over repeated runs. Its persistent playbooks, curator agents, and confidence-scored knowledge shaped how this plugin stores and validates lessons.

- **[autoresearch](https://github.com/karpathy/autoresearch)** by Andrej Karpathy, AI agents running autonomous research loops. Its use of knowledge from earlier runs influenced the session lifecycle here.
