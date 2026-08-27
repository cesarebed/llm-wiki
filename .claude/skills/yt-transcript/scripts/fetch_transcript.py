#!/usr/bin/env python3
"""Fetch a YouTube video's captions (auto-generated or manual) plus basic metadata.

Usage:
  python3 fetch_transcript.py <url-or-video-id> [--lang it en] [--out /path/file.txt]

Writes the flattened transcript to --out (or stdout) and prints a JSON metadata
line (title, author, language, chars, out path) to stderr-safe stdout first.
Bootstraps youtube-transcript-api into ~/.cache/yt-summary-pylib on first run,
so it works without any global pip install.
"""
import argparse
import importlib
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

CACHE = Path.home() / ".cache" / "yt-summary-pylib"


def ensure_lib():
    if str(CACHE) not in sys.path:
        sys.path.insert(0, str(CACHE))
    try:
        import youtube_transcript_api  # noqa: F401
    except ImportError:
        CACHE.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--quiet",
             "--target", str(CACHE), "youtube-transcript-api"],
            check=True,
        )
        # the failed import above cached a negative result for this path
        importlib.invalidate_caches()


def parse_video_id(s: str) -> str:
    m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([A-Za-z0-9_-]{11})", s)
    if m:
        return m.group(1)
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", s):
        return s
    sys.exit(f"error: cannot parse a video id from: {s}")


def oembed_metadata(vid: str) -> dict:
    url = (
        "https://www.youtube.com/oembed?url="
        f"https://www.youtube.com/watch?v={vid}&format=json"
    )
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            d = json.load(r)
        return {"title": d.get("title"), "author": d.get("author_name")}
    except Exception:
        return {"title": None, "author": None}


def fetch_transcript(vid: str, langs: list) -> tuple:
    from youtube_transcript_api import YouTubeTranscriptApi

    try:  # v1.x API
        api = YouTubeTranscriptApi()
        try:
            tr = api.fetch(vid, languages=langs)
        except Exception:
            tr = next(iter(api.list(vid))).fetch()  # any available language
        lang = getattr(tr, "language_code", None)
        segs = [s.text for s in tr]
    except AttributeError:  # pre-1.0 API
        data = YouTubeTranscriptApi.get_transcript(vid, languages=langs)
        lang = langs[0] if langs else None
        segs = [d["text"] for d in data]

    text = " ".join(s.replace("\n", " ") for s in segs)
    return lang, re.sub(r"\s+", " ", text).strip()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video", help="YouTube URL or 11-char video id")
    p.add_argument("--lang", nargs="*", default=["it", "en"],
                   help="preferred caption languages, in order (default: it en)")
    p.add_argument("--out", help="write transcript here (default: stdout)")
    args = p.parse_args()

    ensure_lib()
    vid = parse_video_id(args.video)
    meta = oembed_metadata(vid)
    lang, text = fetch_transcript(vid, args.lang)

    meta.update({
        "video_id": vid,
        "url": f"https://www.youtube.com/watch?v={vid}",
        "language": lang,
        "chars": len(text),
        "out": args.out or "stdout",
    })
    print(json.dumps(meta, ensure_ascii=False))

    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8")
    else:
        print(text)


if __name__ == "__main__":
    main()
