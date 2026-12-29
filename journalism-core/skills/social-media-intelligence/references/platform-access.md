# Platform access for journalists

Checked December 29, 2026. Read the platform's own page before you design a project; prices and eligibility change without notice.

| Platform | Access path | Limits that matter |
|----------|-------------|--------------------|
| X | [Pay-per-use API](https://docs.x.com/x-api/getting-started/pricing): $0.005 for each post read, $0.010 for each user read, 3 million post reads a month | The free research tier ended in 2023 and pay-per-use replaced the monthly tiers during 2026. X Pro needs a paid Premium plan. The [terms](https://x.com/en/tos) ban scraping and set damages of $15,000 for each million posts when more than one million are accessed in 24 hours. |
| Facebook, Instagram, Threads | [Meta Content Library and API](https://developers.facebook.com/docs/content-library-and-api/get-access) | Replaced CrowdTangle, which closed August 14, 2024. Applicants need an affiliation with an academic institution or a not-for-profit that has research as a core activity. A newsroom alone does not qualify; a university partner can. |
| Threads | [Threads API](https://developers.facebook.com/docs/threads/changelog) | Profile discovery covers public profiles with 100 or more followers since November 20, 2025. |
| TikTok | [Research API](https://developers.tiktok.com/products/research-api/) | Academic and nonprofit researchers only. |
| YouTube | [Data API v3](https://developers.google.com/youtube/v3/determine_quota_cost) | Since June 2026, `search.list` has its own limit of 100 calls a day. Most other methods share 10,000 units a day. Request video details by ID to save searches. |
| Reddit | [Reddit for Researchers](https://support.reddithelp.com/hc/en-us/articles/49381918834964) | Self-service API access is closed. New requests ended October 31, 2026, and the remaining public access ends in March 2027. The research program expects an accredited university, an ethics review, and a sponsor. |
| Reddit archives | Arctic Shift (monthly dumps) | A volunteer project that Reddit does not run. Check the legal position with your newsroom before use. Pushshift is for approved moderators. |
| Bluesky | [Jetstream](https://bsky.network/docs/jetstream/) | The live stream is public with no login. Version 2 adds historical replay, which needs authentication. |
| Mastodon | [Per-server API](https://docs.joinmastodon.org/methods/search/) | No complete search exists. Full-text search needs a login, covers only what that server knows, and many servers block unauthenticated access. |
| Telegram | Public previews at `t.me/s/<channel>`; the Telegram API | Public channels only. Telegram's [content terms](https://telegram.org/tos/content-licensing) ban scraping for AI use. Get legal advice before large collection. |

Paid monitoring vendors license data from several platforms. Before you buy, ask which platforms are covered today and whether you can publish findings and keep the raw data.

## European Union data access (DSA Article 40)

The Digital Services Act gives two routes to data from very large platforms. Both cover research into systemic risks in the EU. Applicants outside the EU can qualify.

- **Public data, Article 40(12).** Apply to the platform directly. No university affiliation is necessary. The Irish regulator's [FAQ](https://www.cnam.ie/app/uploads/2025/12/DSA-Article-40-Data-Access_-Frequently-Asked-Questions.pdf) says anyone can apply, including journalists, if they meet the conditions on independence, funding disclosure, and data security.
- **Non-public data, Article 40(4).** Available since October 29, 2025. The applicant needs a research organization, which can be a civil society group, and approval from a national Digital Services Coordinator. See the May 2026 [guidance](https://www.cnam.ie/app/uploads/2026/05/DSA-Article-40-4-11-Data-Access_Guidance_V2_-.pdf).

A story about local politics in another country does not fit either route. A story about an influence campaign that also targets EU users can.
