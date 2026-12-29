# dev-toolkit

Fifteen development-focused skills for journalists, researchers, and small newsroom dev teams.

## Skills in this plugin

| Skill | What it covers |
|---|---|
| accessibility-compliance | WCAG 2.2 checks, alt text, captions, accessible charts and forms, legal dates |
| claude-md-updater | Detect durable session lessons and propose scoped project instruction edits |
| context-engineering-fundamentals | Keeping instructions, evidence, and task state usable in long sessions |
| director | Explicit top-tier direction through the workers configured in the project instruction file |
| electron-dev | Electron security baseline, IPC, tray, node-pty, packaging, signing, notarization |
| mobile-debugging | Chrome DevTools on Android, Safari Web Inspector, in-page consoles, cloud devices |
| one-way-door | Pause for a decision before creating something that is costly to reverse |
| ponytail-dev | Minimal-code implementation and review with proportional checks |
| python-pipeline | Batch pipelines that can stop and resume (pandas, polars, DuckDB, asyncio, SQLite) |
| surface-completeness | Checks that a shared interface change reached every page, state, and guide |
| [tv-debloat](skills/tv-debloat/) | Reversible Google TV cleanup, launcher setup, reduced motion, restart checks, and rollback |
| vibe-coding | Planning, checkpoints, tests, and shared instruction files for a build that an AI agent writes |
| web-scraping | Extraction cascade, refusals and blocks, polite pacing, evidence records, and legal limits |
| web-ui-best-practices | Speed, loading states, URLs, saved work, copy, and current CSS features with browser versions |
| zero-build-frontend | Local ES modules, React with htm, htmx, Alpine.js, Leaflet maps, browser extensions |

## Installation

```
/plugin marketplace add jamditis/claude-skills-journalism
/plugin install dev-toolkit@claude-skills-journalism
```

The plugin form invokes the skill as `/dev-toolkit:director`. For the literal
`/director` command, copy or symlink the standalone skill into the personal
Claude Code skills directory:

```sh
mkdir -p ~/.claude/skills
cp -r dev-toolkit/skills/director ~/.claude/skills/
```

## See also

- [`journalism-core`](../journalism-core/README.md), 16 skills for reporting, verification, publishing
- [`research-toolkit`](../research-toolkit/README.md), 6 skills for research, archives, academic workflows
