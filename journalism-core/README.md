# journalism-core

Sixteen core journalism skills for Claude Code and Codex, covering reporting, verification, and publishing workflows for working journalists.

## What's in this plugin

| Skill | Purpose |
|---|---|
| **ai-writing-detox** | Eliminate AI-generated writing patterns that erode reader trust |
| **brazil-records-requests** | Public records requests under Brazil's Access to Information Law (Lei 12.527/2011), portal selection, drafting, and the four-level appeal chain |
| **crisis-communications** | Rapid-response and breaking-news verification frameworks |
| **data-journalism** | Dataset analysis, chart and map creation, statistical reasoning, data-driven story structure |
| **editorial-workflow** | Assignment tracking, deadlines, and editorial calendars |
| **fact-check-workflow** | Structured claim verification, evidence gathering, and rating scales |
| **foia-requests** | Federal FOIA and state public records requests: templates, deadlines, exemptions, appeals, a New Jersey OPRA guide, and a 50-state law table |
| **interview-prep** | Pre-interview research, question frameworks, and consent scripts |
| **interview-transcription** | Recording setup, local WhisperX transcription with speaker labels, tool choice for sensitive audio, and quote checks |
| **meeting-transcript-actions** | Verified meeting notes, decisions, owned actions, and unresolved questions |
| **newsletter-publishing** | Email newsletter strategy, template, list hygiene, platform choice, and current Gmail, Yahoo, and Outlook sender rules |
| **newsroom-style** | AP Style enforcement for journalism writing |
| **photo-metadata** | Embed caption, byline, credit, alt text, keywords, copyright or Creative Commons license, AI-source labeling (IPTC Digital Source Type), and Google-Images licensing into a photo's IPTC/EXIF/XMP metadata; strip GPS for source protection and read C2PA Content Credentials, for wire and archive use |
| **social-media-intelligence** | Narrative tracking, account checks, a screen for near-identical posts, and current platform access rules |
| **source-verification** | Source credibility, image and video verification, synthetic media checks, and C2PA Content Credentials |
| **story-pitch** | Pitch templates for daily news, features, investigations, and freelance queries |

## Installation

Install via the `claude-skills-journalism` Marketplace:

```
/plugin marketplace add jamditis/claude-skills-journalism
/plugin install journalism-core@claude-skills-journalism
```

Or install individual skills directly into `~/.claude/skills/` if you prefer not to use the plugin system, see the project README.

## Cross-references to skills outside this bundle

A few skills in this bundle reference siblings in other bundles. The references are advisory ("see also"), the skills work standalone if those bundles aren't installed:

- **source-verification** points to `social-media-intelligence` (deeper account analysis) and `web-archiving` (full archiving workflows)
- **interview-prep** points to `web-archiving` (recovering deleted social media content)
- **meeting-transcript-actions** points to `record-reconciliation` in newsroom-agent-ops (canonical records and privacy controls)
- **foia-requests** points to `deadline-and-reply-tracking` (statutory clocks, responses, and appeals)
- **brazil-records-requests** is a companion to `foia-requests` (Brazil vs. US jurisdiction) and does not depend on other bundles

## Maintenance

Skills are updated against current authoritative sources.

Facts that change were last checked on December 29, 2026:

- **foia-requests**, the federal statute and rules, the NJ OPRA changes of 2024, and state deadline changes
- **brazil-records-requests**, Lei 12.527/2011, Decreto 7.724/2012, and the move of federal requests from Fala.BR to Informa.BR on June 30, 2026
- **newsletter-publishing**, Gmail, Yahoo, and Outlook sender rules, and platform prices
- **social-media-intelligence**, API and research access for each platform
- **source-verification** and **photo-metadata**, C2PA support in cameras, phones, and tools
- **newsroom-style**, the 2026 edition of the AP Stylebook
- **interview-prep**, recording-consent law

## License

MIT, see the parent repo `LICENSE`.
