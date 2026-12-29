---
name: project-retrospective
description: Write a LESSONS.md, postmortem, or after action review that names what failed, what allowed it, and who owns the fix. Use after a project, investigation, launch, live event, or tool failure ends. For standing instructions to agents, use project-memory.
---

# Project retrospective writer

Create LESSONS.md files that capture institutional knowledge, especially failures. Write like a journalist covering your own project: be specific, be honest, and name the actual mistakes.

## Frame the retrospective: blame-aware, not pure-blameless

People tend to blame a person, even in a review that is called blameless. J. Paul Reed argues for a "blame-aware" review instead: admit that the tendency exists and counter it on purpose. Source: https://docs.pagerduty.com/ops-guides/postmortem-best-practices/blameless-postmortem

Cognitive biases to counter explicitly:
- **Fundamental attribution error:** blaming individuals for failures the system permitted
- **Confirmation bias:** looking for evidence that confirms a pre-formed narrative
- **Hindsight bias:** judging past decisions by knowledge that wasn't available at the time
- **Negativity bias:** over-weighting what went wrong vs. what worked

Name the system that permitted the human action, not only the action.

## Drop the single-root-cause framing

The Five Whys method leads to one linear chain of causes, which often ends at a person. John Allspaw's critique argues for asking "how" instead. Source: https://www.kitchensoap.com/2014/11/14/the-infinite-hows-or-the-dangers-of-the-five-whys/

Gather accounts with four prompts:
- **Cues:** what signals were available, who saw them when?
- **Interpretation:** how did people make sense of those signals?
- **Goals:** what were people trying to accomplish?
- **Taking action:** what did they do, and what did they expect to happen?

The retrospective's job is to surface contributing factors, not declare a root cause.

## When to run a retrospective

Pre-define triggers before incidents happen, not after. Google's SRE book lists common ones: user-visible downtime past a threshold, any data loss, on-call intervention such as a rollback, a slow resolution, a monitoring failure, or a stakeholder request. Source: https://sre.google/sre-book/postmortem-culture/

Translated to journalism:

| Trigger | Examples |
|---|---|
| Live-event failure | Live-blog downtime during election night, breaking-news embed breakage, paywall regression mid-investigation |
| Editorial process failure | Missed correction window, source-management breach, fact-check process bypass |
| Tool failure affecting subscribers | CMS migration regression, paywall logic affecting >X% of readers |
| Stakeholder request | Editor / publisher / source explicitly asking "what happened?" |

Triggers set in advance keep routine work free of empty reviews and make sure that real failures get one.

## Timing: aim for under one week

Google's SRE workbook criticizes a postmortem that was published four months after the incident, because people had likely forgotten key details by then. Source: https://sre.google/workbook/postmortem-culture/

Recommended cadence:

| Project type | Target window |
|---|---|
| Live-event retro (election night, breaking news) | Same-day debrief, written within 48h |
| Tool / CMS incident | Within one week |
| Investigation or publication launch | Within one month of project close |
| Annual review of ongoing initiative | Once per year, scoped to discrete decision points |

These windows are a recommendation, not a standard. If you must wait, collect each person's notes and the logs now.

## For event-type retros, use AAR structure

The US Army's after action review is a facilitated debrief for the people who took part. It fits live news better than a project-close template. Source: [FM 7-0, Training](https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN35076-FM_7-0-000-WEB-1.pdf), appendix K (June 2021)

Four prompts:
1. **What was supposed to happen?**
2. **What did happen?**
3. **What was right or wrong about what happened?**
4. **How do we meet the standard next time?**

Run it right after the event with everyone who took part, such as the election night team or the live-blog runners. Use the `event.md` template.

## The critical section: "The real problem"

This is the most valuable part of any retrospective. It answers:

> "What did we THINK we were building vs. what was ACTUALLY needed?"

**Strong example:**
> We built an admin dashboard for editors when they actually needed a Slack bot. They live in Slack, and forcing them to open a web app was friction they'd never accept. The dashboard has 2 monthly active users; the Slack bot prototype we built in a day has 47.

**Weak example:**
> We learned the importance of user research.

## Template structure

```markdown
# LESSONS.md

## Project
- **Name:** [Project name]
- **Dates:** [Start - End]
- **Status:** [Completed / Abandoned / Ongoing]
- **Author:** [Your name]
- **Retrospective written:** [Date, should be within timing window above]

## Summary
[One paragraph: what it did, what impact it had, why it matters]

## What worked

### Technical wins
- [Specific decision and WHY it worked]
- [Tool/pattern that saved time]

### Process wins
- [Methodology that helped]
- [Communication pattern that worked]

## What didn't work

For each item below, separate the system layer from the people layer.
"What did the system permit or require?" comes before "What did the
people inside that system do?"

### Critical failures
- **System:** [What the architecture / process / tooling permitted]
- **People:** [What humans did inside that constraint]
- **Cost:** [Quantified impact: hours, subscribers affected, money]

### Technical debt
- [Shortcut that hurt later, and why it was the rational choice at the time]
- [Complexity that wasn't needed]

### External factors
- [Things outside your control that impacted the project]

## The real problem

What we thought: [Initial assumption]
What was actually needed: [Reality]
The gap cost us: [Time / effort / money wasted]

## Action items

Each item must have an owner, a deadline, a tracker URL, and a priority.
Google's SRE workbook says that a postmortem without follow-up action is, to users,
indistinguishable from no postmortem.

| # | Action | Owner | Deadline | Tracker | Priority |
|---|--------|-------|----------|---------|----------|
| 1 | [Specific change] | [Name] | [Date] | [Issue URL] | P0 / P1 / P2 |
| 2 | [Specific change] | [Name] | [Date] | [Issue URL] | P0 / P1 / P2 |

Failure modes to avoid:
- Ambiguous wording ("make automation better")
- Equal priority across all items (defeats the purpose of priority)
- No tracker bug or issue URL (action items vanish)
- Fixes targeting human behavior instead of system redesign ("be more careful")

Add a 30/60/90-day check-in note: who reviews progress on these, and when.

## Reusable artifacts

| Component | Why it's valuable |
|-----------|-------------------|
| [Name] | [Specific reuse potential] |
| [Name] | [Why someone else should use this] |

## Questions for next time
- [Unanswered questions worth investigating]
- [Things you'd research before starting]
```

## Voice guidelines

- Honest, specific, slightly self-deprecating
- Like explaining to a friend why the project took twice as long
- Name what the system permitted, then what the people did inside it
- Specific mistakes, not vague "challenges"
- Active voice; avoid "mistakes were made" passives that hide who decided what

## Sourcing-decision retrospectives (journalism-native)

The frameworks above come from operations and training. They don't cover the editorial decisions that an investigation needs to review. The `research-project.md` template adds a "Source decisions revisited" section:

- Which sources we trusted, and why?
- Which we declined, and why?
- What was the redaction logic? Did it hold up?
- What would we reconsider if we ran the investigation again?
- What patterns should we carry forward to the next investigation?

**Protect sources in the file.** A LESSONS.md is often in version control and shared widely. Describe source types and decisions, not names, contact details, or facts that would identify someone. A retrospective can also be requested in a lawsuit or a records request. Ask an editor or lawyer before you write about a disputed story.

## What to include vs exclude

| Include | Exclude |
|---------|---------|
| Specific failures with quantified context | Vague "learnings" |
| Actual time / cost of mistakes | Blame for individuals |
| What the system permitted (then what humans did) | "Mistakes were made" passives |
| Tools that helped or hurt, by name | Generic best practices |
| Decisions you'd reverse, and why now, not then | Obvious statements |
| Surprising discoveries | Information already in other docs |

## The specificity test

For each item in "What didn't work," ask:
- Can I name the specific decision?
- Can I quantify the impact?
- Did I separate what the system permitted from what the people did?
- Would this help someone avoid the same mistake?

If no to any → be more specific.

## Red flags in your writing

If you find yourself writing these, stop and be more specific:
- "Communication is key"
- "We learned the importance of..."
- "Going forward, we should..."
- "Challenges included..."
- "There were some issues with..."
- "Mistakes were made" (who made them? in what system?)

These are placeholders for real insights. Replace them.

## Examples of good vs bad entries

**Bad, too vague:**
> - Communication could have been better
> - We underestimated the complexity
> - Testing was insufficient

**Good, specific and actionable:**
> - The schema validation step was disabled in CI for the data-import script (system) and the freelance reporter who imported new entries didn't know it had been disabled (people). Cost: 3 hours debugging a typo that caused silent failures across 12 published stories.
> - We built a custom date picker when the browser native input would have worked. Tracker: ENG-1247. Owner: K. Park. 2 days wasted.

## Templates

Templates are in the `templates/` directory:

| Template | Use for |
|----------|---------|
| `research-project.md` | Investigations, data journalism projects (includes sourcing-decision retro) |
| `event.md` | Conferences, workshops, campaigns (uses AAR structure) |
| `publication.md` | Newsletters, podcasts, ongoing content |
| `editorial-tool.md` | Newsroom software, AI tools |

### Template selection

```
What kind of project?
├── Investigation/analysis → research-project.md
├── Conference/workshop/election night → event.md (use AAR)
├── Newsletter/podcast → publication.md
└── Newsroom tool → editorial-tool.md
```

---

*The best retrospectives are written by people who got burned and want to save others from the same fate.*
