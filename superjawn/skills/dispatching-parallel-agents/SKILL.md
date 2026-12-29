---
name: dispatching-parallel-agents
description: Use when 2+ independent problems, such as unrelated test failures, can be worked on at once without shared state
---
<!--
Adapted from obra/superpowers dispatching-parallel-agents skill (v5.0.7, updated from v7.1.0),
MIT-licensed, copyright 2025 Jesse Vincent. Modifications copyright 2026 Joe Amditis.
Consumer category: no research phase.
See CREDITS.md.
-->

# Dispatching Parallel Agents

## Overview

Unrelated problems (different test files, different subsystems, different bugs) waste time when you investigate them one after the other. Give each one to a subagent or parallel worker, if your client supports them. Workers do not inherit your session's context or history, so you construct exactly what each one needs. This also keeps your own context free for coordination. If the client has no workers, do the same tasks in sequence in the current session.

**Core principle:** One agent per independent problem domain, all dispatched together.

To execute the tasks of a written implementation plan, use superjawn:subagent-driven-development. It runs implementers one at a time because they commit to one branch.

## When to Use

**Use when:**
- 2+ failures have different root causes
- Each problem can be understood without context from the others
- No worker edits a file, database, port, or other resource that another worker uses

**Don't use when:**
- The failures may be related: fixing one might fix the others, so investigate them together first
- You need to understand the full system state, or you don't know what is broken yet
- The workers would edit the same files. Separate worktrees prevent collisions while they work, but you still have to merge the results

## The Pattern

### 1. Identify independent domains

Group failures by what is broken:
- File A tests: tool approval flow
- File B tests: batch completion behavior
- File C tests: abort functionality

Fixing tool approval does not affect the abort tests, so each group is one domain.

### 2. Write a focused prompt for each agent

Each prompt has:
- **Scope:** one test file or subsystem
- **Context:** the error messages and test names, pasted in
- **Constraints:** what the agent must not change
- **Output:** what the agent must return

```markdown
Fix the 3 failing tests in src/agents/agent-tool-abort.test.ts:

1. "should abort tool with partial output capture" - expects 'interrupted at' in message
2. "should handle mixed completed and aborted tools" - fast tool aborted instead of completed
3. "should properly track pendingToolCount" - expects 3 results but gets 0

These look like timing issues, but confirm the cause first. Your task:

1. Read the test file and understand what each test verifies
2. Identify the root cause: a timing issue in the test, or a bug in the code?
3. Fix the cause. Replace arbitrary timeouts with event-based waiting.
   Do not just increase timeouts, and do not change an expected value
   unless the specification says the test is wrong.

Change only this test file and src/agents/abort.ts. Do not dispatch other agents.

Return: the root cause, what you changed, and the test command with its result.
```

| Weak prompt | Better prompt |
|---|---|
| "Fix all the tests" | "Fix agent-tool-abort.test.ts" |
| "Fix the race condition" | The error messages and test names |
| No limits on what may change | "Change only these files" |
| "Fix it" | "Return the root cause and the changes" |

### 3. Dispatch all of them in one response

Put every dispatch call in the same response. One dispatch per response runs them one after the other.

```text
Worker A: Fix agent-tool-abort.test.ts failures.
Worker B: Fix batch-completion-behavior.test.ts failures.
Worker C: Fix tool-approval-race-conditions.test.ts failures.
```

### 4. Review and integrate

When the agents return:
1. Read each summary, then check it against the diff. Agents can report success they did not reach, and they can make the same mistake many times.
2. Check whether two agents changed the same code.
3. Run the full test suite on the combined result.
