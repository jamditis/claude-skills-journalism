---
name: free-apis-catalog
description: Curated free APIs with checked limits and license terms. Use when choosing a data source for news, records, weather, finance, social, or sports.
---

# Free APIs catalog (journalism-curated)

A short list of free APIs that work for journalism, research, and small projects, with the limits and terms that decide whether you can use them. All entries were checked on **December 29, 2026**. An entry marked **unconfirmed** could not be read on the provider's own page.

Open the provider's page again before you build on a limit. For a wider search, use the [public-apis/public-apis](https://github.com/public-apis/public-apis) list on GitHub. It has more than 1,000 entries and is still maintained, but nobody checks each entry's current terms.

## Closed or changed (check before you suggest one)

| API | Status | What to use instead |
|---|---|---|
| **Reddit API** | Public access is ending. No new requests since October 31, 2026. Apps that are not registered lose access from January 12, 2027, and the rest ends in March 2027. RSS feeds ended on November 13, 2026 ([report](https://techcrunch.com/2026/09/30/reddit-is-killing-rss-feeds-ending-public-api-access-because-of-ai-bots/)) | No equal replacement. Read by hand, and archive the posts you cite |
| **X API free tier** | Gone. Prepaid credits: $0.005 for each post read and $0.010 for each user read ([pricing](https://docs.x.com/x-api/getting-started/pricing)) | Bluesky or Mastodon for open social data |
| **Hugging Face free credit** | Free accounts no longer get a monthly credit. PRO accounts get $2 a month ([pricing](https://huggingface.co/docs/inference-providers/pricing)) | Run a small open model on your own computer |
| **Census API without a key** | Every data query now needs a free key ([guide](https://www.census.gov/data/developers/guidance/api-user-guide.Query_Limits.html)) | Request a key |
| **Polygon** | Renamed [Massive](https://massive.com/pricing) | Same service, new name |
| **IEX Cloud** | Retired on August 31, 2024. The iexcloud.org site now belongs to someone else | Tiingo, Massive, Alpha Vantage |
| **CrowdTangle** | Closed on August 14, 2024 | Meta Content Library, for researchers at a nonprofit institution |
| **ProPublica Congress API** | Retired. The [documentation repository](https://github.com/propublica/congress-api-docs) is archived | api.congress.gov |

## Curated list

### News monitoring

| API | Free access | Notes |
|---|---|---|
| [GDELT 2.0](https://gdeltproject.org/data.html) | Free, no key | World news data, new files every 15 minutes. The raw files are reliable. The DOC search API allows one request every 5 seconds and often returns 429. |
| [NewsAPI](https://newsapi.org/pricing) | 100 requests a day, 24-hour delay, 1 month back | Development only. The terms forbid any live use, internal tools included. |
| [GNews](https://gnews.io/pricing) | 100 requests a day, 10 articles each, 12-hour delay, 30 days back | Non-commercial. Article text is cut short. |
| [Mediastack](https://mediastack.com/pricing) | 100 requests a month, 30-minute delay | Non-commercial. Enough for a test only. |
| [NYT APIs](https://developer.nytimes.com/) | Free with a key, daily limit **unconfirmed** | Headlines, abstracts and links back to the 1800s. No full text. |

### Social platforms

| API | Free access | Notes |
|---|---|---|
| [Bluesky Jetstream](https://atproto.com/blog/jetstream) | Live stream of public posts, no key | Four public servers. Not a formal part of the protocol, so plan for a change. |
| [Bluesky API](https://bsky.network/docs/api-directory/) | Public profiles and posts, no key | On the check date, search without a key worked at `api.bsky.app` and returned 403 at `public.api.bsky.app`. |
| [Mastodon](https://docs.joinmastodon.org/api/rate-limits/) | 300 requests in 5 minutes by default | Each server sets its own rules. Some need a sign-in for the public timeline. |
| [Threads](https://developers.facebook.com/documentation/threads/overview) | Price **unconfirmed** | Search of public posts needs app approval from Meta. |
| [Meta Content Library](https://developers.facebook.com/docs/content-library-and-api/get-access) | Researchers at a nonprofit academic or research institution | A journalist usually needs a university partner. |
| [TikTok Research API](https://developers.tiktok.com/products/research-api/) | Approved researchers in listed countries | Academics in the US, EEA, UK, Canada and Switzerland, and some nonprofit groups in the EU and Brazil. |

### Government and public records (US)

| API | Free access | Notes |
|---|---|---|
| [api.data.gov](https://api.data.gov/docs/developer-manual/) | One key for 25 agencies, 1,000 requests an hour by default | Get this key first. |
| [Congress.gov](https://github.com/LibraryOfCongress/api.congress.gov) | api.data.gov key, 5,000 requests an hour | Bills, amendments, members, hearings and House votes. |
| [GovInfo](https://github.com/usgpo/api) | api.data.gov key, 36,000 requests an hour | Federal Register, court opinions, the Congressional Record. Has an MCP server in public preview. |
| [OpenFEC](https://api.open.fec.gov/developers/) | api.data.gov key, 1,000 requests an hour | Campaign finance. |
| [USAspending](https://api.usaspending.gov/docs/endpoints) | Free, no key | Federal contracts, grants and loans. |
| [SEC EDGAR](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | Free, no key, 10 requests a second | Company filings and financial data. The SEC asks for a User-Agent that identifies you. |
| [Nonprofit Explorer](https://projects.propublica.org/nonprofits/api) | Free, no key | Form 990 data from ProPublica. |
| [CourtListener](https://wiki.free.law/c/courtlistener/help/api/rest/v4/rest-api-v47) | Free account token, 125 requests a day | Court opinions and dockets. |
| [OpenFEMA](https://www.fema.gov/about/openfema/api) | Free, no key, 200 requests in 5 minutes | Disaster declarations, flood insurance claims, grants. |
| [Census](https://www.census.gov/data/developers.html) | Free key required, up to 50 variables in a query | A missing key can return an HTML page with status 200. Check the content type. |
| [BLS](https://www.bls.gov/developers/api_faqs.htm) | With a free key: 500 queries a day, 50 series each. Without: 25 and 25 | Jobs, wages, prices. |
| [BEA](https://apps.bea.gov/api/signup/) | Free key, 100 requests a minute | GDP and regional income. |
| [EPA Envirofacts](https://www.epa.gov/enviro/envirofacts-data-service-api) | Free, no key | Toxic releases, water systems, Superfund. Use the base `https://data.epa.gov/dmapservice/`. |
| [USGS earthquakes](https://earthquake.usgs.gov/fdsnws/event/1/) | Free, no key | Use the real-time GeoJSON feeds for an alert, and this API for history. |

### Weather and climate

| API | Free access | Notes |
|---|---|---|
| [National Weather Service](https://www.weather.gov/documentation/services-web-api) | Free, no key, User-Agent header required | US only. Forecasts, alerts, observations. |
| [Open-Meteo](https://open-meteo.com/en/terms) | 600 requests a minute, 10,000 a day, no key | World coverage, credit required. A site with ads or subscriptions counts as commercial and needs a paid plan. |
| [OpenWeather](https://openweathermap.org/price) | 60 requests a minute, 1 million a month | Commercial use is allowed with credit. History costs extra. |

### Financial and economic

| API | Free access | Notes |
|---|---|---|
| [FRED](https://fred.stlouisfed.org/docs/api/fred/) | Free key, 120 requests a minute | US economic data. The [terms](https://fred.stlouisfed.org/legal/terms/) limit free use to non-commercial work, and forbid stored copies and use with AI. For those uses, get the data from the source agency. |
| [CoinGecko](https://www.coingecko.com/en/api/pricing) | 100 requests a minute, 10,000 a month | Credit required. |
| [Massive](https://massive.com/pricing) (was Polygon) | 5 requests a minute, 2 years of history | Personal license. |
| [Tiingo](https://www.tiingo.com/) | 50 requests an hour, 1,000 a day | Internal use only. |
| [Alpha Vantage](https://www.alphavantage.co/support/) | 25 requests a day | Enough for a test only. |
| [Financial Modeling Prep](https://site.financialmodelingprep.com/pricing-plans) | Limits **unconfirmed** | Confirm the license for published work. |

### Archive

| API | Free access | Notes |
|---|---|---|
| [Wayback Machine](https://archive.org/help/wayback_api.php) | Free | Availability check, CDX index and Save Page Now. See the `web-archiving` skill for code and limits. |

### AI

| API | Free access | Notes |
|---|---|---|
| [Cohere](https://docs.cohere.com/docs/rate-limits) | Trial key, 1,000 calls a month | The trial key is not for production or commercial use. |

### Sports

| API | Free access | Notes |
|---|---|---|
| [TheSportsDB](https://www.thesportsdb.com/pricing) | Public test key, 30 requests a minute | Premium is $9 a month. |
| [football-data.org](https://www.football-data.org/pricing) | Free key, 12 competitions, 10 requests a minute | Scores are delayed on the free plan. |

## How to choose

Answer these questions from the provider's own pages before you suggest an API:

| Question | What to look for |
|-------|---------------|
| **May we use it for this?** | Newsrooms often count as commercial, even nonprofit ones and even for internal tools. Read the terms, not the pricing table. |
| **May we store and publish the data?** | Some free plans forbid a stored copy, a public chart, or use with AI. |
| **Is it fresh enough?** | Free news and market plans often have a delay of 15 minutes to 24 hours. |
| **What is the limit for our real volume?** | Multiply the number of items by the number of checks a day. |
| **Who can see the key?** | Keep it on a server. A key in a web page is public. |
| **What happens if it closes?** | Save the raw responses you are allowed to keep, and name a second source. |

If two sources hold the same facts, choose the agency that produced them.

## Project ideas

- **Federal money tracker:** USAspending grants for one county, with new awards sent to a channel each morning
- **Company watch:** SEC EDGAR filings for local employers, filtered by form type
- **Severe weather alerts:** National Weather Service alerts for your coverage area
- **Earthquake monitor:** USGS GeoJSON feed with a magnitude limit
- **Nonprofit lookup:** Nonprofit Explorer records for every group in a story
- **News volume chart:** GDELT raw files for one topic over time

When you suggest an API, give the user the link to its terms, the limit that will matter first, and the date you checked it.
