# Private and browser-based capture

Checked on December 29, 2026.

## Choose a tool

| Need | Tool |
|------|------|
| One page with video, scroll or a login | ArchiveWeb.page browser extension. It records while you browse |
| A full site or many pages | Browsertrix, hosted or self-hosted |
| A private library of links | ArchiveBox |
| A simple static page from the command line | `wget` with WARC output |

Open WARC and WACZ files at [replayweb.page](https://replayweb.page/). It reads the file in your browser and does not upload it.

A signed-in capture can store cookies and account data. Use a separate account, and do not share the file before you check it.

## wget

```bash
wget --page-requisites --span-hosts --warc-file=page-2026-01-15 \
  --directory-prefix=page-files --wait=1 'https://example.com/article'
```

This command writes `page-2026-01-15.warc.gz`. It does not run JavaScript.

## ArchiveBox setup

These commands match ArchiveBox 0.9.77.

```bash
mkdir -p ~/web-archives && cd ~/web-archives
curl -fsSL 'https://docker-compose.archivebox.io' > docker-compose.yml
less docker-compose.yml              # Read it before you run it
docker compose run archivebox init --install
docker compose up -d                 # Web interface at http://localhost:5797

# Add one URL
docker compose exec archivebox archivebox add 'https://example.com/article'

# Add a list, one URL on each line
docker compose exec -T archivebox archivebox add < urls.txt

# Capture a feed and its links every day
docker compose exec archivebox archivebox schedule --every=daily --depth=1 'https://example.com/feed.rss'

# Search the archive
docker compose exec archivebox archivebox search 'budget hearing'
```

The Python package needs Python 3.13 or later: `pip install archivebox`, then `archivebox install` to get the browser and the other tools.

Two settings matter:

- **Archive.org submission.** The default file has `ARCHIVEDOTORG_ENABLED=True`, which also sends each URL to the Wayback Machine. Set it to `False` before the first run if the list must stay private.
- **Network access.** Keep the web interface on your own computer or behind a login. Archived pages can contain hostile scripts.
