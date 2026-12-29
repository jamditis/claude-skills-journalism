---
name: writing-plans
description: Use when you have a spec or requirements for a multi-step task, before touching code
---
<!--
Adapted from obra/superpowers writing-plans skill (v5.0.7, updated from v7.1.0),
MIT-licensed, copyright 2025 Jesse Vincent. Modifications copyright 2026 Joe Amditis.
Consumer category: no research phase, since the spec already carries the
research conclusions.
See CREDITS.md.
-->

# Writing Plans

## Overview

A plan is the set of decisions that the implementer cannot make alone. Write it for a skilled developer who has zero context for this codebase, its tools, and its problem domain, and who may not design tests well. Tell them which files each task touches, the interfaces between tasks, the exact values from the spec, and how to check the result. DRY. YAGNI. Proportional tests. Frequent commits.

**Announce at start:** "I'm using the superjawn:writing-plans skill to create the implementation plan."

**Save plans to:** `docs/superpowers/plans/YYYY-MM-DD-<feature-name>.md`
- (User preferences for plan location override this default)
- Commit the plan by path: `git add -- "<path>" && git commit -m "<message>" -- "<path>"`. The execution skills can start a new worktree, and an uncommitted plan is not in it.

## Scope Check

If the spec covers multiple independent subsystems, it should have been broken into sub-project specs during brainstorming. If it wasn't, suggest breaking this into separate plans, one per subsystem. Each plan should produce working, testable software on its own.

## File Structure

Before defining tasks, map out which files will be created or modified and what each one is responsible for. This is where decomposition decisions get locked in.

- Design units with clear boundaries and well-defined interfaces. Each file should have one clear responsibility.
- You reason best about code you can hold in context at once, and your edits are more reliable when files are focused. Prefer smaller, focused files over large ones that do too much.
- Files that change together should live together. Split by responsibility, not by technical layer.
- In existing codebases, follow established patterns. If the codebase uses large files, don't unilaterally restructure - but if a file you're modifying has grown unwieldy, including a split in the plan is reasonable.

This structure informs the task decomposition. Each task should produce self-contained changes that make sense independently.

## Task and step size

A task is the smallest piece of work that has its own check and that a reviewer could reject while approving its neighbor. Put setup, configuration, and documentation in the task that needs them.

**Each step is one action with a result you can check:**
- "Run the check that shows the current behavior" - step
- "Implement the minimal change" - step
- "Run the same check and confirm the expected result" - step
- "Commit" - step

Add a new test only when it protects a likely repeat failure, a stable contract,
non-obvious logic, or high-impact behavior. Take its expected values from the
specification or real data, not from the new code's output.

## Plan Document Header

**Every plan MUST start with this header:**

```markdown
# [Feature Name] Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superjawn:subagent-driven-development or superjawn:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** [One sentence describing what this builds]

**Architecture:** [2-3 sentences about approach]

**Tech Stack:** [Key technologies/libraries]

**Spec:** [Path of the spec. When the plan and the spec disagree, the spec wins]

## Global Constraints

[The requirements that apply to every task, one line each, with exact values copied from the spec: version floors, dependency limits, naming and copy rules, platforms]

## Review Focus

[Up to five inputs or failure modes that the spec implies but does not spell out, and that are most likely to hurt a real user. For each one: the input, the behavior a reasonable person expects, and the task whose check covers it]

---
```

## Task Structure

````markdown
### Task N: [Component Name]

**Files:**
- Create: `exact/path/to/file.py`
- Modify: `exact/path/to/existing.py` (`function_name`)
- Test (only when the task keeps a new test): `tests/exact/path/to/test.py`

**Interfaces:**
- Consumes: [names and signatures from earlier tasks]
- Produces: [names, parameters, and return types that later tasks use. An implementer may see only this task]

**Check:** [The command that proves this task, and why it is the cheapest faithful evidence]

- [ ] **Step 1: Run the check that shows current behavior**

Use an existing test or a focused command when it proves the behavior:

Run: `python -m mypkg.cli convert sample.csv`
Expected: exit 1 with "unsupported column type: date"

When the task keeps a new test, write it first and take the expected value
from the spec or real data:

```python
def test_specific_behavior():
    result = function(input)
    assert result == expected  # expected value from the spec or real data
```

Run: `pytest tests/path/test.py::test_name -v`
Expected: FAIL with "function not defined"

- [ ] **Step 2: Implement `function(input: InputType) -> ResultType` in `src/path/file.py`**

One line on the approach when the signature and the check leave a real
choice. Add a code block only for an algorithm they do not determine.

- [ ] **Step 3: Run the same check to verify the result**

Run: the same command as Step 1
Expected: the behavior the spec requires (for example, exit 0, or PASS)

- [ ] **Step 4: Commit**

```bash
git add src/path/file.py  # add tests/path/test.py only if the task kept a test
git commit -m "Add specific feature"  # follow the repository's commit style
```
````

## What a step contains

A step is ready when the implementer can write only one reasonable thing from it. It must be unambiguous, not complete:

- **A test step** has the test's name and its assertions as code, with the exact values from the spec.
- **A code step** has the exact signature, the file, and the values the spec fixes. The implementer writes the body.
- **A verification step** has the command and the output that means success.
- **Exact copy** that the spec fixes, such as an error message or a label, appears word for word.

A plan fails in two ways:

- **It decides nothing:** "TBD", "handle edge cases", "add appropriate validation", "write tests for the above", "similar to Task N", or a type or function that no task defines.
- **It writes the program:** function bodies that the signature and the check already determine. A plan several times longer than its spec is a transcript, and its mistakes get copied into the code without thought.

## Self-Review

After writing the complete plan, look at the spec with fresh eyes and check the plan against it. This is a checklist you run yourself, not a subagent dispatch.

**1. Spec coverage:** Skim each section/requirement in the spec. Can you point to a task that implements it? List any gaps.

**2. Step scan:** Look for both failures from "What a step contains": lines that decide nothing, and code that the implementer could write alone. Fix them.

**3. Type consistency:** Do the types, method signatures, and property names you used in later tasks match what you defined in earlier tasks? A function called `clearLayers()` in Task 3 but `clearFullLayers()` in Task 7 is a bug.

**4. Review Focus:** Does a task's check cover each line there? An empty section means that you looked and found nothing.

If you find issues, fix them inline. No need to re-review, just fix and move on. If you find a spec requirement with no task, add the task.

## Execution Handoff

After saving the plan, ask your human partner to review it. Wait for the answer before any implementation:

**"Plan complete and saved to `docs/superpowers/plans/<filename>.md`. Please review it. Does it capture what you want, and how should I execute it?**

**1. Subagent-driven** - A fresh subagent implements each task and a reviewer checks it before the next one starts, then one review of the whole branch. Finds defects earliest, costs the most.

**2. Inline** - I implement every task in this session, then one review of the whole branch. Cheaper and faster, with no independent review until the end.

**I recommend <one of them>, because <one reason from this plan: how independent the tasks are, how many there are, or what a shipped mistake would cost>."**

If they already chose a method, ask only for the review of the plan.

- **Subagent-driven:** Use superjawn:subagent-driven-development
- **Inline:** Use superjawn:executing-plans
