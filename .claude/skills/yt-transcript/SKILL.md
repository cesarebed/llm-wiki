---
name: yt-transcript
description: >
  Capture a YouTube video's transcript into raw/ as an immutable source for the
  wiki, WITHOUT ingesting it — the wiki engine processes it only when the user
  commands an ingest. Use whenever the user shares a YouTube link (or a downloaded
  caption/transcript .txt) in this repo and wants it saved/captured, e.g.
  "capture this video", "add this to raw", "transcript
  this", or any YouTube URL dropped with intent to store it for later.
---

# YouTube transcript → raw/ source

The job here is only **capture**:
turn a YouTube video into a well-formed source file in `raw/`. No summary, no
wiki pages — ingest happens later, on the user's command, following `CLAUDE.md`.

## 1. Get the transcript

Two possible inputs:

- **A transcript file** (e.g. a downloaded `[Italian (auto-generated)] ....txt`):
  just Read it. Ask for the video URL if it isn't derivable — the source file
  should carry a permanent link.
- **A YouTube URL or video id**: run the bundled script (no global install
  needed; caches its dependency in `~/.cache/yt-summary-pylib`):

  ```bash
  python3 .claude/skills/yt-transcript/scripts/fetch_transcript.py "<url>" --out <scratchpad>/transcript.txt
  ```

  It prints JSON metadata (title, author/channel, caption language, chars) and
  writes the flattened transcript. Preferred languages default to `it en`; it
  falls back to whatever captions exist. If it errors (no captions, blocked),
  say so and ask the user for a transcript file — never fabricate content from
  the title.

## 2. File it into raw/

YouTube transcripts arrive already structured, so they skip `inbox/` and go straight
into `raw/<topic>/` — pick the topic folder per `CLAUDE.md` (prefer existing ones).
Filename: `YYYY-MM-DD--<author-or-channel-slug>--<title-slug>.md` (kebab-case, today's
date = processing date). Format:

```markdown
---
type: raw-source
kind: youtube-transcript
title: "<original title>"
origin: YouTube URL shared in chat
author: "<channel/author>"
url: https://www.youtube.com/watch?v=<id>
processed: <today YYYY-MM-DD>
lang: <caption language code>
tags: [ai, ...]
---

<the transcript text, verbatim, as one flowing paragraph or lightly re-wrapped —
no edits, no cleanup of names, no summarizing>
```

The transcript body must stay verbatim (auto-caption errors included): `raw/` is
the source of truth and is immutable once written. Fixing mangled names and
fact-checking is ingest-time work, not capture-time work.

## 3. Log and report — then stop

- Append a `process` entry to `log.md`:
  `## [YYYY-MM-DD] process | <title> (YouTube)` with the raw path on the line
  below. Do **not** touch `index.md` or any `wiki/` page — the source is not in
  the wiki yet.
- Reply in chat with: title, channel, caption language, transcript length, the
  raw file as a clickable link, and a one-line reminder that it's pending
  ingest ("say 'ingest it' when you want it processed").

## Judgment calls

- If the user's message clearly asks for capture **and** ingest in one go
  ("save and ingest this video"), do the capture per this skill, then run the
  full ingest flow from `CLAUDE.md`.
- Multiple URLs in one message: capture them all, one raw file each, one log
  entry each.
- If a video was already captured (same video id in an existing raw file),
  don't duplicate it — point to the existing file.
- English-only rule applies to everything you write (frontmatter, log entry,
  chat can follow the user's language) — but the transcript body stays in its
  original language, verbatim.
