---
name: foia-requests
description: US federal FOIA and state public records requests, including NJ OPRA. Use when drafting a request, tracking deadlines, challenging fees or exemptions, or appealing a denial. For Brazil, use brazil-records-requests.
---

# FOIA and public records requests

Get government records in the United States: choose the law, draft the request, track the clock, and fight a bad answer.

## Route the request

| Records held by | Law | Read |
|-----------------|-----|------|
| Federal executive agency | FOIA, 5 U.S.C. § 552 | [federal-request-template.md](references/federal-request-template.md) |
| New Jersey state or local agency | OPRA | [nj-opra.md](references/nj-opra.md) |
| Other state or local agency | That state's law | [state-laws.md](references/state-laws.md) |
| Congress or federal courts | FOIA does not apply | Use public dockets, committee records, and the body's own access rules |
| Brazilian public body | LAI | Use **brazil-records-requests** |

Check first whether the record is already public: the agency's FOIA reading room, MuckRock, the data portal, or a past release to another requester.

File on the agency's own route. [FOIA.gov](https://www.foia.gov) lists each federal agency's portal and contact. Rules change: from Jan. 4, 2027, OPM accepts requests only through FOIA.gov, its own portal, or email.

State law is not federal law. Do not cite FOIA exemptions, fee categories, or deadlines in a state request.

## Draft the request

### Be specific but not too narrow
- Weak: "All documents about climate change"
- Weak: "The email from John Smith on March 15, 2024 at 2:47 PM"
- Better: "Emails between [Office] and [External Party] regarding [Topic] from [Date Range]"

### Use agency terminology
- Research how agency categorizes information
- Use their document type names (memos, briefings, reports)
- Reference specific programs or initiatives by official name
- Include relevant file numbers if known

### Define your terms
- Specify what you mean by "communications" (emails, texts, calls?)
- Define "records" (include drafts? attachments?)
- Clarify "regarding" vs "mentioning" vs "primarily about"

### Request specific record types
- Emails and email attachments
- Text messages and messaging apps
- Printed Correspondence (letters, faxes)
- Calendar entries and meeting invites
- Memoranda, briefing papers and presentations
- Contracts, purchase orders and invoices
- Meeting minutes and notes
- Policies and procedures
- Databases and datasets; schema for databases/datasets

### Fees

Ask for a fee waiver and, as a separate request, news media status. A federal news media requester pays only for copies, with the first 100 pages free, even if the waiver is denied. State a dollar limit so that the agency must contact you before it charges more.

### Expedited processing

Ask only when you can show urgency to inform the public or a threat to life or safety. The federal request must include a statement that you certify as true and correct. The agency must decide within 10 days.

## Track the clock

Federal FOIA gives the agency 20 working days for a determination. The clock starts when the responsible component receives the request, or at most 10 days after another FOIA office of the agency receives it. It does not start on the day that you send it.

- The agency can pause the clock once to ask you for information, and also to settle a fee question. Answer the same day.
- For "unusual circumstances" the agency can add 10 working days with written notice.
- A missed deadline lets you sue without an appeal. It rarely makes the records arrive. Call the FOIA contact, then ask the agency's FOIA public liaison for help.

```python
from datetime import date, timedelta

import holidays  # pip install holidays


def foia_deadline(received: date, working_days: int = 20) -> date:
    """Federal deadline, counted from the day after the agency received the request.

    Add 10 working days for unusual circumstances. Add any days that the
    agency paused the clock by hand.
    """
    federal_holidays = holidays.US()
    deadline = received
    while working_days:
        deadline += timedelta(days=1)
        if deadline.weekday() < 5 and deadline not in federal_holidays:
            working_days -= 1
    return deadline
```

For each request, record the agency, request text, date sent, date received, tracking number, contact, current deadline, fee decisions, response dates, pages released and withheld, exemptions cited, and appeal deadline. Use **deadline-and-reply-tracking** when you manage many requests.

Letters for a status check and a fee appeal are in [letters.md](references/letters.md).

## Review the response

### Administrative check
- [ ] Response received by deadline?
- [ ] Tracking number matches
- [ ] Request description accurate
- [ ] All requested record types addressed

### Completeness assessment
- [ ] All date ranges covered?
- [ ] All offices/divisions searched?
- [ ] Search terms used listed?
- [ ] Any referrals to other agencies?

### Exemption analysis
For each exemption claimed:
- [ ] Specific exemption cited (e.g., "Exemption 6")
- [ ] Explanation provided for each withholding
- [ ] Foreseeable harm articulated?
- [ ] Segregable portions released?

### Document review
- [ ] Page count matches stated total
- [ ] Documents legible
- [ ] Redactions clearly marked
- [ ] Index provided (Vaughn index if applicable)

### Fee assessment
- [ ] Charges match estimate?
- [ ] Itemized breakdown provided?
- [ ] Fee category correct (media, educational, commercial, other)?

### The nine federal exemptions

| Exemption | Covers | What to test |
|-----------|--------|--------------|
| (b)(1) | Properly classified national security information | Classification date, level, and authority |
| (b)(2) | Internal personnel rules only: employee relations and human resources | The Supreme Court narrowed it in *Milner v. Navy* (2011). It does not cover general internal or security matters |
| (b)(3) | Information that another statute protects | Which statute, and does it fit this record? |
| (b)(4) | Trade secrets and confidential commercial information | Did the company treat it as confidential? |
| (b)(5) | Privileged agency communications | Is it predecisional and deliberative? Facts are usually releasable, and the deliberative process privilege ends at 25 years |
| (b)(6) | Personal privacy in personnel, medical, and similar files | Weigh the public interest in how the agency works |
| (b)(7) | Law enforcement records, only for the harms in parts (A) to (F): open proceedings, fair trial, privacy, confidential sources, techniques, safety | Which part, and is the case still open? |
| (b)(8) | Bank examination reports | |
| (b)(9) | Oil and gas well data | |

For every exemption, the agency must also foresee harm from release (5 U.S.C. § 552(a)(8)(A)) and release the parts that are not exempt. Compare the redactions with other releases of the same document. Text that one office redacts, another often releases.

## Appeal

| Jurisdiction | Deadline | Where |
|--------------|----------|-------|
| Federal FOIA | The date in the denial letter, at least 90 days | Agency appeals office |
| New Jersey OPRA | 45 days | Government Records Council or Superior Court, not both |
| New York FOIL | 30 days | The agency's appeals officer |
| California PRA | No administrative appeal | Superior Court |

Appeal every federal denial that you may want to take to court. An unappealed denial usually blocks a lawsuit. Challenge the search as well as the redactions, and name the offices, systems, or people that the agency did not search. The template is in [letters.md](references/letters.md).

The Office of Government Information Services ([OGIS](https://www.archives.gov/ogis)) mediates federal disputes for free. It does not stop the appeal clock, so file the appeal first.

## Requests to several agencies

Send the same request to each agency that could hold a copy. Different offices redact differently, and one release is your best evidence against another agency's refusal. Log each referral from one agency to another, and ask the receiving agency for its own tracking number.

Keep each response exactly as received, in a dated folder, before you rename, merge, or run text recognition on it. Index large releases by document date, author, recipient, type, and exemptions.

## Limits

Legal details were checked on December 29, 2026. This is reporting guidance, not legal advice. Before a lawsuit, a protective order, or a fee dispute, contact your outlet's lawyer or the [Reporters Committee](https://reporterscommittee.org).

## Related

- **deadline-and-reply-tracking**, statutory clocks, replies, and appeal deadlines
- **brazil-records-requests**, requests to Brazilian public bodies
- **data-journalism**, work with a released dataset
