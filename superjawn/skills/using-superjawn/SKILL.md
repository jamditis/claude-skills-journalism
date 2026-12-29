---
name: using-superjawn
description: Establishes how to find and use skills before any response or action. Use when starting any conversation.
---
<!--
Adapted from obra/superpowers using-superpowers skill (v5.0.7, updated from v7.1.0),
MIT-licensed, copyright 2025 Jesse Vincent. Modifications copyright 2026 Joe Amditis.
Renamed from using-superpowers so the skill matches this plugin.
See CREDITS.md.
-->

<SUBAGENT-STOP>
If you were dispatched as a subagent to do a specific task, ignore this skill.
</SUBAGENT-STOP>

# Using Skills

## The Rule

**Check for relevant skills BEFORE any response or action**, including clarifying questions, reading files, and exploring the codebase. If there is even a small chance that a skill applies, load it. If it turns out not to fit, you don't have to use it.

1. Load the skill with the client's skill tool, and announce it: "Using [skill] to [purpose]".
2. If the skill has a checklist, create one task-list item for each checklist item.
3. Follow the skill.

Read the current version each time. Do not work from memory, because skills change.

## Which skill first

Process skills come before implementation skills, because they decide how to approach the task:

- "Let's build X" → superjawn:brainstorming, then implementation skills
- "Fix this bug" → superjawn:systematic-debugging, then domain skills

Before you enter a client's plan mode for new work, check whether superjawn:brainstorming has run.

Some skills are strict (debugging, verification): follow them exactly. Others are patterns: adapt them to the context. The skill says which.

## Instruction priority

1. **User's explicit instructions** (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, and direct requests), highest priority
2. **superjawn skills**, over the client's default way of working
3. **The client's defaults**

If the project instruction file says "skip the research phase" and a skill says "always research first", follow the user. But "Add X" or "Fix Y" says what to do, not how. It is not an instruction to skip a workflow. Skills never override the client's safety and permission rules.

## Red flags

These thoughts mean that you are about to skip a skill:

| Thought | Reality |
|---------|---------|
| "This is just a simple question" | Questions are tasks. Check for skills. |
| "I need more context first" | Skill check comes BEFORE clarifying questions. |
| "Let me explore the codebase first" | Skills tell you HOW to explore. Check first. |
| "This doesn't need a formal skill" | If a skill exists, use it. |
| "I remember this skill" | Skills change. Read the current version. |
| "The skill is overkill" | Simple things become complex. Use it. |
| "I'll just do this one thing first" | Check BEFORE doing anything. |

## How to load skills

- **Claude Code:** the `Skill` tool
- **Codex:** skills load from the skill catalog; open the listed `SKILL.md`
- **Copilot CLI:** the `skill` tool
- **Gemini CLI:** the `activate_skill` tool
- **Other clients:** see the client's documentation

Skills name capabilities ("dispatch a subagent", "create a task list") instead of vendor tools. For the matching tool names, see `references/codex-tools.md`, `references/copilot-tools.md`, or `references/gemini-tools.md`.
