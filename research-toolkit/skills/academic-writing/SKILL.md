---
name: academic-writing
description: Scholarly papers and research rules. Use for journal articles, literature reviews, NIH or NSF grants, peer review, preprints, or AI disclosure.
---

# Academic writing and research methodology

Guidance for research design, scholarly papers, peer review and research ethics.

Funder and publisher rules change during a project. Open the linked policy before you state a rule, a deadline or a limit to the user.

Load a reference file only when the task needs it:

| Task | File |
|------|------|
| NIH or NSF proposal, budget justification, indirect costs | `references/grants.md` |
| Journal choice, open access, funder mandates, cover letter, preprints, ORCID, DOI | `references/publishing.md` |
| AI policy, disclosure statement, AI detectors | `references/ai-use.md` |

## Research design fundamentals

### Research question development

```markdown
## Crafting a research question

### The FINER criteria
- **F**easible: Can you actually do this research?
- **I**nteresting: Does it matter to the field?
- **N**ovel: Does it add new knowledge?
- **E**thical: Can it be done ethically?
- **R**elevant: Does it address a real problem?

### Question types
| Type | Purpose | Example |
|------|---------|---------|
| Descriptive | Document phenomena | "What are the characteristics of X?" |
| Comparative | Compare groups/conditions | "How does X differ between groups?" |
| Correlational | Examine relationships | "Is there a relationship between X and Y?" |
| Causal | Establish causation | "Does X cause Y?" |
| Exploratory | Generate hypotheses | "What factors might explain X?" |

### Refining your question
Start broad → Narrow progressively

Draft 1: "How does social media affect politics?"
Draft 2: "How does X (Twitter) use affect political polarization?"
Draft 3: "How does exposure to partisan X accounts affect
         political attitude polarization among US adults?"
Draft 4: "Does increased exposure to ideologically homogeneous X
         feeds increase affective polarization among politically
         engaged US adults aged 18-35?"
```

### Literature review strategy

```markdown
## Systematic literature search

### Database selection by field
- **Multidisciplinary**: Web of Science, Scopus, Google Scholar
- **Social Sciences**: JSTOR, ProQuest, SSRN
- **Communication**: Communication & Mass Media Complete, Communication Abstracts
- **Health**: PubMed, MEDLINE, CINAHL
- **Education**: ERIC
- **Business**: Business Source Complete

### Search strategy template
1. **Identify key concepts** from research question
2. **Generate synonyms** for each concept
3. **Combine with Boolean operators**

Example for: "social media political polarization"

Concept 1: social media
- OR: Twitter, "X (Twitter)", Facebook, Instagram, "social networking sites",
      "online platforms", "digital media"

Concept 2: political
- OR: partisan, ideological, electoral, civic

Concept 3: polarization
- OR: division, extremism, "attitude change", radicalization

Combined search:
(Twitter OR Facebook OR "social media" OR "social networking")
AND (political OR partisan OR ideological)
AND (polarization OR division OR extremism)

### Inclusion/exclusion criteria
Document your criteria:
- Publication date range: [X to present]
- Languages: [English only / multiple]
- Publication types: [Peer-reviewed only / include preprints]
- Geographic scope: [Global / specific countries]
- Methodologies: [All / specific approaches]

### Managing your search
- Save searches to re-run later
- Export results to reference manager
- Track number of results at each stage
- Document date of each search
- Report a systematic review with the PRISMA 2020 checklist and flow diagram
```

### Citation management

```python
# Zotero/reference manager integration patterns

# For automated citation workflows
CITATION_STYLES = {
    'apa7': 'American Psychological Association 7th edition',
    'mla9': 'Modern Language Association 9th edition',
    'chicago': 'Chicago Manual of Style 18th edition',
    'harvard': 'Harvard Reference format',
    'ieee': 'IEEE',
    'vancouver': 'Vancouver (medicine)',
}

# BibTeX entry template
BIBTEX_ARTICLE = """
@article{{{citekey},
    author = {{{author}}},
    title = {{{title}}},
    journal = {{{journal}}},
    year = {{{year}}},
    volume = {{{volume}}},
    number = {{{number}}},
    pages = {{{pages}}},
    doi = {{{doi}}}
}}
"""

# Common citation patterns by context
CITATION_CONTEXTS = {
    'introducing_concept': "According to Author (Year), ...",
    'supporting_claim': "Research has shown that X (Author, Year; Author, Year).",
    'contrasting': "While Author (Year) argues X, Author (Year) contends Y.",
    'methodology_reference': "Following the method developed by Author (Year), ...",
    'direct_quote': 'Author (Year) states that "exact quote" (p. X).',
}
```

## Paper structure and writing

### IMRaD structure (scientific papers)

```markdown
## Standard research paper sections

### Abstract (150-300 words typically)
- Background (1-2 sentences)
- Purpose/objective (1 sentence)
- Methods (2-3 sentences)
- Results (2-3 sentences)
- Conclusions (1-2 sentences)

### Introduction
**Funnel structure:**
1. Broad context - Why does this topic matter?
2. Narrow focus - What's the specific problem?
3. Gap identification - What don't we know?
4. Research question/hypothesis - What will you investigate?
5. Contribution preview - Why does this study matter?

### Literature Review
**Organize thematically, not chronologically:**
1. Theme 1: Key findings, debates, gaps
2. Theme 2: Key findings, debates, gaps
3. Theme 3: Key findings, debates, gaps
4. Synthesis: How themes connect to your study

### Methods
**The reproducibility test:** Could another researcher replicate your study from this section alone?

Include:
- Participants/sample (who, how selected, N)
- Materials/measures (what instruments, their validity)
- Procedure (step-by-step what happened)
- Analysis approach (statistical tests, qualitative methods)
- Ethical considerations (IRB, consent)

### Results
**Report, don't interpret:**
- Present findings systematically
- Use tables/figures for complex data
- Report effect sizes, not just p-values
- Address each research question/hypothesis

### Discussion
**Reverse funnel structure:**
1. Summary of key findings
2. Interpretation in context of literature
3. Theoretical implications
4. Practical implications
5. Limitations
6. Future research directions
7. Conclusion
```

### Academic writing style

```markdown
## Writing conventions

### Voice and tense
| Section | Tense | Example |
|---------|-------|---------|
| Abstract | Past (methods/results), Present (conclusions) | "We found... This suggests..." |
| Introduction | Present (established knowledge) | "Research shows..." |
| Methods | Past | "Participants completed..." |
| Results | Past | "Analysis revealed..." |
| Discussion | Present + Past | "These findings indicate... We found..." |

### Hedging language
Appropriate hedging (avoiding overclaiming):
- "This suggests that..." (not "This proves that...")
- "may be related to" (not "causes")
- "Results indicate..." (not "Results demonstrate conclusively...")
- "One possible explanation..." (not "The explanation...")

### Transition words by function
**Addition:** furthermore, moreover, additionally, in addition
**Contrast:** however, nevertheless, conversely, in contrast
**Cause/effect:** therefore, consequently, as a result, thus
**Example:** for instance, specifically, to illustrate
**Sequence:** first, subsequently, finally, meanwhile
**Summary:** in summary, overall, in conclusion

### Paragraphs
Each paragraph should:
1. Begin with a topic sentence
2. Contain one main idea
3. Include supporting evidence
4. Connect to adjacent paragraphs
5. Average 100-200 words (varies by field)
```

### Common writing problems

```markdown
## Issues to avoid

### Wordiness
❌ "It is important to note that the results demonstrate..."
✅ "Results demonstrate..."

❌ "In order to investigate..."
✅ "To investigate..."

❌ "A total of 50 participants..."
✅ "Fifty participants..."

### Weak verbs
❌ "The study was conducted by the researchers"
✅ "The researchers conducted the study"

❌ "There was a significant difference found"
✅ "We found a significant difference"

### Vague language
❌ "Several studies have shown..."
✅ "Three studies (Author, Year; Author, Year; Author, Year) showed..."

❌ "The results were significant"
✅ "The results were statistically significant (p < .05, d = 0.45)"

### Unnecessary jargon
- Define technical terms on first use
- Use simpler words when equally precise
- Consider your audience's expertise level

### Citation problems
❌ Citing secondary sources without noting
✅ "(Author, Year, as cited in Author, Year)"

❌ String citations without synthesis
✅ Group citations that make the same point; distinguish those that differ
```

## Peer review and revision

### Responding to reviewers

```markdown
## Response letter template

Dear Editor and Reviewers,

Thank you for the thoughtful feedback on our manuscript titled "[Title]"
(Manuscript ID: [Number]). We have carefully considered all comments and
revised the manuscript accordingly. Below, we provide point-by-point
responses to each comment.

---

## Reviewer 1

### Comment 1.1
[Quote or paraphrase the reviewer's comment]

**Response:**
[Your response explaining what you did]

**Changes made:**
[Quote the specific changes with page/line numbers]
"New text here..." (p. X, lines XX-XX)

### Comment 1.2
[Continue for each comment]

---

## Reviewer 2
[Same format]

---

We believe these revisions have substantially strengthened the manuscript
and hope you will find it suitable for publication in [Journal Name].

Sincerely,
[Authors]
```

### Handling criticism

```markdown
## Types of reviewer feedback

### Must address
- Methodological concerns
- Missing literature
- Unclear writing
- Logical gaps in argument
- Statistical errors

### Negotiate carefully
- Requests for additional analyses
- Suggestions to restructure
- Disagreements on interpretation

### Pushback appropriately
- Requests outside scope
- Misunderstandings of your argument
- Contradictory advice from reviewers

### Response strategies
**Agreement:** "We thank the reviewer for this suggestion. We have [action]."
**Partial agreement:** "We appreciate this point. While [acknowledge validity], we [explain your approach]. However, we have [partial accommodation]."
**Respectful disagreement:** "We thank the reviewer for raising this issue. We have considered this carefully; however, [explanation]. We hope the reviewer will find this reasoning persuasive."
```

## Grant proposals

Read `references/grants.md` before you outline a proposal. NIH and NSF use different structures:

- **NIH:** one page of Specific Aims, then a Research Strategy with Significance, Innovation and Approach. The three sections share one limit: 12 pages for an R01, 6 for an R03 or R21.
- **NSF:** a Project Description of at most 15 pages with a separate Broader Impacts section.

## Publishing and identifiers

Read `references/publishing.md` to choose a journal, check a funder mandate, write a cover letter or post a preprint. Three rules prevent the most common mistakes:

- Check the policy of the funder that pays for the work. Do not rely on a summary of the Nelson Memo or Plan S.
- Confirm who pays an open access charge before you submit.
- Vet an unknown journal with Think. Check. Submit. and DOAJ.

## Research ethics

### Ethical considerations checklist

```markdown
## Before starting research

### Human subjects
- [ ] IRB/ethics board approval obtained
- [ ] Informed consent procedures established
- [ ] Vulnerable populations identified and protected
- [ ] Privacy and confidentiality measures in place
- [ ] Data security plan established
- [ ] Risk/benefit ratio acceptable

### Data management
- [ ] Data management plan created
- [ ] Secure storage arranged
- [ ] Sharing/archiving plans documented
- [ ] Retention period determined
- [ ] Destruction procedures established

### Authorship
- [ ] Contribution criteria discussed (use ICMJE definition: substantial
      contribution + drafting/revising + final approval + accountability)
- [ ] Author order agreed upon
- [ ] All contributors will meet authorship criteria
- [ ] Acknowledgments planned for non-author contributors
- [ ] **CRediT taxonomy** (credit.niso.org) roles assigned for each
      author if the journal uses them. The 14 roles are Conceptualization,
      Methodology, Software, Validation, Formal analysis, Investigation,
      Resources, Data curation, Writing - original draft, Writing -
      review & editing, Visualization, Supervision, Project administration,
      Funding acquisition.

### Conflicts of interest
- [ ] Financial conflicts identified
- [ ] Non-financial conflicts identified
- [ ] Disclosure plan established

### Reproducibility
- [ ] Analysis plan pre-registered on **OSF** (osf.io) or **AsPredicted**
      (aspredicted.org) before data collection, distinguishes
      confirmatory from exploratory analyses and protects against
      HARKing. OSF still takes registrations, but it stopped creating new
      OSF Projects in November 2026 (cos.io/osf-changes). Check whether the target journal accepts **Registered
      Reports** (peer review of the design *before* data collection,
      with in-principle acceptance regardless of results), over 300
      journals offer this format (cos.io/initiatives/registered-reports).
- [ ] Code will be shared (consider a GitHub release + Zenodo DOI for
      versioned, citable code archives)
- [ ] Data will be shared (FAIR principles; institutional repository,
      Dryad, Figshare, or domain-specific repository as appropriate)
- [ ] Materials will be shared
```

### Avoiding research misconduct

```markdown
## Types of misconduct

### Fabrication
- Making up data or results
- Never acceptable under any circumstances

### Falsification
- Manipulating data, equipment, or processes
- Selectively omitting data to change conclusions
- Image manipulation beyond acceptable adjustment

### Plagiarism
- Using others' words without attribution
- Self-plagiarism (reusing own published work without acknowledgment)
- Paraphrasing too closely

### Other questionable practices
- P-hacking (running multiple analyses until significant)
- HARKing (hypothesizing after results known)
- Salami slicing (fragmenting one study into many papers)
- Gift/ghost authorship
- Selective reporting of results
```

## AI use in academic writing

Read `references/ai-use.md` before you advise on a policy or write a disclosure. These rules always apply:

- Do not list a model as an author.
- Open every citation that a model suggested. Do not cite a source that you could not find.
- Do not let a model supply data, results or images that the research did not produce.
- Record the tool, version, dates and use while you work, then disclose in the journal's own wording.
- If the user prepares an NIH application, warn that NIH does not consider applications that AI substantially developed.

## Productivity and workflow

### Writing routine

```markdown
## Sustainable academic writing

### Daily writing practice
- Write at same time daily (habit formation)
- Start with minimum viable goal (e.g., 30 minutes)
- Track progress (word counts, time)
- Protect writing time from meetings/email

### Managing large projects
1. Break into smallest possible tasks
2. Set deadlines for each component
3. Schedule regular writing blocks
4. Build in buffer time
5. Get feedback early and often

### Overcoming blocks
- Start with easiest section
- Write a "shitty first draft" (Anne Lamott)
- Use placeholders for citations/data
- Talk through ideas with colleague
- Change environment
- Return to outline/structure
```

### Tools for academics

| Purpose | Tools |
|---------|-------|
| Reference management | Zotero (recommended: open source, syncs across devices), Paperpile (web, Google Docs integration), EndNote, Citavi, Mendeley Reference Manager. The older Mendeley Desktop no longer gets updates |
| Writing | Scrivener, Overleaf (LaTeX collaboration), Word, Typst (newer LaTeX alternative) |
| Collaboration | Google Docs, Overleaf, HedgeDoc |
| Version control | Git / GitHub / GitLab (true version control). **Word's Track Changes is collaborative editing, not version control**, it lacks branching, merging, history rewrite, and atomic commits. |
| Task management | Todoist, Notion, Trello |
| Focus | Forest, Freedom, Cold Turkey |
| Analysis | R, Python, SPSS, Stata, NVivo, Julia |
| Visualization | R/ggplot2, Python/matplotlib + plotly, Observable, Tableau |
| AI writing tools | Read `references/ai-use.md` first |
