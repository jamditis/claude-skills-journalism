---
name: subagent-driven-development
description: Use when executing implementation plans with independent tasks in the current session
---
<!--
Adapted from obra/superpowers subagent-driven-development skill (v5.0.7, updated from v7.1.0),
MIT-licensed, copyright 2025 Jesse Vincent. Modifications copyright 2026 Joe Amditis.
Consumer category: no research phase, since the plan already carries the
research conclusions. Upstream's helper scripts and separate reference files
are not used; the same handoffs are plain git commands here.
See CREDITS.md.
-->

# Subagent-Driven Development

Execute a plan by dispatching a fresh implementer subagent for each task, a task review after each one, and one review of the whole branch at the end. If the client has no subagents, use superjawn:executing-plans.

**Why subagents:** Each one starts with only the context you give it, so it stays focused on its task, and your own context stays free for coordination. Subagents do not inherit your session's history.

**Keep going.** Your human partner asked you to execute the plan, so do not stop between tasks to ask "Should I continue?". When the plan is ambiguous or contradicts itself, decide it from the spec, record the decision in the ledger as a ruling, and continue. Stop and ask only for:

- An irreversible or destructive operation
- A security-sensitive action
- A side effect outside this worktree, such as a merge, a publish, or a push to a shared branch
- A plan so broken that every way forward is a guess

## When to Use

| Situation | Use |
|---|---|
| No written plan | superjawn:writing-plans, or superjawn:brainstorming if there is no design yet |
| A plan whose tasks are mostly independent | This skill |
| Tasks that depend tightly on each other, a small plan, or no subagents | superjawn:executing-plans |
| Unrelated failures without a plan | superjawn:dispatching-parallel-agents |

This skill costs one fresh context for each task and one for each review. In return, a defect is found before the next task builds on it.

## Setup

1. **Workspace.** Use superjawn:using-git-worktrees to verify or create an isolated workspace. If `git branch --show-current` prints `main` or `master`, create a branch before the first edit: `git switch -c <plan-slug>`. "Execute the plan" is not consent to commit to main. Your human partner must say that explicitly.
2. **Freshness.** If the plan was written in an earlier session, or a task depends on an external API or service, run the freshness check from superjawn:executing-plans first.
3. **Ledger.** Each plan has a directory. Its files keep your place when your context is compacted.

   ```bash
   dir=.superpowers/sdd/<plan-slug>
   mkdir -p "$dir" && printf '*\n' > .superpowers/.gitignore
   ```

   If `$dir/progress.md` already exists, a session worked on this plan before. Compare it with `git log` and continue at the first task that is not complete. Do not repeat a complete task. Otherwise create it with the plan's path on the first line.
4. **Read the plan and its spec once.** Look for conflicts between tasks, and between the plan and the spec. The spec wins. Record a ruling for each conflict. Create one task-list item per task.

## The task loop

Run implementers one at a time, because they commit to the same branch.

### 1. Dispatch the implementer

Record the base commit in the ledger: `git rev-parse HEAD`.

Write the task's requirements to `$dir/task-N-brief.md`: the plan's goal, its Global Constraints, and the full text of task N, copied and not retyped. For example:

```bash
{ sed -n '<header-start>,<header-end>p' <plan>; sed -n '<task-start>,<task-end>p' <plan>; } > "$dir/task-N-brief.md"
```

Dispatch with [implementer-prompt.md](implementer-prompt.md). Give the path of the brief, one line on where the task fits, any ruling that affects it, and the path for its report. Do not paste the results of earlier tasks. Everything that you paste stays in your context for the rest of the session.

### 2. Handle the report

- **DONE:** Go to the review.
- **DONE_WITH_CONCERNS:** Read the concerns. Resolve a doubt about correctness or scope before the review. Record the others and continue.
- **NEEDS_CONTEXT:** Send what is missing.
- **BLOCKED:** Change something before you try again: more context, a more capable model, or a smaller task. If the plan is wrong, make a ruling and dispatch with it.

Answer questions completely. Do not rush the implementer past them.

### 3. Review the task

Write the change to a file, so that it does not enter your context:

```bash
{ git log --oneline <base>..HEAD; git diff --stat <base> HEAD; git diff -U10 <base> HEAD; } > "$dir/task-N.diff"
```

Use the base commit you recorded. `HEAD~1` drops all but the last commit of a task.

Dispatch one reviewer with [task-reviewer-prompt.md](task-reviewer-prompt.md). It returns two verdicts: specification compliance and code quality. Both are required. The implementer's self-review does not replace them.

Do not tell the reviewer to ignore an issue or how severe it is. If you expect a false positive, let the reviewer raise it, and then decide. If the reviewer could not verify a requirement from the diff, check it yourself before you mark the task complete.

### 4. Fix and review again

Critical and Important findings, and missing or extra requirements, need a fix. Minor findings go in the ledger as deferred.

1. Send the findings to the implementer that wrote the code. If the client cannot continue that agent, dispatch a new one with the brief, the report, and the findings. Do not fix them yourself, because that change would have no review.
2. Ask the reviewer to check only the findings and the lines the fix changed. New Critical or Important defects in the fix join the list.
3. After two rounds, use a new implementer on a more capable model for the third.
4. After three rounds, stop. Read each open finding and record a ruling: the finding is wrong, it is real and deferred, or it blocks a later task. For a finding that blocks later work, rule on the smallest change that removes the block, or ask your human partner if every option is a guess.

### 5. Complete the task

Add one line to the ledger, then mark the task-list item complete:

```
Task <N>: complete (<base7>..<head7>, review clean | <K> findings deferred)
```

## Finish

1. Run every check that the plan names after its last task, and the project's full test suite.
2. Request one review of the whole branch with superjawn:requesting-code-review. Give the reviewer the spec, the plan, and the ledger's rulings and deferred findings. This is the review that the cross-provider rule applies to.
3. Give all of its findings to one implementer in one dispatch, and have the same reviewer verify the fixes once.
4. In your final message, list every ruling with what it costs if it is wrong, and every deferred finding. The ledger is not committed, so this list is the only place where your human partner sees them.
5. Use superjawn:finishing-a-development-branch.

## Model selection

Choose a model for each dispatch, and name it. If you leave it out, the subagent can inherit the session's model, which is often the most expensive one.

| Work | Model |
|---|---|
| Transcribing code that the plan already contains, or one mechanical edit | Cheapest |
| A task described in prose, several files, debugging, most reviews | Middle tier |
| Architecture, subtle concurrency, the final review, a third fix round | Most capable |

A cheap model that needs three times the turns costs more than a middle-tier model.

## Red Flags

**Never:**
- Skip a task review, or accept a report with only one verdict
- Start the next task while a Critical or Important finding has neither a fix nor a ruling
- Dispatch implementers in parallel on one branch
- Let an implementer or a reviewer dispatch its own subagents. The process already has every review it needs.
- Drop a finding without a ledger entry
