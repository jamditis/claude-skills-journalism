# research-toolkit

Six skills for research, source preservation, and academic workflows. Built for journalists, researchers, librarians, and academics who need to find, preserve, and analyze evidence across the web.

## What's in this plugin

| Skill | Purpose |
|---|---|
| **academic-writing** | Research methodology, scholarly communication, literature reviews, grant proposals, citation management, and peer-review preparation |
| **content-access** | Legal ways to read paywalled or region-blocked material: open copies, library access, author requests, and fair use |
| **digital-archive** | Building a searchable archive from a collection of articles or transcripts, with AI tags, an entity graph, and exports (patterns from the Jay Rosen Digital Archive project) |
| **free-apis-catalog** | Curated free APIs by subject, with limits and license terms, a list of closed and changed services, and questions for choosing one |
| **page-monitoring** | Page change detection, uptime checks, alerts, and RSS feeds for sites without one, with hosted or self-hosted tools |
| **web-archiving** | Finding and saving copies of web pages with the Wayback Machine, Perma.cc, and ArchiveBox, plus evidence records |

## Installation

Install via the `claude-skills-journalism` Marketplace:

```
/plugin marketplace add jamditis/claude-skills-journalism
/plugin install research-toolkit@claude-skills-journalism
```

Or install individual skills directly into `~/.claude/skills/` if you prefer not to use the plugin system, see the project README.

## Cross-references to skills outside this bundle

A few skills here interact with siblings in the `journalism-core` bundle. References are advisory ("see also"), the skills work standalone if `journalism-core` is not installed:

- **web-archiving** is referenced from `journalism-core/source-verification` (full archiving workflows) and `journalism-core/interview-prep` (recovering deleted social-media content)
- **content-access** complements `journalism-core/foia-requests` for primary-source acquisition

## Maintenance

All six skills were checked against primary sources on December 29, 2026. These parts age fastest:

- **academic-writing:** NIH and NSF rules, open access policies, and AI policies
- **content-access:** API limits and library services
- **free-apis-catalog:** limits, license terms, and closed services. Reddit public access ends in March 2027
- **page-monitoring:** free plans of the hosted services
- **web-archiving:** Save Page Now limits, ArchiveBox commands, and the status of archive.today
