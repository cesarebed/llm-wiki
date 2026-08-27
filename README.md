# llm-wiki

A **template for a personal, LLM-maintained wiki** — a "second brain" where an AI agent
(Claude Code, or any coding agent that reads `CLAUDE.md`-style instructions) does all the
knowledge bookkeeping: filing sources, writing summaries, cross-referencing pages,
flagging contradictions, and keeping everything current. You curate and ask questions;
the LLM maintains the wiki.

Based on [Andrej Karpathy's LLM Wiki pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f).

## Why not just RAG?

Most "chat with your documents" setups retrieve chunks from raw files at query time and
re-derive the answer from scratch, every time. Nothing accumulates. This template takes
the opposite approach: the LLM **compiles knowledge once** into a persistent wiki of
interlinked markdown files and then **keeps it current**. Cross-references are already
there. Contradictions are already flagged. Every source you add and every question you
ask makes the wiki richer.

The wiki is plain markdown in a git repo — browse it with [Obsidian](https://obsidian.md)
(graph view, backlinks), GitHub, or any editor. No database, no embeddings, no
infrastructure.

## How it works

```
inbox/  →  raw/  →  wiki/
 drop      process   ingest (on command)
```

Three layers, three steps:

1. **`inbox/` — the drop zone.** Throw in anything: articles, notes, PDFs-turned-text,
   half-formed thoughts. No naming, no structure required.
2. **`raw/` — the processed archive.** On "process the inbox", the agent reads each
   item, gives it a title, date, and tags, and files it verbatim under a topic folder
   (`raw/<topic>/YYYY-MM-DD--<origin>--<title>.md`) with YAML frontmatter and a sha256
   of the body. Files here are **immutable**: the source of truth, never edited. Links
   inside an item that carry real knowledge get fetched and filed too (one level deep,
   bounded — see guardrails).
3. **`wiki/` — the knowledge.** On "ingest", the agent writes a summary page for the
   source and updates every concept and entity page it touches, plus a living
   `overview.md`. Every wiki page links back to its raw source. A single ingest
   typically touches many pages — that's the compounding effect.

Two navigation files keep it usable as it grows: **`index.md`** (a catalog of every wiki
page with one-line summaries — the agent reads it before answering anything) and
**`log.md`** (an append-only, grep-able record of every operation).

The whole contract lives in **[`CLAUDE.md`](CLAUDE.md)** — the schema. It defines the
conventions (frontmatter, tag taxonomy, dual-link format, page thresholds) and the
operations. It's meant to co-evolve with you: change the rules, and the agent follows.

## Operations

| Operation | Trigger | What happens |
|---|---|---|
| **process** | "process the inbox" | inbox items → titled, tagged, hashed, filed into `raw/<topic>/`; relevant level-1 links imported too |
| **ingest** | "ingest it" | a raw source → summary page + updates across concept/entity pages, overview, index |
| **query** | any question | answers from the wiki with citations; three depths (quick / standard / deep); valuable answers get filed into `wiki/notes/` |
| **research** | "research \<topic\>" | plan (needs your OK) → parallel multi-angle web search → bounded import (default 5, cap 10 sources) → ingest → synthesis |
| **thesis** | "thesis: \<claim\>" | claim decomposed with falsification criteria → balanced FOR/AGAINST evidence → verdict note with evidence table |
| **lint** | "run a lint" | 11-point health check: broken links, orphans, index drift, contradictions, stale or oversized pages, tag audit, log rotation |

`research` and `thesis` ship as Claude Code skills in [`.claude/skills/`](.claude/skills/),
along with **yt-transcript** (drop a YouTube URL → captions fetched and filed into
`raw/`, ready for ingest — no API key needed).

## Guardrails (anti-bloat by design)

A knowledge base dies two ways: neglect or noise. The LLM solves neglect; the schema
fights noise:

- **Bounded link-following** — only links found directly in an inbox item are imported
  automatically (max ~5 per item); anything deeper requires explicit confirmation.
- **Source budgets** — research and thesis runs are hard-capped at 10 imported sources.
- **Page thresholds** — a page is created only for things appearing in 2+ sources or
  central to one; pages over ~200 lines get split; superseded pages get archived.
- **Tag taxonomy** — tags come from a fixed list in the schema; extending the list is a
  deliberate act, not a side effect.
- **Quality signals** — `confidence` and `contested` frontmatter keep single-source
  claims from silently hardening into fact; lint surfaces them.
- **Never invent** — every claim traces to a raw source or is marked as synthesis.
- **Session ritual** — the agent orients itself (schema, index, recent log) before
  every operation, so it never duplicates pages or repeats work.

## Quick start

1. Click **"Use this template"** on GitHub (or clone this repo) and open the folder in
   [Claude Code](https://claude.com/claude-code).
2. Tell the agent what your wiki is about — it will fill in the **Domain** section and
   tag taxonomy in `CLAUDE.md`.
3. Drop something into `inbox/` (or paste text, or share a URL / YouTube link) and say
   **"process the inbox"**.
4. Say **"ingest it"** and watch the first wiki pages appear.
5. Ask questions. Periodically say **"run a lint"**.
6. Optional: open the folder as an Obsidian vault — the graph view shows your knowledge
   network growing. `.obsidian/` is gitignored.

Works in any language: chat in whatever language you like; wiki content is written in
English by default (configurable in `CLAUDE.md`, rule 9).

## Repo layout

```
CLAUDE.md            # the schema — conventions + operations (the agent's contract)
index.md             # catalog of all wiki pages
log.md               # append-only operation log
inbox/               # drop zone (transient)
raw/                 # immutable processed sources, by topic
raw/assets/          # downloaded images
wiki/
  sources/           # one summary page per ingested source
  concepts/          # concept pages
  entities/          # people, orgs, tools, models
  notes/             # filed answers, comparisons, thesis verdicts
  overview.md        # living synthesis
.claude/skills/      # research, thesis, yt-transcript skills for Claude Code
```

## Credits

- [Andrej Karpathy](https://github.com/karpathy) — the
  [LLM Wiki idea file](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
  this template instantiates.
- [NousResearch hermes-agent](https://github.com/NousResearch/hermes-agent) — its
  llm-wiki skill inspired the session ritual, tag taxonomy, page thresholds, quality
  signals, sha256 drift detection, and the lint checklist.
- [nvk/llm-wiki](https://github.com/nvk/llm-wiki) — inspired dual-linking, query
  depths, and the research and thesis operations.

## License

[MIT](LICENSE)
