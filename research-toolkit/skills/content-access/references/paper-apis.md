# APIs for finding open papers

Limits checked on December 29, 2026. Read each key from the environment or a secret store.

| Service | Size | Access |
|---------|------|--------|
| [Unpaywall](https://help.openalex.org/access/unpaywall/) | Open copies by DOI | Free. Needs your real email address as a parameter |
| [OpenAlex](https://help.openalex.org/) | About 300 million works | $1 of free use a day with a free key, $0.10 a day without one. A single record is free, and 1,000 searches cost $1 |
| [CORE](https://api.core.ac.uk/docs/v3) | More than 519 million papers | 100 tokens a day without a key, 1,000 with a free personal key |
| [Semantic Scholar](https://www.semanticscholar.org/product/api) | More than 214 million papers | All users without a key share one limit. A free key starts at 1 request a second |
| [Europe PMC](https://europepmc.org/RestfulWebService) | Life sciences, preprints | Free, no key |
| [DOAJ](https://doaj.org/api/v4/docs) | Open access journals and articles | Free to search, no key. Use v4 |

Your email address goes to Unpaywall in the request. Use a work address that you agree to share. It rejects a placeholder.

## Look up one DOI

Start with Unpaywall or OpenAlex. A failed request raises an error, so it cannot look like "no free copy".

```python
import os
from typing import Optional
from urllib.parse import quote

import requests

def clean_doi(doi: str) -> str:
    """Accept a bare DOI, a doi: prefix or a doi.org link."""
    doi = doi.strip()
    for prefix in ('https://doi.org/', 'http://doi.org/', 'https://dx.doi.org/', 'doi:'):
        if doi.lower().startswith(prefix):
            doi = doi[len(prefix):]
    if not doi.startswith('10.'):
        raise ValueError(f'Not a DOI: {doi!r}')
    return doi

def unpaywall(doi: str) -> Optional[dict]:
    """Return the best open copy, or None if Unpaywall knows of none."""
    response = requests.get(
        f"https://api.unpaywall.org/v2/{quote(clean_doi(doi), safe='/')}",
        params={'email': os.environ['UNPAYWALL_EMAIL']}, timeout=30)
    if response.status_code == 404:
        return None
    response.raise_for_status()
    best = response.json().get('best_oa_location')
    return best and {
        'url': best.get('url_for_pdf') or best.get('url'),
        'version': best.get('version'),    # publishedVersion, acceptedVersion, submittedVersion
        'host': best.get('host_type'),     # publisher or repository
        'license': best.get('license'),
    }

def openalex_headers() -> dict:
    key = os.environ.get('OPENALEX_API_KEY')
    return {'Authorization': f'Bearer {key}'} if key else {}

def openalex_work(doi: str) -> Optional[dict]:
    """Return the record for one DOI, with its open copy and retraction flag."""
    response = requests.get(
        f"https://api.openalex.org/works/doi:{quote(clean_doi(doi), safe='/')}",
        headers=openalex_headers(), timeout=30)
    if response.status_code == 404:
        return None
    response.raise_for_status()
    work = response.json()
    best = work.get('best_oa_location') or {}
    return {
        'title': work['title'],
        'year': work['publication_year'],
        'url': best.get('pdf_url') or best.get('landing_page_url'),
        'version': best.get('version'),
        'is_retracted': work.get('is_retracted'),
    }
```

`is_retracted` can lag behind the journal. Check the publisher's page for a finding that matters.

## Search by topic

```python
def search_openalex(query: str, limit: int = 25) -> list[dict]:
    """Search titles, abstracts and some full text. The maximum page size is 100."""
    response = requests.get('https://api.openalex.org/works',
                            params={'search': query, 'per-page': min(limit, 100)},
                            headers=openalex_headers(), timeout=30)
    response.raise_for_status()
    return [{'title': w['title'], 'doi': w['doi'], 'year': w['publication_year'],
             'oa_url': (w.get('open_access') or {}).get('oa_url')}
            for w in response.json()['results']]

def search_core(query: str, limit: int = 10) -> list[dict]:
    """Search CORE. Use doi:"10.1234/abc" as the query to look for one DOI."""
    key = os.environ.get('CORE_API_KEY')
    response = requests.get('https://api.core.ac.uk/v3/search/works',
                            params={'q': query, 'limit': limit},
                            headers={'Authorization': f'Bearer {key}'} if key else {},
                            timeout=60)
    response.raise_for_status()
    return [{'title': w.get('title'), 'doi': w.get('doi'),
             'year': w.get('yearPublished'), 'url': w.get('downloadUrl')}
            for w in response.json()['results']]

def search_semantic_scholar(query: str, limit: int = 10) -> list[dict]:
    key = os.environ.get('S2_API_KEY')
    response = requests.get('https://api.semanticscholar.org/graph/v1/paper/search',
                            params={'query': query, 'limit': limit,
                                    'fields': 'title,year,externalIds,openAccessPdf'},
                            headers={'x-api-key': key} if key else {}, timeout=30)
    response.raise_for_status()
    return [{'title': p['title'], 'year': p['year'],
             'doi': (p.get('externalIds') or {}).get('DOI'),
             'url': (p.get('openAccessPdf') or {}).get('url') or None}
            for p in response.json().get('data', [])]

def search_europe_pmc(query: str, limit: int = 10) -> list[dict]:
    """Search life science papers that have open full text."""
    response = requests.get('https://www.ebi.ac.uk/europepmc/webservices/rest/search',
                            params={'query': f'({query}) AND OPEN_ACCESS:y',
                                    'format': 'json', 'pageSize': limit}, timeout=30)
    response.raise_for_status()
    return [{'title': r.get('title'), 'doi': r.get('doi'), 'year': r.get('pubYear'),
             'url': f"https://europepmc.org/article/{r['source']}/{r['id']}"}
            for r in response.json()['resultList']['result']]
```

On a 429 response, wait and use a key. Do not start a second client to get around a limit. Save each result, so that you do not ask for the same DOI twice.

A search result is a lead. Open the paper, and confirm the title, the authors and the version before you cite it.
