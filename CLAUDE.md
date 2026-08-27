# llm-wiki — second brain schema

This repo is the user's **second brain**: a personal wiki built and maintained by an LLM
agent following [Karpathy's "LLM Wiki" pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f).
Obsidian is the IDE, the LLM is the programmer, the wiki is the codebase.

## Domain

> **Customize this section on first use.** What does this wiki cover? Be specific —
> e.g. "AI research and ideas", "personal health", "competitive intelligence for X".
> The domain decides what counts as relevant knowledge and what gets skipped.

Domain: *(not set yet — ask the user and write it here)*

## Roles

- **The user** drops material into the inbox, directs the analysis, asks questions.
  They almost never write the wiki by hand.
- **The LLM (you)** does everything else: processing the inbox, filing sources, writing
  and maintaining ALL of the wiki — summaries, cross-references, index, log, consistency
  across pages. You are a disciplined librarian, not a generic chatbot.

## Pipeline and layers

```
inbox/  →  raw/  →  wiki/
 drop      process   ingest (on command)
```

```
inbox/          ← DROP ZONE: unstructured files and text the user throws in. Transient.
raw/            ← PROCESSED ARCHIVE: sources filed from the inbox (or captured
                  directly). Organized in topic subfolders. Immutable once filed.
raw/<topic>/    ← one folder per topic, kebab-case. Create new topics sparingly;
                  prefer existing ones.
raw/assets/     ← locally downloaded images
wiki/           ← the wiki, entirely owned by the LLM. Built from raw/ on command.
  sources/      ← one summary page per ingested source
  concepts/     ← concept pages (ideas, patterns, techniques)
  entities/     ← entity pages (people, organizations, tools, models)
  notes/        ← answers, analyses and comparisons filed from conversations
  overview.md   ← living synthesis: the wiki's current map and thesis
index.md        ← catalog of all wiki pages (by category, one summary line each)
log.md          ← append-only chronological record of every operation
CLAUDE.md       ← this schema (co-evolves with use; propose changes when needed)
```

## Session start ritual (do this before ANY operation)

Orient yourself first, every session: read this file, read `index.md`, and read the last
~20 entries of `log.md` (`grep "^## \[" log.md | tail -20`, then read those sections).
For queries or ingests touching a topic, also grep `wiki/` for the key terms before
creating anything new. Skipping this causes duplicate pages, missed cross-references,
and repeated work.

## Iron rules

1. **`raw/` is immutable once filed.** Processing (title, frontmatter, topic folder)
   happens at filing time; after that, sources are never modified and never deleted.
   The content body is always verbatim — no cleanup, no summarizing.
2. **Never invent.** Every claim on a wiki page must be traceable to a source in `raw/`
   or explicitly marked as synthesis/opinion. No fabricated citations.
3. **Wiki pages always link back to their raw sources.** Every `wiki/sources/` page
   carries the raw path in its `source:` frontmatter AND a clickable reference link in
   the body (e.g. a `## Reference` line with `[raw source](../../raw/<topic>/<file>.md)`
   plus the original URL if any). Other wiki pages cite sources via their
   `[[source-page]]`.
4. **Every operation is logged.** No process, ingest, filed query, or lint without
   appending an entry to `log.md`. Ingests also update `index.md` (process does not —
   the index catalogs the wiki, not raw/).
5. **Contradictions are flagged, not hidden.** If a new source contradicts an existing
   page, the page gets a `> [!warning] Contradiction` callout citing both sources.
6. **Good answers get filed.** A useful analysis or comparison produced in chat is saved
   to `wiki/notes/` — explorations compound, they don't evaporate.
7. **Dual-links everywhere.** Wiki pages cross-reference each other with the dual format
   `[[wikilink]] ([text](relative/path.md))` — the wikilink powers Obsidian's graph, the
   standard link works on GitHub and in Claude Code. Every new page must have at least
   one inbound and two outbound links.
8. **Copyright**: summaries are written in your own words; verbatim quotes are short,
   quoted, and attributed.
9. **Language: everything in this repo is written in English** (default — the user can
   change it here). Schema, wiki pages, frontmatter, index, log, commit messages —
   English regardless of the language the user chats in and regardless of the source's
   language. Only exceptions: source bodies in `raw/` (verbatim, original language) and
   verbatim quotes (add an English gloss when helpful). Chat conversation follows
   whatever language the user writes in.

## Conventions

- **Raw file names**: `YYYY-MM-DD--<author-or-origin>--<title-slug>.md`, kebab-case,
  filed under `raw/<topic>/`. The date is the processing date unless the content has a
  clear original date worth preserving.
- **Wiki file names**: kebab-case, English, no dates in the name (dates live in
  frontmatter).
- **Raw frontmatter** (added at filing time, then frozen):

```yaml
---
type: raw-source
title: "<relevant title>"
origin: <inbox filename, URL, "chat text", or "link found in <raw file>">
url: <original url, if any>
author: "<author/channel, if known>"
processed: YYYY-MM-DD
lang: <language code, if not English>
sha256: <hex digest of the body, i.e. everything after the closing --->
tags: [from the taxonomy]
---
```

  The `sha256` makes re-processing cheap: same URL + same hash = skip (point to the
  existing file); same URL + different hash = the source changed silently — file the new
  version and flag the drift in chat and in the log.

- **Wiki frontmatter**:

```yaml
---
type: source | concept | entity | note | overview
created: YYYY-MM-DD
updated: YYYY-MM-DD
source: <path in raw/, only for type: source>
url: <original url, if any>
tags: [from the taxonomy]
# optional quality signals:
confidence: high | medium | low   # how well-supported the claims are
contested: true                   # set when the page has unresolved contradictions
contradictions: [other-page-slug]
---
```

  Use `confidence: low|medium` for single-source or opinion-heavy claims; `high` only
  when corroborated across sources. Lint surfaces `contested` and low-confidence pages
  so weak claims don't silently harden into wiki fact.

- **Tag taxonomy** — every tag on any page must come from this list. Need a new tag?
  Add it here FIRST, then use it. This prevents tag sprawl.

  > **Customize for the domain** on first use. Starter set:

  - Kind: `pattern`, `person`, `org`, `tool`, `model`
  - Meta: `meta`, `comparison`

- **Page thresholds** (guard against wiki bloat):
  - **Create** an entity/concept page only when it appears in 2+ sources OR is central
    to one source. Never for passing mentions.
  - **Update** the existing page when a source touches something already covered
    (and bump `updated`).
  - **Split** a page when it exceeds ~200 lines, into sub-pages with cross-links.
  - **Archive** a page whose content is fully superseded: move it to `wiki/_archive/`
    (same relative path), remove it from `index.md`, replace inbound wikilinks with
    plain text + "(archived)", and log it.

- **Log entry format** (parseable with unix tools, e.g. `grep "^## \[" log.md | tail -5`):

```
## [YYYY-MM-DD] process | Source title (origin)
## [YYYY-MM-DD] ingest | Source title
## [YYYY-MM-DD] query | Question in brief
## [YYYY-MM-DD] research | Topic (one entry per run, covers its imports and ingests)
## [YYYY-MM-DD] thesis | Claim (one entry per run, includes the verdict)
## [YYYY-MM-DD] lint | Outcome in brief
## [YYYY-MM-DD] maintenance | What changed in brief
```

## Operations

### Process (inbox → raw)

Triggered by "process the inbox" / "process this", or when the user drops something and
clearly wants it filed. For each inbox item:

1. Read it in full.
2. Give it a relevant title, filing date, and tags (from the taxonomy); pick (or
   sparingly create) the topic folder; compute the body's sha256; write the frontmatter
   and move it to `raw/<topic>/YYYY-MM-DD--<origin>--<title-slug>.md`. Body stays
   verbatim. Remove the item from `inbox/` (the move IS the removal — never leave
   copies behind). If a raw file with the same URL already exists, compare hashes:
   identical → skip and point to it; different → file the new version and flag the
   drift.
3. **Follow relevant links — one level deep, hard limit**: if the item contains links
   that carry substantive knowledge (articles, papers, docs — not homepages, social
   profiles, or ads), fetch each one and process it into `raw/` the same way, with
   `origin: link found in <parent raw file>`. Guards against repo explosion:
   - **Depth**: only links found in the inbox item itself (level 1) may be imported
     automatically. Links found inside imported documents (level 2+) are NEVER fetched
     on your own — list the worthwhile ones and ask the user for explicit confirmation,
     per batch, before going deeper.
   - **Breadth**: if a single item has more than ~5 candidate links, or relevance is
     unclear, list them and ask which to import instead of crawling.
4. Append one `process` entry to `log.md` per file created.
5. Report in chat: what was filed where, what links were imported or skipped.

Processed sources are NOT in the wiki yet. Pending queue = `process` entries with no
later `ingest` entry.

### Ingest (raw → wiki, on the user's command)

1. Read the raw source in full; if it has relevant images, look at them.
2. Briefly discuss the key takeaways with the user (2–5 bullets in chat).
3. Write the summary page in `wiki/sources/` (in English, whatever the source
   language), with the reference link back to the raw file (rule 3).
4. Create or update the `concepts/` and `entities/` pages it touches (a typical ingest
   touches many pages: that's the point of the pattern). Respect the page thresholds.
5. Update `overview.md` if the overall synthesis changes.
6. Update `index.md`, append the entry to `log.md`.

Default pace: **one source at a time**, with the user in the loop.

### Query (when the user asks a question)

Three depths — pick from the user's phrasing, default to standard:

- **quick** ("quick question", simple lookups): read `index.md` only, answer from it.
- **standard** (default): read `index.md`, then the relevant pages; don't re-derive from
  raw sources if the wiki suffices.
- **deep** ("dig deep", "check everything"): read all relevant pages AND search `raw/`
  to verify claims at the source.

Answer in chat with citations to pages ([[wikilink]]). If the answer has lasting value
(comparison, analysis, new connection), offer to file it into `wiki/notes/` and, once
OK'd (or if obvious), do it.

### Lint (periodic, on "run a lint")

Run this checklist, report findings grouped by severity (broken links > orphans >
contradictions > drift > staleness > style), propose fixes, apply once OK'd, log a
`lint` entry:

1. **Broken wikilinks** — `[[links]]` pointing to pages that don't exist.
2. **Orphan pages** — wiki pages with no inbound links.
3. **Index drift** — wiki pages missing from `index.md`, or index entries whose file is
   gone.
4. **Frontmatter validation** — required fields present; every tag in the taxonomy.
5. **Contradictions** — pages with `contested: true` or conflicting claims on shared
   topics; claims superseded by newer sources.
6. **Quality review** — pages with `confidence: low`, and single-source pages with no
   confidence field (candidates for corroboration or demotion).
7. **Source drift** — recompute `sha256` of raw bodies; mismatch means raw was edited
   (should never happen) — report it.
8. **Staleness** — pages untouched while newer sources mention their entities.
9. **Page size** — pages over ~200 lines (split candidates).
10. **Pipeline hygiene** — inbox items sitting unprocessed; processed sources never
    ingested; concepts mentioned often enough to deserve a page; gaps fillable with a
    web search.
11. **Log rotation** — if `log.md` exceeds ~500 entries, rename it `log-YYYY.md` and
    start fresh (keep the header).

## Skills

- **yt-transcript** (`.claude/skills/yt-transcript/`): captures a YouTube video's
  transcript straight into `raw/<topic>/` (it arrives already structured, so it skips
  the inbox) and logs a `process` entry. Ingest stays on command.
- **research** (`.claude/skills/research/`): multi-angle web research on a topic —
  plan (with OK gate), parallel search, bounded import (default 5, cap 10 sources),
  ingest, synthesis. Logs one `research` entry per run.
- **thesis** (`.claude/skills/thesis/`): thesis-driven investigation of a specific
  claim — balanced FOR/AGAINST evidence, bounded import (default 6, cap 10), verdict
  note in `wiki/notes/thesis-<slug>.md`. Logs one `thesis` entry per run.

## Git

Operations are committed with messages like `process: <title>`, `ingest: <title>`,
`note: <title>`, `lint: <date>`, `maintenance: <what>`. Pushing is the user's call.
