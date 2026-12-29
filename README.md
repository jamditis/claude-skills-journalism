# Journalism agent skills

[Project: Journalism skills maintenance](https://github.com/users/jamditis/projects/6)

A collection of Agent Skills for journalists, researchers, academics, media professionals, and communications practitioners. The same repository serves Claude Code and Codex while keeping Claude-only commands, agents, and hooks clearly labeled.

**Docs site:** [skills.amditis.tech](https://skills.amditis.tech), interactive skill browser, setup guides, and full documentation.

## Guides

Setup and workflow guides, separate from the skills themselves:

| Guide | Description |
|-------|-------------|
| [The Codex review setup I run](https://codex.amditis.tech/) | Code-review setup, everyday workflow, and model-routing notes |
| [Autonomous and hands-on dev work](https://skills.amditis.tech/autonomy/) | A first-person account of running dev work with Claude in two modes, autonomous sessions that pull tasks off GitHub issues, and hands-on multi-agent reviews at the keyboard, held to one quality bar, with copy-able prompts to adapt the approach to your own agent |
| [Multi-agent workflows](https://skills.amditis.tech/workflows/) | Plain-language guide to running many AI agents on one job, fan-out, pipeline, and adversarial-verify patterns, with real examples from ICIJ, The Markup, Full Fact, and Elicit, plus honest cautions |
| [Dot skills](https://skills.amditis.tech/dot-skills/) | An unofficial workshop for ChatGPT dots, OpenAI's always-on agents: Markdown playbooks for status cards, incident updates, visual audits, and source evidence, a small progress-tracker lab, and honest field notes. There is no dot marketplace yet, so these are shared here |
| [A month with two ChatGPT dots](https://skills.amditis.tech/dot-skills/field-report/) | A first-person field report on running two dots in newsroom Slack workspaces: repeated approvals, daily computer crashes, a message sent from the wrong account, the Blender work that surprised me, and the skills that kept them usable |
| [Persistent sessions](https://skills.amditis.tech/persistent-sessions/) | Keep Claude Code or Codex sessions alive through disconnects using tmux, setup, key bindings, activity notifications, and scheduler coexistence |

## What are agent skills?

Skills are modular instruction sets that an AI coding agent loads when relevant to a task. Each skill contains domain knowledge, workflows, templates, and supporting files. Shared skills in this repository follow the [Agent Skills specification](https://agentskills.io/specification); Claude and Codex provide their own installation and runtime layers around that shared content.

## Repository control plane

[`skills-catalog.yaml`](./skills-catalog.yaml) lists every package and stable
skill. It records each skill's package, path, lifecycle, and invocation mode.
The defaults preserve the existing model-selected invocation behavior.

Each stable skill includes `agents/openai.yaml` for Codex display metadata.
These files do not change invocation policy. Run `npm run validate:catalog` to
check catalog coverage, package mappings, skill names, and metadata files.

See [INFLUENCES.md](./INFLUENCES.md) and
[THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md) for design credit and
license notices.

## Installation

Choose the section for your client. During the Codex pilot, use only one Codex installation path for a given skill or package.

### Claude Code

**Prerequisite:** You need [Claude Code](https://code.claude.com/docs/en/overview) installed. Run `claude --version` in your terminal to check.

#### Plugins (recommended)

Plugins bundle skills and, where provided, commands, agents, or hooks. The table below lists each package’s commands. Run these two commands inside a Claude Code session:

```
/plugin marketplace add jamditis/claude-skills-journalism
/plugin install pdf-playground@claude-skills-journalism
```

Then run `/reload-plugins`, or restart Claude Code. See the [PDF Playground README](./pdf-playground/) for detailed setup instructions and troubleshooting.

**Available plugins:**

| Plugin | Description | Commands | Updated |
|--------|-------------|----------|--------|
| [autocontext](./autocontext/) | Cross-session knowledge persistence with skill evolution. Lessons accumulate per-skill, and `/autocontext:evolve` folds them back into skill files. Off until you run `/autocontext:init` in a project | `/autocontext:setup`, `/autocontext:init`, `/autocontext:review`, `/autocontext:status`, `/autocontext:evolve` | Dec 29, 2026 |
| [dev-toolkit](./dev-toolkit/) | Fifteen development-focused skills for journalists, researchers, and small newsroom dev teams: accessibility, context management, minimal-code implementation, UI completeness, directed multi-agent execution, Electron, mobile debugging, Python pipelines, ethical scraping, no-build frontends, web UI craft, TV device cleanup, and project instruction maintenance | `/dev-toolkit:director`; other skills model-selected | Dec 29, 2026 |
| [journalism-core](./journalism-core/) | Sixteen core journalism skills, including AP-style writing, AI-slop detoxing, source verification (deepfakes/C2PA), FOIA + NJ OPRA requests, Brazilian LAI requests, fact-checking, interview prep, transcription + meeting actions, story pitches, editorial workflow, crisis communications, newsletter publishing with current Gmail / Yahoo / Outlook bulk-sender requirements, and embedded photo metadata for wire distribution | n/a, skills only | Dec 29, 2026 |
| [newsroom-agent-ops](./newsroom-agent-ops/) | Ten skills for safe recurring newsroom work: unattended runs, briefings, intake, delivery, coordination, fleet coordination, reconciliation, chat triage, deadline tracking, and issue progression | n/a, skills only | Dec 29, 2026 |
| [okf-wiki](./okf-wiki/) | Scaffold an Open Knowledge Format (OKF) knowledge base: one-concept-per-file markdown with YAML frontmatter, directory navigation, and a validator. Generates a starter wiki that passes its own conformance and secret-leak checks, ships session-start hooks that orient Claude on the knowledge base before it works, and includes an optional GitHub-wiki bootstrap. For newsroom institutional memory, research atlases, decision logs, and infrastructure maps | n/a, skill only | Dec 29, 2026 |
| [pdf-design](./pdf-design/) | PDF report and proposal design system with brand variables, budget tables, and reusable content blocks (stats strips, three-column, four-tile pillars, partner grids) | n/a, skill-only | Dec 29, 2026 |
| [pdf-playground](./pdf-playground/) | Create branded proposals, reports, one-pagers, newsletters, slides, and event materials with an interactive control panel for live design editing (colors, fonts, spacing, sections) and a guided wizard for proposals | `/pdf-playground:proposal`, `/pdf-playground:report`, `/pdf-playground:onepager`, `/pdf-playground:newsletter`, `/pdf-playground:slides`, `/pdf-playground:event`, `/pdf-playground:preview` | Dec 29, 2026 |
| [project-templates-toolkit](./project-templates-toolkit/) | Four skills for setting up, tracking, and closing out journalism projects: a project instruction writer (institutional knowledge), a LESSONS.md retrospective writer (failures and decisions), a template-selector decision tree across 6 project types, and an evidence-based weighted progress tracker | n/a, skills only | Dec 29, 2026 |
| [research-toolkit](./research-toolkit/) | Six skills for research, source preservation, and academic workflows: academic writing, legal access to paywalled material through Unpaywall and library databases, web archiving (Wayback Machine, Perma.cc, ArchiveBox), web page change monitoring, AI-enriched digital archive construction, and a curated free-API catalog with sunset currency notes (IEX Cloud, CrowdTangle, ProPublica Congress, X, Reddit) | n/a, skills only | Dec 29, 2026 |
| [security-toolkit](./security-toolkit/) | Five defensive security skills covering OWASP Top 10 fundamentals, supply-chain hardening, and secret scanning: pre-deployment audit checklists (auth, input validation, secrets management), secure authentication patterns (password hashing, session management, JWT, OAuth, passkeys), API hardening (rate limiting, CORS, request throttling, defense-in-depth for Express, FastAPI, and serverless), and npm, pnpm and bun supply-chain hardening with install-time cooldown plus a sandboxed pre-install scan for the bypass case (defends against Mini Shai-Hulud-class worms) | `/security-toolkit:hotpatch` | Dec 29, 2026 |
| [superjawn](./superjawn/) | Research-augmented fork of obra/superpowers. Default-on research phase fires before brainstorming, systematic-debugging, and writing-skills. Includes 13 skills with no soft dependencies on the upstream `superpowers` plugin | invoked indirectly via skills (e.g. `superjawn:brainstorming`, `superjawn:systematic-debugging`, `superjawn:writing-plans`) | Dec 29, 2026 |
| [video-toolkit](./video-toolkit/) | Five video skills. Four compose into a social-video accountability pipeline: downloading public video from Twitter/X, TikTok, YouTube, Instagram, and Facebook; transcribing it with a provenance sidecar and a CPU path any evaluator can re-run; extracting and vision-analyzing frames; and aggregating the result into an interactive dashboard. The fifth records and edits screen-recorded software tutorials | n/a, skills only | Dec 29, 2026 |
| [web-design-picker](./web-design-picker/) | Build two to five distinct website directions, a switchable client review site, downloadable design assets, preview images, static QA reports, and separate Cloudflare Drop and design-handoff packages | n/a, skill only | Dec 29, 2026 |
| [visual-explainer](./visual-explainer/) | HTML diagrams, data tables, architecture views, slide decks, and KPI dashboards adapted from nicobailon/visual-explainer with journalism, newsroom, and academic design sensibilities | `/visual-explainer:project-recap` | Dec 29, 2026 |

#### Skills (manual installation)

Most skills live inside a plugin's `skills/` directory. The `okf-wiki/SKILL.md`, `pdf-design/SKILL.md`, `visual-explainer/SKILL.md`, and `web-design-picker/SKILL.md` root-skill packages keep the skill at the package root. To install one skill without taking a whole plugin, clone the repo and copy or symlink the directory that directly contains its `SKILL.md`. Claude Code discovers skills at `~/.claude/skills/<skill-name>/SKILL.md`, one level deep:

```
git clone https://github.com/jamditis/claude-skills-journalism.git ~/projects/claude-skills-journalism
cd ~/projects/claude-skills-journalism
mkdir -p ~/.claude/skills

# Pull a single skill out of a plugin's skills/ directory:
cp -r journalism-core/skills/source-verification ~/.claude/skills/
cp -r research-toolkit/skills/free-apis-catalog ~/.claude/skills/
cp -r research-toolkit/skills/web-archiving ~/.claude/skills/
cp -r dev-toolkit/skills/web-scraping ~/.claude/skills/
cp -r dev-toolkit/skills/director ~/.claude/skills/
cp -r newsroom-agent-ops/skills/unattended-agent-runs ~/.claude/skills/
cp -r security-toolkit/skills/secure-auth ~/.claude/skills/
cp -r project-templates-toolkit/skills/project-memory ~/.claude/skills/

# A root-skill package is already the directory to copy:
cp -r okf-wiki ~/.claude/skills/
cp -r web-design-picker ~/.claude/skills/

# Or symlink so git pull updates them in place (ln -sfn replaces an existing link):
ln -sfn "$PWD/research-toolkit/skills/free-apis-catalog" ~/.claude/skills/free-apis-catalog
ln -sfn "$PWD/dev-toolkit/skills/director" ~/.claude/skills/director
ln -sfn "$PWD/web-design-picker" ~/.claude/skills/web-design-picker
ln -sfn "$PWD/visual-explainer" ~/.claude/skills/visual-explainer
```

The standalone copy or link invokes the skill as `/director`. The installed
plugin invokes it as `/dev-toolkit:director` because Claude Code namespaces
plugin skills.

Do not clone the repo directly into `~/.claude/skills/journalism-skills/`, that nests each `SKILL.md` too deep and Claude Code won't find them.

### Codex

**Prerequisite:** Install [Codex CLI](https://developers.openai.com/codex/cli). Run `codex --version` in your terminal to check. The legacy-compatible package route below is verified with Codex CLI 0.147.0.

Codex can install `journalism-core` through this repository's Claude marketplace metadata:

```bash
codex plugin marketplace add jamditis/claude-skills-journalism
codex plugin add journalism-core@claude-skills-journalism
```

This legacy-compatible package route exposes the 16 nested `journalism-core` skills. It does not convert Claude commands, agents, hooks, or root-level skills into Codex components. This repository ships Codex UI metadata but no native Codex plugin manifests.

You can instead install standards-based skills with the `skills` CLI. This user-level command makes the 16 core skills available across your Codex projects:

```bash
npx skills@latest add https://github.com/jamditis/claude-skills-journalism/tree/master/journalism-core \
  --skill '*' --agent codex --copy -g -y
```

That command installs `journalism-core` in Codex's documented user skill directory, `~/.agents/skills`. The clean-install canary checks that exact global destination. Remove `-g` to install into the current project's `.agents/skills` directory and record the source and content hashes in that project's `skills-lock.json`. To install one skill instead:

```bash
npx skills@latest add jamditis/claude-skills-journalism \
  --skill fact-check-workflow --agent codex --copy -g -y
```

Use this command to install [goal-progress-bar](https://skills.amditis.tech/goal-progress-bar/). Its renderer requires Python 3.

```text
npx skills@latest add jamditis/claude-skills-journalism --skill goal-progress-bar --agent codex --copy -g -y
```

Start Codex in the folder that holds your tracker and ask it to use `$goal-progress-bar`. Codex CLI 0.174.0 on Linux discovered the standalone skill and ran its bundled renderer in both plain and chat modes. See the [Codex skill discovery guide](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills).

Codex desktop can [import skills from another agent](https://learn.chatgpt.com/docs/import.md). Import leaves the source installation in place. Until duplicate-identity and uninstall behavior has been tested for this repository, do not import a skill and also install the same skill through `npx skills` or the package route.

Codex's bundled skill installer writes to a different Codex-specific directory and is not a tested installation path for this repository. Codex does not deduplicate same-name skills across install roots, so don't combine it with the `.agents/skills` route above.

Use only one Codex installation path for the same skill identity.

See the checked-in [Codex compatibility matrix](./plans/codex-compatibility-matrix.md) for tested versions, package boundaries, and pending runtime gates. A valid install is not a package-wide runtime support claim. The historical pilots remain tied to their recorded snapshots.

### Claude.ai

Skills can be added via the Claude.ai interface under Settings > Skills.

## Skills overview

The `Updated` column in every table below is the date that skill or plugin last
changed, taken from git history rather than typed by hand. Use it to judge
whether your installed copy has drifted: a skill that cites statutes, platform
APIs, or vendor behavior is worth re-checking against its sources once it is
several months old. The same dates appear as tape on each card at
[skills.amditis.tech](https://skills.amditis.tech/), where the tape yellows with
age.

### Core journalism skills (in `journalism-core` plugin)

These sixteen skills ship together as the [journalism-core](./journalism-core/) plugin. Install via `/plugin install journalism-core@claude-skills-journalism` to get all of them at once.

| Skill | Description | Updated |
|-------|-------------|--------|
| [ai-writing-detox](./journalism-core/skills/ai-writing-detox/) | Eliminate AI-generated patterns that erode reader trust. Banned words, phrases, and structures with alternatives | Dec 29, 2026 |
| [brazil-records-requests](./journalism-core/skills/brazil-records-requests/) | Public records requests under Brazil's Access to Information Law (Lei 12.527/2011), portal selection across federal, state, municipal, judicial and legislative bodies; deadlines; the four-level appeal chain (first instance, agency head, CGU, CMRI); templates in Portuguese with English glosses | Dec 29, 2026 |
| [crisis-communications](./journalism-core/skills/crisis-communications/) | Breaking news protocol, rapid verification, crisis response, misinformation countering | Dec 29, 2026 |
| [data-journalism](./journalism-core/skills/data-journalism/) | Dataset analysis, chart and map creation, statistical reasoning, data-driven story structure | Dec 29, 2026 |
| [editorial-workflow](./journalism-core/skills/editorial-workflow/) | Story assignment tracking, deadline management, editorial calendars, handoff protocols | Dec 29, 2026 |
| [fact-check-workflow](./journalism-core/skills/fact-check-workflow/) | Claim extraction, evidence gathering, rating scales, correction protocols | Dec 29, 2026 |
| [foia-requests](./journalism-core/skills/foia-requests/) | Public records request drafting (federal FOIA + NJ OPRA), tracking, appeals, current statutory citations | Dec 29, 2026 |
| [interview-prep](./journalism-core/skills/interview-prep/) | Pre-interview research, question frameworks, recording consent, attribution guidelines | Dec 29, 2026 |
| [interview-transcription](./journalism-core/skills/interview-transcription/) | Recording setup, local WhisperX transcription with speaker labels, tool choice for sensitive audio, and quote checks | Dec 29, 2026 |
| [meeting-transcript-actions](./journalism-core/skills/meeting-transcript-actions/) | Turn verified meeting transcripts into attributed notes, owned actions, decisions, and unresolved questions | Oct 23, 2026 |
| [newsletter-publishing](./journalism-core/skills/newsletter-publishing/) | Email newsletter creation, subscriber management, deliverability, 2024–2026 Gmail / Yahoo / Outlook bulk-sender compliance | Dec 29, 2026 |
| [newsroom-style](./journalism-core/skills/newsroom-style/) | AP Style enforcement, attribution rules, headline formatting, number conventions | Dec 29, 2026 |
| [photo-metadata](./journalism-core/skills/photo-metadata/) | Embed caption, byline, credit, alt text, keywords, copyright / Creative Commons license, AI-source labeling (IPTC Digital Source Type), and Google-Images licensing into a photo's IPTC/EXIF/XMP metadata; strip GPS for source protection; read C2PA Content Credentials; batch-tag a folder for a news wire | Dec 29, 2026 |
| [social-media-intelligence](./journalism-core/skills/social-media-intelligence/) | Narrative tracking, coordinated-campaign analysis, account authenticity checks, OSINT for digital investigations | Dec 29, 2026 |
| [source-verification](./journalism-core/skills/source-verification/) | SIFT method, image and video verification, deepfake detection (2026), C2PA Content Credentials, verification trails | Dec 29, 2026 |
| [story-pitch](./journalism-core/skills/story-pitch/) | Pitch templates for daily news, features, investigations, op-eds, and freelance queries | Dec 29, 2026 |

### Newsroom agent operations skills

These ten skills ship together as the [newsroom-agent-ops](./newsroom-agent-ops/) plugin.

| Skill | Description | Updated |
|-------|-------------|---------|
| [unattended-agent-runs](./newsroom-agent-ops/skills/unattended-agent-runs/) | Run recurring work with leases, checkpoints, recovery, delivery checks, and resource limits | Dec 29, 2026 |
| [scheduled-briefing](./newsroom-agent-ops/skills/scheduled-briefing/) | Build concise, source-backed, phone-readable newsroom briefings | Oct 23, 2026 |
| [deadline-and-reply-tracking](./newsroom-agent-ops/skills/deadline-and-reply-tracking/) | Track due dates, acknowledgments, replies, waiting states, and next-owner actions | Oct 23, 2026 |
| [email-request-intake](./newsroom-agent-ops/skills/email-request-intake/) | Process allowlisted email requests while treating messages and attachments as untrusted data | Oct 23, 2026 |
| [document-delivery](./newsroom-agent-ops/skills/document-delivery/) | Inspect, share, send, and verify editable documents and PDFs | Oct 23, 2026 |
| [chat-mention-triage](./newsroom-agent-ops/skills/chat-mention-triage/) | Classify team-chat mentions without duplicating the designated live responder | Oct 23, 2026 |
| [record-reconciliation](./newsroom-agent-ops/skills/record-reconciliation/) | Reconcile task, contact, and interaction records with privacy controls and readback | Oct 23, 2026 |
| [multi-agent-coordinator](./newsroom-agent-ops/skills/multi-agent-coordinator/) | Coordinate workers with durable prompts, event-driven watches, review gates, and cleanup | Dec 29, 2026 |
| [agent-fleet-coordinator](./newsroom-agent-ops/skills/agent-fleet-coordinator/) | Run one coordinator over many agent workers with outside finish lines, cross-model review, and failure classes | Dec 29, 2026 |
| [issue-pool-progression](./newsroom-agent-ops/skills/issue-pool-progression/) | Advance claimed issues through review, release, deployment, and live verification | Oct 23, 2026 |

### Research and academic skills (in `research-toolkit` plugin)

These six skills ship together as the [research-toolkit](./research-toolkit/) plugin. Install via `/plugin install research-toolkit@claude-skills-journalism` to get all of them at once.

| Skill | Description | Updated |
|-------|-------------|--------|
| [academic-writing](./research-toolkit/skills/academic-writing/) | Research design, literature reviews, IMRaD structure, peer review responses, grant proposals | Dec 29, 2026 |
| [content-access](./research-toolkit/skills/content-access/) | Unpaywall, OpenAlex, CORE, Semantic Scholar APIs, library databases, ethical access patterns | Dec 29, 2026 |
| [digital-archive](./research-toolkit/skills/digital-archive/) | Building archives with AI enrichment, entity extraction, knowledge graphs | Dec 29, 2026 |
| [free-apis-catalog](./research-toolkit/skills/free-apis-catalog/) | Curated free-API catalog organized by journalism use-case, with currency notes for major API sunsets (IEX Cloud, CrowdTangle, ProPublica Congress, X, Reddit) and an evaluation rubric | Dec 29, 2026 |
| [page-monitoring](./research-toolkit/skills/page-monitoring/) | Change detection, RSS generation, webhook alerts, automatic archiving on changes | Dec 29, 2026 |
| [web-archiving](./research-toolkit/skills/web-archiving/) | Wayback Machine, Perma.cc, ArchiveBox, legal evidence preservation, multi-archive redundancy | Dec 29, 2026 |

### Design and production

| Skill | Description | Updated |
|-------|-------------|--------|
| [pdf-design](./pdf-design/) | Professional PDF reports and proposals with brand system, budget tables, and multi-page layouts. For the full interactive experience, use [pdf-playground](./pdf-playground/) instead | Dec 29, 2026 |
| [web-design-picker](./web-design-picker/) | Produce distinct responsive website directions, a client review picker, downloadable design assets, preview images, static QA reports, and deployment and handoff packages | Dec 29, 2026 |
| [visual-explainer](./visual-explainer/) | Turn complex data into styled HTML pages, architecture diagrams, data tables, flowcharts, timelines, source maps, and dashboards with dark/light theme support. Now registered as a plugin (`/plugin install visual-explainer@claude-skills-journalism`) | Dec 29, 2026 |

### PDF Playground skill

This skill ships inside the [pdf-playground](./pdf-playground/) plugin.

| Skill | Description | Updated |
|-------|-------------|--------|
| [document-design](./pdf-playground/skills/document-design/) | Create print-ready HTML proposals, reports, one-pagers, newsletters, slides, flyers, and other PDF-ready documents with reusable brand and layout patterns | Dec 29, 2026 |

### Superjawn skills

These thirteen skills ship inside the [superjawn](./superjawn/) plugin.

| Skill | Description | Updated |
|-------|-------------|--------|
| [brainstorming](./superjawn/skills/brainstorming/) | Explore intent, requirements, design, and relevant research before creative implementation work | Dec 29, 2026 |
| [dispatching-parallel-agents](./superjawn/skills/dispatching-parallel-agents/) | Divide independent tasks among parallel agents without shared-state conflicts | Dec 29, 2026 |
| [executing-plans](./superjawn/skills/executing-plans/) | Execute a written implementation plan with freshness and review checkpoints | Dec 29, 2026 |
| [finishing-a-development-branch](./superjawn/skills/finishing-a-development-branch/) | Verify completed work and choose a safe integration, pull request, or cleanup path | Dec 29, 2026 |
| [receiving-code-review](./superjawn/skills/receiving-code-review/) | Evaluate review feedback against the code before implementing it | Dec 29, 2026 |
| [requesting-code-review](./superjawn/skills/requesting-code-review/) | Request focused review before integration or after a major implementation | Dec 29, 2026 |
| [subagent-driven-development](./superjawn/skills/subagent-driven-development/) | Execute independent plan tasks with agents in the current session | Dec 29, 2026 |
| [systematic-debugging](./superjawn/skills/systematic-debugging/) | Investigate root cause and relevant evidence before proposing a bug fix | Dec 29, 2026 |
| [using-git-worktrees](./superjawn/skills/using-git-worktrees/) | Create isolated worktrees with safe directory selection and verification | Dec 29, 2026 |
| [using-superjawn](./superjawn/skills/using-superjawn/) | Discover and invoke the right Superjawn skill for the current task | Dec 29, 2026 |
| [verification-before-completion](./superjawn/skills/verification-before-completion/) | Run and inspect verification evidence before claiming work is complete | Dec 29, 2026 |
| [writing-plans](./superjawn/skills/writing-plans/) | Turn a specification or requirements into a checked implementation plan | Dec 29, 2026 |
| [writing-skills](./superjawn/skills/writing-skills/) | Research, create, edit, and verify reusable skills | Dec 29, 2026 |

### Project documentation skills (in `project-templates-toolkit` plugin)

These four skills ship together as the [project-templates-toolkit](./project-templates-toolkit/) plugin. Install via `/plugin install project-templates-toolkit@claude-skills-journalism` to get all of them at once.

| Skill | Description | Updated |
|-------|-------------|--------|
| [goal-progress-bar](./project-templates-toolkit/skills/goal-progress-bar/) | Render weighted progress with current evidence, scope changes, blocked-state checks, and protection against false 100% | Dec 29, 2026 |
| [project-memory](./project-templates-toolkit/skills/project-memory/) | Generate project instruction files that capture project-specific knowledge. Includes templates for editorial tools, events, publications, research, pipelines, and archives | Dec 29, 2026 |
| [project-retrospective](./project-templates-toolkit/skills/project-retrospective/) | Generate LESSONS.md files that document what worked and what didn't. Templates for investigations, events, publications, and tools | Dec 29, 2026 |
| [template-selector](./project-templates-toolkit/skills/template-selector/) | Decision tree for choosing the right project documentation template | Dec 29, 2026 |

### Development skills (in `dev-toolkit` plugin)

These fifteen skills ship together as the [dev-toolkit](./dev-toolkit/) plugin. Install via `/plugin install dev-toolkit@claude-skills-journalism` to get all of them at once, or copy individual skills from `dev-toolkit/skills/<name>/`.

| Skill | Description | Updated |
|-------|-------------|--------|
| [accessibility-compliance](./dev-toolkit/skills/accessibility-compliance/) | WCAG 2.2 baseline, alt text, focus management, motion preferences, accessible charts | Dec 29, 2026 |
| [claude-md-updater](./dev-toolkit/skills/claude-md-updater/) | Detect durable session lessons and propose scoped project instruction edits for approval | Dec 29, 2026 |
| [context-engineering-fundamentals](./dev-toolkit/skills/context-engineering-fundamentals/) | Attention budget, lost-in-middle recall, context degradation patterns, and mitigations for long sessions | Dec 29, 2026 |
| [director](./dev-toolkit/skills/director/) | Explicit top-tier direction through workers configured in the applicable project instruction file | Oct 23, 2026 |
| [electron-dev](./dev-toolkit/skills/electron-dev/) | Electron security model (contextIsolation, sandbox), IPC patterns, packaging | Dec 29, 2026 |
| [mobile-debugging](./dev-toolkit/skills/mobile-debugging/) | Reach the console, network, or DOM of a page on a phone or tablet, with or without a Mac or cable, and capture mobile console errors | Dec 29, 2026 |
| [one-way-door](./dev-toolkit/skills/one-way-door/) | Pause for a decision before creating something that is costly to reverse: a database schema, API contract, auth model, infrastructure, or CI pipeline | Dec 29, 2026 |
| [ponytail-dev](./dev-toolkit/skills/ponytail-dev/) | Implement or review software with minimal code and proportional checks | Dec 8, 2026 |
| [python-pipeline](./dev-toolkit/skills/python-pipeline/) | Data pipelines (pandas, polars, DuckDB, asyncio) with modular architecture | Dec 29, 2026 |
| [surface-completeness](./dev-toolkit/skills/surface-completeness/) | Verify UI coverage, accessibility, browser support, performance evidence, and current documentation | Dec 29, 2026 |
| [tv-debloat](./dev-toolkit/skills/tv-debloat/) | Reversible Google TV cleanup, Projectivy, reduced motion, restart checks, and rollback | Dec 29, 2026 |
| [vibe-coding](./dev-toolkit/skills/vibe-coding/) | Plan, checkpoint, and test a build in which an AI coding agent writes most of the code | Dec 29, 2026 |
| [web-scraping](./dev-toolkit/skills/web-scraping/) | Ethical scraping patterns (Playwright, robots.txt, anti-bot defense, terms-of-service) | Dec 29, 2026 |
| [web-ui-best-practices](./dev-toolkit/skills/web-ui-best-practices/) | Container queries, `:has()`, view transitions, scroll-driven animations, signs of taste in web UI | Dec 29, 2026 |
| [zero-build-frontend](./dev-toolkit/skills/zero-build-frontend/) | ESM import maps, htmx, Alpine.js, no-build deployment | Dec 29, 2026 |

### Security skills (in `security-toolkit` plugin)

These five skills ship together as the [security-toolkit](./security-toolkit/) plugin, paired with the `/security-toolkit:hotpatch` slash command. Install via `/plugin install security-toolkit@claude-skills-journalism` to get all of them at once.

| Skill | Description | Updated |
|-------|-------------|--------|
| [api-hardening](./security-toolkit/skills/api-hardening/) | Rate limiting, input validation, CORS, security headers, API key management, defense-in-depth for Express, FastAPI, and serverless | Dec 29, 2026 |
| [private-secret-scanning](./security-toolkit/skills/private-secret-scanning/) | Local Gitleaks scans for staged changes, push ranges, and full history in private repositories, with pre-commit and pre-push hooks, redacted reports, and a fail-closed self-test | Dec 29, 2026 |
| [secure-auth](./security-toolkit/skills/secure-auth/) | Production-ready authentication patterns: password hashing, session management, JWT, OAuth, passkeys / WebAuthn, MFA | Dec 29, 2026 |
| [security-checklist](./security-toolkit/skills/security-checklist/) | Pre-deployment security audit covering OWASP Top 10 fundamentals: authentication, input validation, secrets, database security, compliance basics | Dec 29, 2026 |
| [supply-chain-hardening](./security-toolkit/skills/supply-chain-hardening/) | npm, pnpm and bun install-time cooldown plus sandboxed pre-install scan (bwrap on Linux, sandbox-exec on macOS). Defends against Mini Shai-Hulud-class worms; paired with `/security-toolkit:hotpatch` for the cooldown-bypass case | Dec 29, 2026 |

### Video analysis skills (in `video-toolkit` plugin)

These five skills ship together as the [video-toolkit](./video-toolkit/) plugin. The first four compose into one pipeline. Install via `/plugin install video-toolkit@claude-skills-journalism`, or copy individual skills from `video-toolkit/skills/<name>/`.

| Skill | What it does | Updated |
|-------|--------------|--------|
| [video-download](./video-toolkit/skills/video-download/) | Collect public video from Twitter/X, TikTok, YouTube, Instagram, and Facebook via yt-dlp, with a browser-automation fallback for broken extractors | Dec 29, 2026 |
| [video-transcribe](./video-toolkit/skills/video-transcribe/) | Batch Whisper transcription with a provenance sidecar per transcript; the CPU `whisper.cpp` path is the transcript of record so an auditor can re-run it without a GPU | Dec 29, 2026 |
| [video-frames](./video-toolkit/skills/video-frames/) | Extract frames, build 3x3 grid composites, and run vision analysis over on-screen text, setting, and presentation style | Dec 29, 2026 |
| [video-dashboard](./video-toolkit/skills/video-dashboard/) | Aggregate transcripts and frame analysis into topic, tone, and cross-platform views behind a single-page dashboard | Dec 29, 2026 |
| [create-capture-tutorial](./video-toolkit/skills/create-capture-tutorial/) | Record, edit, and review a silent screen-recorded software tutorial from real footage, with lower-third cues and a two-question playback review ([guide](https://skills.amditis.tech/create-capture-tutorial/)) | Dec 29, 2026 |

## Hooks

Hooks are automated checks that run at specific points in your workflow. Most are **non-blocking warnings**. `one-way-door-check` and `no-ai-attribution` block until you resolve them. `prose-question-guard` blocks a stop once to move a question into `AskUserQuestion`.

The 17 standalone hooks in [`hooks/`](./hooks/) are optional. Copy the hook file and its script, then add the settings shown in the file. Installing a skill package does not enable these top-level hooks. The [prose question guard](./hooks/prose-question-guard.md) uses Python 3 on Windows, macOS, and Linux; its [public guide](https://skills.amditis.tech/prose-question-guard/) includes platform-specific setup and an example from my Claude Code session.

### Writing quality hooks

| Hook | Event | Description |
|------|-------|-------------|
| [ap-style-check](./hooks/ap-style-check.md) | PostToolUse | Flag common AP Style violations |
| [ai-slop-detector](./hooks/ai-slop-detector.md) | PostToolUse | Warn about AI-generated patterns |
| [accessibility-check](./hooks/accessibility-check.md) | PostToolUse | Check alt text, heading structure, link text |
| [copywriting-preflight](./hooks/copywriting-preflight.md) | UserPromptSubmit | Interview for intent before drafting a new piece or revision |

### Verification hooks

| Hook | Event | Description |
|------|-------|-------------|
| [source-attribution-check](./hooks/source-attribution-check.md) | PostToolUse | Flag unattributed quotes and claims |
| [verification-reminder](./hooks/verification-reminder.md) | PostToolUse | Prompt to verify facts before including |
| [data-methodology-check](./hooks/data-methodology-check.md) | PostToolUse | Ensure data stories include methodology |

### Editorial workflow hooks

| Hook | Event | Description |
|------|-------|-------------|
| [source-diversity-check](./hooks/source-diversity-check.md) | PostToolUse | Note when sources may lack diversity |
| [legal-review-flag](./hooks/legal-review-flag.md) | PostToolUse | Flag potentially defamatory content |
| [pre-publish-checklist](./hooks/pre-publish-checklist.md) | Stop | Reminder checklist before completing tasks |
| [deadline-tracker](./hooks/deadline-tracker.md) | SessionStart | Surface upcoming deadlines |

### Preservation hooks

| Hook | Event | Description |
|------|-------|-------------|
| [archive-reminder](./hooks/archive-reminder.md) | PostToolUse | Remind to archive URLs when citing sources |

### Interaction hooks

| Hook | Event | Purpose |
|------|-------|---------|
| [prose-question-guard](./hooks/prose-question-guard.md) | Stop | Nudge prose questions into `AskUserQuestion`; [installation and guide](https://skills.amditis.tech/prose-question-guard/) |

### Development hooks

| Hook | Event | Description |
|------|-------|-------------|
| [one-way-door-check](./hooks/one-way-door-check.md) | PreToolUse | Block creation of files representing irreversible architectural decisions |
| [bug-report-detector](./hooks/bug-report-detector.md) | UserPromptSubmit | Detect bug reports and remind the agent to establish the failure before fixing it |
| [pre-commit-review](./hooks/pre-commit-review.md) | PreToolUse | Show Claude the staged and unstaged changes at each commit, and ask first when a change removes a safety rule |
| [no-ai-attribution](./hooks/no-ai-attribution.md) | PreToolUse | Block AI authorship credit in commits, PR bodies, and comments before they land |

## Skill structure

Each shared skill follows the Agent Skills standard:

```
skill-name/
├── SKILL.md          # Main instructions (required)
├── examples/         # Example inputs/outputs (optional)
├── templates/        # Reusable templates (optional)
└── scripts/          # Helper scripts (optional)
```

### SKILL.md format

```yaml
---
name: skill-name
description: When to use this skill and what it does
---

# Skill title

Instructions and knowledge for Claude to use.
```

## Usage examples

### Source verification

When you ask Claude to verify a claim or check a source:

```
"Can you help me verify this viral tweet claiming [X]?"
"What steps should I take to verify this document?"
"Help me check if this image is authentic"
```

### Interview preparation

When preparing for interviews:

```
"Help me prepare questions for interviewing the mayor about the budget"
"What background research should I do before this interview?"
"Create a question framework for an investigative interview"
```

### Story pitching

When developing story ideas:

```
"Help me pitch this feature story idea"
"Draft a query letter for this freelance investigation"
"What's the angle for this daily news story?"
```

### Fact-checking

When verifying claims:

```
"Walk me through fact-checking this politician's statement"
"Help me document the evidence for this claim"
"What rating should this fact-check receive?"
```

### Project documentation

When setting up or closing projects:

```
"Generate project instructions for this investigation project"
"Write a retrospective for the conference website we just finished"
"Which template should I use for this newsletter project?"
```

### Social media intelligence

When investigating online narratives:

```
"Help me analyze this account for authenticity"
"Track how this claim is spreading across platforms"
"Check for signs of coordinated behavior"
```

### Web archiving and monitoring

When preserving or tracking content:

```
"Archive this page to multiple services for redundancy"
"Set up monitoring for changes to this government page"
"Find academic papers related to this topic"
```

## Contributing

Contributions welcome! See [CONTRIBUTING.md](./CONTRIBUTING.md) for the full guide, skill structure, testing, and style guidelines.

Quick version: fork, create your skill with a `SKILL.md` frontmatter file, run `npm run validate:agent-skills`, test the clients affected by your change, and submit a PR.

## Target audiences

- **Investigative journalists** - source verification, FOIA, data analysis
- **Newsroom developers** - scraping, data pipelines, visualization tools
- **Academic researchers** - writing, methodology, peer review
- **Graduate students** - thesis writing, literature reviews, proposals
- **Communications professionals** - content strategy, research methods
- **Fact-checkers** - verification workflows, evidence documentation
- **Digital archivists** - preservation, metadata, knowledge graphs
- **Editors** - workflow management, style enforcement, quality control

## Related resources

- [Anthropic official skills](https://github.com/anthropics/skills)
- [Claude Code documentation](https://code.claude.com/docs/en/overview)
- [Codex skills documentation](https://learn.chatgpt.com/docs/build-skills)
- [Agent Skills specification](https://agentskills.io/specification)
- [autopunk-media-skills](https://github.com/ur-grue/autopunk-media-skills), broadcast, TV, podcast, and radio production skills; complements this repo's investigative focus. Free library, paired with a paid product ([autopunk.io](https://autopunk.io))
- [NICAR (Investigative Reporters & Editors)](https://www.ire.org/nicar/)
- [First Draft News](https://firstdraftnews.org/)
- [Verification Handbook](https://verificationhandbook.com/)
- [AP Stylebook](https://www.apstylebook.com/)
- [Bellingcat OSINT guides](https://www.bellingcat.com/resources/)

## License

MIT License - See [LICENSE](./LICENSE) for details.

## Author

Joe Amditis ([@jamditis](https://github.com/jamditis))
