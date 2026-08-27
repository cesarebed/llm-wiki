---
name: research
description: >
  Multi-angle web research on a topic for the wiki: plan angles, search in
  parallel, import a bounded set of sources into raw/<topic>/, ingest them into
  the wiki, and synthesize. Use when the user says "research <topic>",
  "/research", "build up
  the wiki on <topic>", or asks to go deep on a subject the wiki doesn't cover
  yet. NOT for a single URL (that's process/ingest) or for testing a specific
  claim (that's the thesis skill).
---

# Research → bounded import → ingest

Adapted from nvk/llm-wiki's `/wiki:research`, resized for this repo: fewer agents,
hard source budgets, the user in the loop. Everything downstream follows `CLAUDE.md`
(orientation ritual, taxonomy, thresholds, dual-links, sha256, English-only).

## 0. Orient

Run the session start ritual from `CLAUDE.md`. Then check what the wiki already has on
the topic (index + grep): the research plan must target GAPS, not re-cover known ground.

## 1. Plan — and get an OK

Decompose the topic into 3–5 angles. Default palette (adapt to the topic):
**academic** (papers, studies), **technical** (docs, implementations), **applied**
(practitioner experience, case studies), **news** (recent developments), **contrarian**
(criticism, failure modes, skeptics).

Present in chat: the angles, what the wiki already covers, and the source budget —
**default 5 sources total, hard cap 10 per run**. Wait for the user's OK (skip the wait
only if their message already fixed topic + budget and said to go).

## 2. Search in parallel

One search subagent per angle (read-only: web search + fetch; no repo writes). Each
returns 2–4 candidates as: URL, title, author, date, 1-line relevance, quality signal
(primary source > reputable secondary > blog spam). Subagents return candidates — they
never write to the repo.

Dedupe across angles, rank by quality and gap-coverage, cut to the budget. If strong
candidates exceed the budget, import up to the budget and list the rest in chat for
the user to approve — never import past the cap on your own.

## 3. Import (process into raw/)

For each selected source, fetch the full content and file it per the process operation
in `CLAUDE.md`: `raw/<topic>/YYYY-MM-DD--<author>--<title-slug>.md`, verbatim body,
full frontmatter with `origin: research run "<topic>"` and `sha256`. Skip URLs already
in `raw/` with an unchanged hash. **Links inside imported sources are never followed**
in a research run — the budget is the whole ration; list worthwhile ones for later.

If a fetch fails or a source is paywalled, say so and move to the next candidate —
never substitute content from memory.

## 4. Ingest into the wiki

Run the ingest flow from `CLAUDE.md` for the imported sources (batch style: read all,
then one pass of page creation/updates). Respect page thresholds — a research run
should produce a handful of solid pages, not one page per source mention. Set
`confidence` honestly: single-source claims are `medium` at best.

## 5. Synthesize, log, report

- Update `overview.md` if the topic is a new thematic area.
- Update `index.md`.
- Append ONE log entry: `## [YYYY-MM-DD] research | <topic>` listing sources imported
  (with raw paths) and wiki pages created/updated. No separate process/ingest entries
  for the same run.
- Report in chat: what was learned (short synthesis with dual-link citations), what was
  filed, which candidates were left on the table, and 2–3 follow-up questions the
  research surfaced.

One round per command. If gaps remain, propose a follow-up round — don't start it.

## Guards (non-negotiable)

- Hard cap: 10 sources per run. Default: 5.
- No link-following inside imported sources.
- Subagents search and report; only the main agent writes to the repo.
- Plan requires an OK before any import (unless pre-authorized in the command).
