# Capture code

Checked on December 29, 2026. Save the first two blocks as `multiarchiver.py`. They use `save_to_wayback` from the main skill file, saved as `wayback.py`.

## Perma.cc

Read the API key from a secret store. The key goes in the `Authorization` header, not in the URL.

```python
import os
import time
from typing import Optional

import requests

PERMA_API = 'https://api.perma.cc/v1'

def save_to_perma(url: str, folder_id: Optional[int] = None, wait: int = 180) -> str:
    """Create a Perma.cc link and wait until the capture is complete.

    Each link counts against your monthly quota.
    """
    headers = {'Authorization': f"ApiKey {os.environ['PERMA_API_KEY']}"}
    data = {'url': url}
    if folder_id is not None:
        data['folder'] = folder_id
    response = requests.post(f'{PERMA_API}/archives/', json=data,
                             headers=headers, timeout=60)
    response.raise_for_status()
    guid = response.json()['guid']

    # The link exists now, but the capture runs in the background and can fail.
    deadline = time.monotonic() + wait
    while time.monotonic() < deadline:
        time.sleep(5)
        response = requests.get(f'{PERMA_API}/capture_jobs/{guid}/',
                                headers=headers, timeout=30)
        response.raise_for_status()
        status = response.json()['status']
        if status == 'completed':
            return f'https://perma.cc/{guid}'
        if status not in ('pending', 'in_progress'):
            raise RuntimeError(f'Capture of {guid} ended with status {status}')
    raise TimeoutError(f'Capture of {guid} is still running. Check it again later.')
```

## Save to several services

```python
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Callable, Optional

from wayback import save_to_wayback

@dataclass
class ArchiveResult:
    service: str
    url: str
    archived_url: Optional[str] = None
    error: Optional[str] = None

    @property
    def success(self) -> bool:
        return self.archived_url is not None

class MultiArchiver:
    """Save one URL to each configured service at the same time."""

    def __init__(self, services: Optional[dict[str, Callable[[str], str]]] = None):
        if services is None:
            services = {}
            if os.environ.get('IA_ACCESS_KEY'):
                services['wayback'] = save_to_wayback
            if os.environ.get('PERMA_API_KEY'):
                services['perma'] = save_to_perma
        if not services:
            raise RuntimeError('No archive service is configured')
        self.services = services

    def _save(self, service: str, url: str) -> ArchiveResult:
        try:
            return ArchiveResult(service, url, self.services[service](url))
        except Exception as error:
            # One failed service must not stop the others.
            return ArchiveResult(service, url, error=type(error).__name__)

    def archive_url(self, url: str) -> list[ArchiveResult]:
        with ThreadPoolExecutor(max_workers=len(self.services)) as pool:
            return list(pool.map(lambda name: self._save(name, url), self.services))
```

Look at the failures as well as the successes. A result with no `archived_url` means that no finished copy is confirmed there.

## Evidence record

This code saves the exact bytes that the server sent, hashes them, and keeps a log. It does not run JavaScript, so also make a browser capture and a screenshot of a page that needs it. Hash those files with `add_file`.

```python
import hashlib
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

import requests

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

class EvidenceRecord:
    """A folder with the captured files and a JSON record about them."""

    def __init__(self, folder: Path, url: str, captured_by: str):
        folder.mkdir(parents=True)  # Fails if the folder exists, so nothing is replaced
        self.folder = folder
        self.data = {
            'url': url,
            'captured_by': captured_by,
            'started_utc': utc_now(),
            'tools': {'python': platform.python_version(),
                      'requests': requests.__version__},
            'files': [], 'archived_urls': [], 'custody_log': [],
        }

    def add_file(self, name: str, note: str):
        """Hash a file that is already in the folder."""
        content = (self.folder / name).read_bytes()
        self.data['files'].append({
            'name': name, 'bytes': len(content), 'note': note,
            'sha256': hashlib.sha256(content).hexdigest(), 'hashed_utc': utc_now(),
        })
        self._write()

    def log(self, person: str, action: str):
        self.data['custody_log'].append(
            {'time_utc': utc_now(), 'person': person, 'action': action})
        self._write()

    def _write(self):
        (self.folder / 'record.json').write_text(
            json.dumps(self.data, indent=2, ensure_ascii=False), encoding='utf-8')

    def changed_files(self) -> list[str]:
        """Return the files that no longer match their hash."""
        return [f['name'] for f in self.data['files']
                if hashlib.sha256((self.folder / f['name']).read_bytes()).hexdigest() != f['sha256']]

def capture_as_evidence(url: str, captured_by: str, folder: Path,
                        archiver: 'MultiArchiver | None' = None) -> EvidenceRecord:
    response = requests.get(url, timeout=60, headers={'User-Agent': 'research-archiver/1.0'})
    record = EvidenceRecord(folder, url, captured_by)
    record.data['response'] = {
        'final_url': response.url, 'status': response.status_code,
        'headers': {k: v for k, v in response.headers.items() if k.lower() != 'set-cookie'},
    }
    (folder / 'response.bin').write_bytes(response.content)
    record.add_file('response.bin', 'Response body as received, after decompression')
    if archiver:
        record.data['archived_urls'] = [
            {'service': r.service, 'url': r.archived_url, 'error': r.error}
            for r in archiver.archive_url(url)]
    record.log(captured_by, 'initial capture')
    return record
```

Send the SHA-256 value to a second person or system on the same day. A hash that sits only next to the file proves little, because one person could change both.
