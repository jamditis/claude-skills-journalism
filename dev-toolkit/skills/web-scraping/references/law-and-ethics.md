# Law and ethics

Checked in December 2026. This is background for a conversation with a lawyer, not legal advice. The answer depends on the place, the site, the data, and how you got access.

## United States

**Computer Fraud and Abuse Act.** In [*Van Buren v. United States*](https://www.supremecourt.gov/opinions/20pdf/19-783_k53l.pdf) (2021), the Supreme Court read "exceeds authorized access" narrowly. In [*hiQ Labs v. LinkedIn*](https://cdn.ca9.uscourts.gov/datastore/opinions/2022/04/18/17-16783.pdf) (2022), the Ninth Circuit found that scraping pages open to everyone probably does not violate the act. That was a decision on a preliminary injunction in one circuit, not a national rule, and the trial court later ruled that hiQ had broken LinkedIn's user agreement. Pages behind a login are a different case. States have their own computer laws.

**Circumvention (DMCA section 1201).** This is the area that moves fastest. In *Reddit v. SerpApi* (S.D.N.Y., July 31, 2026), the court [let most of Reddit's section 1201 claims continue](https://www.loeb.com/en/insights/publications/2026/08/reddit-v-serpapi-llc) against companies accused of defeating a search engine's bot controls. That is an early ruling, not a final one, but it means that getting around a CAPTCHA or bot check can create a separate claim, even when the page behind it is public.

**Terms of service.** Breaking them can support a civil claim, especially if you accepted them when you created an account.

**Copyright.** Facts are free to use. Text, photos, and video usually are not, and collecting them is a separate question from publishing them.

## European Union and United Kingdom

Data protection law covers personal data even when it is public, and can apply to a scraper outside the region. You need a lawful basis, a limited purpose, and a plan for people's rights. Many countries have an exemption for journalism, but its scope differs.

The European Data Protection Board published [draft guidelines on scraping for generative AI](https://www.edpb.europa.eu/system/files/2026-07/edpb_guidelines_2020603_webscraping_v1_en_0.pdf) in July 2026. The consultation closed on October 30, 2026; check for a final version.

## robots.txt

[RFC 9309](https://www.rfc-editor.org/rfc/rfc9309) says that these rules are not a form of access authorization. Follow them anyway: they state what the operator wants, and ignoring them can count against you in a dispute. If the public interest is a reason to do otherwise, make that decision with an editor and a lawyer, and write it down.

## Working rules

- Read `robots.txt` and the terms before the first request, and save a dated copy.
- Identify yourself, and give a way to contact you.
- Stop when you receive a block or a legal demand, and tell your editor.
- Do not collect personal data because it is easy to collect.
- Do not sign in, or use somebody else's session, without approval.
- Say in the published method what you collected, when, and how.
