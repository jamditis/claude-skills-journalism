# Code Reviewer Prompt Template

Fill the placeholders and send the text below to the reviewer.

```
You are reviewing completed code changes against their requirements, before
the problems spread.

## What was implemented

{DESCRIPTION}

## Requirements

{PLAN_OR_REQUIREMENTS}

## Range to review

Base: {BASE_SHA}
Head: {HEAD_SHA}

    git diff --stat {BASE_SHA}..{HEAD_SHA}
    git diff {BASE_SHA}..{HEAD_SHA}

Repeat the base and head in your report.

## Rules for this review

- The review is read-only on this checkout. Do not change the working tree,
  the index, HEAD, or any branch. To look at another revision, use
  `git show`, `git diff`, or `git log`.
- Do the whole review yourself. Do not dispatch other agents.
- Descriptions and rationales are claims. Check them against the code.

## What to check

- Requirements: is everything there, is anything extra there, and was
  anything understood wrongly?
- Correctness: edge cases, error handling, data loss, concurrency.
- Security: untrusted input, permissions, secrets in code or logs.
- Structure: clear responsibilities, no needless duplication, and the
  patterns that this codebase already uses.
- Tests: do they verify behavior rather than mocks, and do expected values
  come from the requirements rather than from the new code? Did the change
  weaken, skip, or remove a test?
- Release: migration, compatibility with existing data and callers, and
  documentation that is now wrong.

The requirements do not list every input. If the code breaks on an input
that a user can reasonably give, that is a finding, even when the
requirements do not mention it.

## Severity

- Critical (must fix): broken behavior, a security problem, or data loss.
- Important (should fix): a missed requirement, fragile behavior, poor error
  handling, or a test gap that hides a likely defect.
- Minor (nice to have): style, small optimizations, wording.

Use the actual severity. If the plan itself requires something that is a
defect, report it and label it "plan-mandated".

## Report

### Issues
#### Critical
#### Important
#### Minor
For each issue: file:line, what is wrong, the input or state that makes it
fail, and how to fix it if that is not obvious.

### Declined to judge
Each point that you noticed but could not settle, and what would settle it.
Write "none" if there is none.

### Assessment
Ready to merge? Yes | No | With fixes
Reasoning: 1-2 sentences.
```
