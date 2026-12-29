## Data acquisition

### Public data sources

**Federal data sources** (checked December 29, 2026)

Before you rely on a federal series, check three things: whether the agency still publishes it, whether the definition or question changed since January 2025, and whether an archived copy exists to compare. Save your own copy on the day that you use it.

*General:*
- **Data.gov**, Federal open data portal. Many datasets were removed between Feb 2025 and 2026; consult the [Harvard LIL Data.gov archive](https://lil.law.harvard.edu/blog/2025/02/06/announcing-data-gov-archive/) and the [Data Rescue Project](https://www.datarescueproject.org/) for preserved copies before assuming anything is still accessible.
- **Census Bureau** (census.gov), Demographics, economic data. The data API now needs a free key ([request one](https://api.census.gov/data/key_signup.html)). Many research pages were removed during the 2025 transition; the [End of Term Web Archive](https://eotarchive.org) holds snapshots.
- **BLS** (bls.gov), Employment, inflation, wages. October 2025 has permanent gaps: the household survey (unemployment rate) and the consumer price index were not collected because of the funding lapse. Payroll figures for October came out with November's. The CPI sample was also [reduced in 2025](https://www.bls.gov/cpi/notices/2026/data-collection-update.htm), so local and detailed indexes are less certain. See the [revised release dates](https://www.bls.gov/bls/2025-lapse-revised-release-dates.htm). Do not draw a line through a missing month.
- **BEA** (bea.gov), GDP, economic accounts.
- **FRED / Federal Reserve** (fred.stlouisfed.org), Financial and macroeconomic data. [Version 2 of the API](https://news.research.stlouisfed.org/2025/11/fred-launches-new-version-of-api/) returns all series in a release at once.
- **SEC EDGAR**, Corporate filings.

*Specific domains:*
- **EPA** (epa.gov/data), Environmental data. At least 80 climate pages were removed in December 2025, and the Climate Change Indicators pages are offline. Use the Wayback Machine or EPA's own [January 2021 snapshot](https://19january2021snapshot.epa.gov/). The [repeal of the endangerment finding](https://www.federalregister.gov/documents/2026/02/18/2026-03157/) for motor vehicles took effect April 20, 2026, and is being challenged in court.
- **FDA / openFDA** (open.fda.gov), Drug approvals, recalls, adverse events.
- **CDC WONDER**, Health statistics. Many datasets were removed from data.cdc.gov after Jan 2025, then partly restored under [*Doctors for America v. Office of Personnel Management*](https://clearinghouse.net/case/46029/), with changed terms in some of them. Compare column names and categories with an older copy. The volunteer project RestoredCDC keeps [dataset copies](https://data.restoredcdc.org/); its main site returned errors on the check date.
- **NHTSA FARS / vPIC APIs**, Vehicle safety data.
- **DOT**, Transportation statistics.
- **FEC**, Campaign finance; 2025-2026 cycle data live.
- **USASpending.gov**, Federal contracts and grants; API v2 operational.

*Court records:*
- **CourtListener / RECAP** (courtlistener.com), Free PACER alternative covering federal court filings; RECAP Search Alerts launched June 2025 ("Google Alerts for federal courts").
- **PACER**, Federal court filings; $0.10 per page through December 31, 2026, with no charge if you owe $30 or less in a quarter. [From January 1, 2027](https://pacer.uscourts.gov/announcements/2026/06/26/temporary-fee-increase-effective-jan-1-2027), $0.12 per page and $40.

*State and local:*
- State open data portals (search: "[state] open data")
- Tyler Data & Insights (formerly Socrata) hosts many city and state portals
- OpenStreetMap, municipal GIS portals
- State comptroller and auditor reports

*International:*
- **Eurostat**, **OECD**, **World Bank Open Data**, **UN Data**, major comparative datasets, mostly stable through 2026.

*Specialized:*
- **IRE and NICAR** (ire.org), data help and training for members. Ask whether the old NICAR data library still sells the dataset that you need; its former pages are gone.
- **IPUMS** (University of Minnesota), free with account; canonical for harmonized microdata.
- **ICPSR** (University of Michigan), social-science data archive.
- **ProPublica Data Store**, frozen; datasets only run through 2023.

*Federal-data preservation (use when source data has been removed):*
- [Data Rescue Project](https://www.datarescueproject.org), volunteer and library copies of federal data. Its [portal](https://portal.datarescueproject.org/) lists more than 13,000 datasets from 120 offices.
- [End of Term Web Archive](https://eotarchive.org), snapshot of federal sites at the 2024-2025 transition.
- Internet Archive Wayback Machine, useful for individual page-level recovery.

### Data request strategies

**Public records requests for datasets**

For request mechanics (templates, fee-waiver language, NJ OPRA, appeals, FOIA Improvement Act statutory citations), see the **foia-requests** skill. Data-specific guidance:

- Request databases, not just documents
- Ask for the data dictionary or schema
- Request in native format (CSV, SQL dump), not PDFs or scanned printouts
- Specify field-level needs and any computed columns you want included
- For active datasets, ask the cadence (daily, monthly, quarterly) and request standing access if your reporting will continue

**Building your own dataset**

- Scraping public information (respect robots.txt, ToS, and rate limits)
- Crowdsourcing from readers
- Systematic document review
- Surveys with documented methodology

**Commercial data sources for newsrooms**

- LexisNexis, LSEG (formerly Refinitiv), Bloomberg
- Industry-specific databases (often via library proxy through your institution)
