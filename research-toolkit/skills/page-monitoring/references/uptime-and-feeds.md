# Uptime, feeds and social accounts

Checked on December 29, 2026. The samples use `require_secret` from `secure_config.py` in the main skill file.

## UptimeRobot API integration

This client uses API v3. The older v2 API still answers but gets no updates ([legacy notice](https://uptimerobot.com/api/legacy/)). The free plan allows 10 API requests a minute. Use a read-only key for reports, and a main key only to create, pause or start a monitor.

```python
from urllib.parse import urljoin

import requests

from secure_config import require_secret

class UptimeRobotClient:
    """Client for https://api.uptimerobot.com/v3"""

    BASE = 'https://api.uptimerobot.com/v3/'

    def __init__(self, api_key: str):
        self.session = requests.Session()
        self.session.headers['Authorization'] = f'Bearer {api_key}'

    def _request(self, method: str, path: str, **kwargs):
        url = urljoin(self.BASE, path)
        if not url.startswith(self.BASE):
            raise ValueError('Refusing to send the key to another address')
        response = self.session.request(method, url, timeout=30,
                                        allow_redirects=False, **kwargs)
        response.raise_for_status()
        return response.json() if response.content else {}

    def get_monitors(self) -> list[dict]:
        """Get all monitors, page by page."""
        monitors, path = [], 'monitors'
        while path:
            page = self._request('GET', path)
            monitors += page['data']
            path = page.get('nextLink')
        return monitors

    def create_monitor(self, name: str, url: str, interval: int = 300) -> dict:
        """Create an HTTP monitor. The free plan needs an interval of 300 or more."""
        return self._request('POST', 'monitors', json={
            'type': 'HTTP', 'friendlyName': name, 'url': url,
            'interval': interval, 'timeout': 30,
        })

    def get_uptime(self, monitor_id: int, start: str, end: str) -> dict:
        """Get uptime between two ISO 8601 times."""
        return self._request('GET', f'monitors/{int(monitor_id)}/stats/uptime',
                             params={'from': start, 'to': end})

    def pause_monitor(self, monitor_id: int) -> dict:
        return self._request('POST', f'monitors/{int(monitor_id)}/pause', json={})

    def start_monitor(self, monitor_id: int) -> dict:
        return self._request('POST', f'monitors/{int(monitor_id)}/start', json={})

if __name__ == '__main__':
    client = UptimeRobotClient(require_secret('UPTIMEROBOT_API_KEY'))
    for monitor in client.get_monitors():
        print(monitor['friendlyName'], monitor['status'])
```

An HTTP monitor shows that the server answers. It does not show that the content is correct, so a page replaced with "This page was removed" can still count as up.

## RSS feed generation

First look for a feed that already exists. Search the page source for `application/rss+xml` or `application/atom+xml`, then try `/feed` and `/rss`.

### Generate RSS from pages without feeds

```python
# pip install requests beautifulsoup4 feedgen
from typing import Optional
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup
from feedgen.feed import FeedGenerator

def build_feed(page_url: str, title: str, item_selector: str, link_selector: str,
               description_selector: Optional[str] = None) -> FeedGenerator:
    """Make a feed from the items on one page. Selectors are relative to the item."""
    response = requests.get(page_url, timeout=30, headers={'User-Agent': 'FeedBuilder/1.0'})
    response.raise_for_status()
    items = BeautifulSoup(response.content, 'html.parser').select(item_selector)
    if not items:
        raise LookupError('No items found. Check item_selector.')

    feed = FeedGenerator()
    feed.id(page_url)
    feed.title(title)
    feed.link(href=page_url)
    feed.description(f'Unofficial feed for {title}')

    for item in items[:20]:
        link = item.select_one(link_selector)
        if not link or not link.get('href'):
            continue
        href = urljoin(page_url, link['href'])
        if urlsplit(href).scheme not in ('http', 'https'):
            continue
        entry = feed.add_entry(order='append')
        entry.id(href)  # A stable ID stops a reader from showing an item twice
        entry.title(link.get_text(strip=True) or href)
        entry.link(href=href)
        summary = item.select_one(description_selector) if description_selector else None
        if summary:
            entry.description(summary.get_text(strip=True))
        # Do not invent a date. Set entry.published() only if the page shows one.
    return feed

if __name__ == '__main__':
    feed = build_feed('https://example.com/news', 'Example news',
                      item_selector='.news-item', link_selector='h2 a',
                      description_selector='.summary')
    feed.rss_file('example_feed.xml')
```

### Using RSS-Bridge (self-hosted)

```bash
# Listen on this computer only. Do not open the port to the internet.
docker run -d --name rss-bridge -p 127.0.0.1:3000:80 rssbridge/rss-bridge
```

Open http://localhost:3000, choose a bridge and copy the feed URL. A bridge can stop working when the site changes. Check the list for a current bridge before you depend on one.

## Social media accounts

Platform access changed a lot in 2025 and 2026. Check the terms and the cost before you build a monitor.

| Platform | Current route |
|----------|---------------|
| Bluesky | Public posts through the AT Protocol API or the Jetstream stream, with no key |
| Mastodon | Add `.rss` to a public profile URL, or use the instance API |
| YouTube | RSS feed for each channel: `https://www.youtube.com/feeds/videos.xml?channel_id=...` |
| X | Paid API with prepaid credits: $0.005 for each post read ([pricing](https://docs.x.com/x-api/getting-started/pricing)). Set a result limit and a spending limit first |
| Reddit | RSS feeds ended in November 2026, and public API access ends by March 2027 |

Older guides use `twarc`, `snscrape` or Nitter for X. The twarc maintainers [no longer support it](https://github.com/DocNow/twarc), the main Nitter repository is archived, and snscrape has had no update since 2023. Do not build a new monitor on them.

For one important post, save it at once with the `web-archiving` skill. A monitor often finds a deletion too late to save the original.
