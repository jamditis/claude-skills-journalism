---
name: context-engineering-fundamentals
description: Keep instructions, evidence, and task state usable in long agent sessions. Use when an agent forgets a rule, misses supplied evidence, or gets worse over time, or when planning what to load, summarize, or hand to subagents.
---

# Context engineering fundamentals

Context engineering is the practice of managing an LLM's limited attention budget. Use this skill to keep instructions, evidence, and state available during long work.

## Core concept

**Context windows are constrained by attention mechanics, not only token capacity.** A large context limit does not guarantee equal use of every item.

## The lost-in-middle effect

The "Lost in the Middle" experiments show that retrieval quality can change with information position. The result depends on the model, task, context length, and number of documents.

| Position | Common test result |
|----------|--------------------|
| Beginning | Often easier to retrieve |
| Middle | Can be harder to retrieve |
| End | Often benefits from recency |

**Implication:** Keep critical constraints easy to find and repeat them near the decision that uses them. Do not assume position alone predicts recall.

## Context degradation patterns

### 1. Lost-in-middle
Information in the middle of long context gets lower attention weight.

**Mitigation:** Structure with explicit sections. Put critical constraints at start AND end.

### 2. Context poisoning
Errors compound when incorrect information enters context (from tool outputs, summaries, or earlier mistakes).

**Mitigation:** Validate intermediate outputs. Don't blindly trust previous responses.

### 3. Context distraction
Irrelevant information forces attention allocation away from relevant content. Models can't "skip" irrelevant context.

**Mitigation:** Be selective about what goes into context. More isn't better.

### 4. Context confusion
Multiple task types or conflicting instructions create ambiguous responses.

**Mitigation:** One task per interaction when possible. Clear task boundaries.

### 5. Context clash
Contradictory information from multiple sources causes derailing conflicts.

**Mitigation:** Resolve contradictions explicitly before asking the agent to use the information.

## Measure before compressing

Do not use a fixed token threshold to decide when context is reliable. Measure retrieval and reasoning quality on your own model and task. Test representative evidence at several positions, then compare the result before and after summarization.

Compress only when the measured result or the agent's behavior shows a problem. Preserve exact constraints, decisions, source links, unresolved questions, and verification evidence.

## Mitigation strategies

### Write state to a file
Do not rely on the agent to remember a long task. Agree on a path with the user, such as a gitignored `PROGRESS.md`. Write decisions, evidence paths, and the next step there after each major step, and read it back when work resumes.

### Select carefully
Load the three files in the error trace, not all fifty in the directory. Search first, then read the matching section. Trim long command output before it enters the session.

### Compress on purpose
Say what a summary must keep. Exact constraints, numbers, file paths, and open questions are lost first.

### Isolate contexts
Give a wide search or a noisy log to a subagent that returns only its conclusion and evidence. It knows only what its prompt says, so include the goal and the constraints. Do not split work whose parts depend on each other's details.

### Start again
When the session holds several failed attempts, start a new one with a short written brief. This is often faster than correcting the old one.

## Controls in current clients

| Need | Claude Code | Codex CLI |
|---|---|---|
| See what fills the context | `/context` | `/status` |
| Summarize and continue | `/compact`, with the points to keep | `/compact` |
| Start again | `/clear` | `/new` |
| Try another path from this point | `/branch` | `/fork` |

A project instruction file is loaded again after compaction, but an instruction given only in the conversation can disappear. Put a rule that must hold for the whole project in that file.

## Signs of context degradation

| Symptom | Likely cause |
|---------|--------------|
| Ignores earlier instructions | Lost-in-middle or context too long |
| Contradicts itself | Context confusion or clash |
| Repeats information you gave | Attention not reaching that content |
| Misses obvious details | Context distraction |
| Gets progressively worse | Context poisoning from errors |

## References

- Liu et al., ["Lost in the Middle"](https://arxiv.org/abs/2307.03172) (2023): position effects in long contexts
- Hsieh et al., ["RULER"](https://arxiv.org/abs/2404.06654) (2024): a test of retrieval and reasoning over long contexts
- Anthropic, ["Effective context engineering for AI agents"](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- Claude Code, ["Explore the context window"](https://code.claude.com/docs/en/context-window)
