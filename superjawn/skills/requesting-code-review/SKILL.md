---
name: requesting-code-review
description: Use when completing tasks, implementing major features, or before merging to verify work meets requirements
---
<!--
Adapted from obra/superpowers requesting-code-review skill (v5.0.7, updated from v7.1.0),
MIT-licensed, copyright 2025 Jesse Vincent. Modifications copyright 2026 Joe Amditis.
Consumer category: no research phase. The cross-provider rule and the exact
snapshot rule are local.
See CREDITS.md.
-->

# Requesting Code Review

Dispatch a code reviewer to catch issues before they cascade. Give the reviewer precise context instead of the session history. This keeps the reviewer focused on the work product, not your thought process, and preserves your own context. If the client has no worker capability, do the same review yourself in a separate pass.

**Core principle:** Review early, review often.

**Independence rule:** Before merge, the independent review comes from a model provider other than the one that wrote the code. Scale the reviewer's effort to risk: low for a trivial change, high for behavior, security, data, or broad changes. A same-provider review can still catch issues during a task, but it does not count as the independent review.

## When to Request Review

**Mandatory:**
- After completing a major feature
- Before merge to main

**Optional but valuable:**
- When stuck (fresh perspective)
- Before refactoring (baseline check)
- After fixing a complex bug

superjawn:subagent-driven-development and superjawn:executing-plans already include their own reviews. Do not add another review for each task of a plan they run.

## How to Request

**1. Get the range:**
```bash
BASE_SHA=$(git merge-base origin/main HEAD)  # use the branch this work forked from
HEAD_SHA=$(git rev-parse HEAD)
```

For one task inside a branch, use the commit you recorded before the task started. `HEAD~1` drops every commit except the last one.

**2. Dispatch the reviewer:**

Dispatch a general-purpose subagent (in Claude Code: `general-purpose`) with the filled template from [code-reviewer.md](code-reviewer.md). For the independent review before merge, give the same template to a client from a different provider. See [Cross-provider code review](references/cross-provider-review.md).

**Placeholders:**
- `{DESCRIPTION}` - what you built, in a few lines
- `{PLAN_OR_REQUIREMENTS}` - what it should do, or the path of the plan or spec
- `{BASE_SHA}` - starting commit
- `{HEAD_SHA}` - ending commit

**3. Pin the snapshot:**

Record the base, head, changed paths, and a diff digest. Ask the reviewer to repeat them. Discard a result that covers a different snapshot. If you change the code after review, the old result no longer covers the head.

**4. Act on feedback:**
- Fix Critical issues immediately
- Fix Important issues before proceeding
- Note Minor issues for later
- Decide each item under "Declined to judge" yourself, or ask your human partner. The reviewer found it but could not settle it.
- Push back if the reviewer is wrong, with the code or test that proves it
- After fixes, run a focused verify-fixes pass on the new snapshot with the same reviewer

Do not switch reviewers because the first one found problems or returned malformed output. Switch only when the reviewer's provider is unavailable. Stop when the reviewer finds no actionable defect in the exact head. If broad new defects keep appearing, stop patching and reconsider the design.

## Example

```
[Feature complete: verification and repair for the conversation index]

BASE_SHA=$(git merge-base origin/main HEAD)
HEAD_SHA=$(git rev-parse HEAD)

[Dispatch a reviewer from a different provider with code-reviewer.md]
  DESCRIPTION: Added verifyIndex() and repairIndex() with 4 issue types
  PLAN_OR_REQUIREMENTS: docs/superpowers/plans/2026-11-03-index-repair.md
  BASE_SHA: a7981ec
  HEAD_SHA: 3df7661

[Reviewer returns]:
  Issues:
    Important: repairIndex() deletes entries before the backup is written (repair.ts:41)
    Minor: Magic number (100) for reporting interval
  Declined to judge: the spec does not say what happens to an index in use
  Ready to merge? With fixes

[Move the backup before the delete, run the tests, ask the same reviewer to verify]
[Ask your human partner about the index in use]
```

## Red Flags

**Never:**
- Skip review because "it's simple"
- Ignore Critical issues
- Proceed with unfixed Important issues
- Argue with valid technical feedback
