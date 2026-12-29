# Social platforms

These tools read public pages that the platforms change often. Check that the platform's terms and your newsroom's policy allow the work, and expect a tool to break. Update it before you debug it.

## Official research access

Check this route first, but do not promise it to a journalist:

- **TikTok Research Tools:** open to academic institutions in listed countries and, under limits, to some nonprofit research organizations. See [who can apply](https://developers.tiktok.com/products/research-api/).
- **Meta Content Library:** open to approved researchers at academic and nonprofit institutions. See [how to apply](https://transparency.meta.com/researchtools/meta-content-library/).

A newsroom often does not qualify by itself. A university partner may.

## Video metadata, captions, and files (yt-dlp)

YouTube extraction needs a JavaScript runtime as well as the package. Deno is the one that yt-dlp enables by default. Joining separate video and audio streams needs `ffmpeg`.

```bash
python -m pip install --upgrade "yt-dlp[default]"
```

```python
from pathlib import Path
import yt_dlp

FIELDS = ('id', 'title', 'description', 'duration', 'upload_date', 'view_count', 'channel', 'webpage_url')


def video_metadata(url: str) -> dict:
    with yt_dlp.YoutubeDL({'quiet': True, 'skip_download': True}) as ydl:
        info = ydl.extract_info(url, download=False)
    return {field: info.get(field) for field in FIELDS}


def download(url: str, output_dir: Path, audio_only: bool = False) -> Path:
    options = {
        'quiet': True,
        'outtmpl': str(output_dir / '%(extractor)s-%(id)s.%(ext)s'),
        'noplaylist': True,
    }
    if audio_only:
        options |= {'format': 'bestaudio/best',
                    'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3'}]}
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)
    return Path(info['requested_downloads'][0]['filepath'])


def captions(url: str, output_dir: Path, language: str = 'en') -> Path | None:
    """Save WebVTT captions; a manual track wins over an automatic one."""
    options = {
        'quiet': True,
        'skip_download': True,
        'noplaylist': True,
        'writesubtitles': True,
        'writeautomaticsub': True,
        'subtitleslangs': [language],
        'subtitlesformat': 'vtt',
        'outtmpl': str(output_dir / '%(extractor)s-%(id)s.%(ext)s'),
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)
    track = (info.get('requested_subtitles') or {}).get(language)
    return Path(track['filepath']) if track and track.get('filepath') else None


def profile_videos(profile_url: str, limit: int = 50) -> list[dict]:
    """List a channel or profile, such as https://www.tiktok.com/@name, without downloads."""
    with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True, 'playlistend': limit}) as ydl:
        info = ydl.extract_info(profile_url, download=False)
    return [{key: entry.get(key) for key in ('id', 'title', 'url', 'timestamp', 'view_count')}
            for entry in info.get('entries', [])]
```

If YouTube answers "Sign in to confirm you're not a bot", stop. It does this often for cloud servers and shared networks. Do not pass browser cookies to get past it without approval.

Check automatic captions against the audio before you quote them.

## Instagram (instaloader)

Instagram often refuses requests without a sign-in. Treat that as a stop signal. A signed-in session can break the terms, put the account at risk, and link your reporting to a person.

```python
from itertools import islice
from pathlib import Path
import instaloader


def instagram_loader(username: str | None = None, session_file: Path | None = None,
                     allow_authenticated_session: bool = False) -> instaloader.Instaloader:
    loader = instaloader.Instaloader(download_comments=False, compress_json=False)
    if session_file:
        if not allow_authenticated_session:
            raise ValueError('A session needs explicit user approval and documented authorization')
        if not username:
            raise ValueError('A username is required for a session file')
        loader.load_session_from_file(username, str(session_file))
    return loader


def profile_posts(loader: instaloader.Instaloader, username: str, limit: int = 50) -> list[dict]:
    profile = instaloader.Profile.from_username(loader.context, username)
    return [{
        'url': f'https://www.instagram.com/p/{post.shortcode}/',
        'caption': post.caption,
        'timestamp': post.date_utc.isoformat(),
        'likes': post.likes,
        'comments': post.comments,
        'is_video': post.is_video,
    } for post in islice(profile.get_posts(), limit)]
```

## Use what you collect with care

A public post can still harm a private person when you collect, combine, or republish it. Keep only the fields that you need, protect the file, and decide when to delete it. For verification, use the `source-verification` skill.
