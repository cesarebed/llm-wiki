---
name: thesis
description: >
  Thesis-driven investigation for the wiki: take a specific claim, gather
  evidence FOR and AGAINST with anti-confirmation-bias balancing, import only
  claim-relevant sources into raw/, and file a verdict note with an evidence
  table. Use when the user states a claim to test — "thesis: <claim>",
  "is it true that ...", "test the claim that ..." — or asks
  whether the wiki's evidence supports a statement. NOT for open-ended topic
  exploration (that's the research skill).
---

# Thesis → balanced evidence → verdict

Adapted from nvk/llm-wiki's `/wiki:thesis`. The thesis is the bloat filter: sources
that don't bear on the claim's variables don't get imported. Everything downstream
follows `CLAUDE.md`.

## 0. Orient

Session start ritual from `CLAUDE.md`, then collect what the wiki ALREADY says about
the claim (it counts as evidence and must appear in the table).

## 1. Decompose the claim — and get an OK

State in chat:

- the claim, rephrased precisely (one sentence, falsifiable);
- its key variables and the mechanism it implies;
- 2–3 testable predictions;
- what would falsify it;
- the source budget: **default 6, hard cap 10 per run**.

Wait for the user's OK (skip only if their command already said to go).

## 2. Search — balanced by design

Parallel search subagents (read-only, no repo writes) with fixed roles:

- **supporting** — best evidence FOR the claim;
- **opposing** — best evidence AGAINST it, steelmanned;
- **mechanistic / meta** — reviews, meta-analyses, or mechanism checks that could cut
  either way.

Each returns candidates (URL, title, author, date, which side it bears on, quality
signal). **The thesis is the filter**: interesting-but-irrelevant sources are skipped,
and a high skip rate is a good sign. Keep the imported set balanced — never let one
side eat the whole budget while the other has credible candidates.

## 3. Import and ingest

Fetch and file the selected sources per `CLAUDE.md` (verbatim, frontmatter,
`origin: thesis run "<claim slug>"`, `sha256`; no link-following; cap respected).
Ingest them: source pages plus updates to touched concepts/entities, thresholds and
honest `confidence` applied.

## 4. Verdict note

File `wiki/notes/thesis-<claim-slug>.md`:

- frontmatter: `type: note`, taxonomy tags, `confidence` for the verdict itself, and
  `contested: true` when the verdict is mixed;
- the claim, decomposition, and falsification criteria;
- an **evidence table**: source (dual-link) | side (for/against/mixed) | strength
  (strong/moderate/weak) | one-line takeaway;
- **verdict**: `supported` / `partially supported` / `contradicted` /
  `insufficient evidence` / `mixed` — with a short justification;
- open questions and what evidence would change the verdict.

If the claim contradicts an existing wiki page, apply the contradiction rule from
`CLAUDE.md` (callout + `contradictions:` frontmatter on both).

## 5. Log, report — and the bias check

- Update `index.md`; update `overview.md` if the thesis touches its current thesis.
- ONE log entry: `## [YYYY-MM-DD] thesis | <claim>` with verdict, sources imported,
  pages touched.
- Report in chat: verdict first, then the evidence table, then caveats.
- **Anti-confirmation-bias**: if the imported evidence skewed one way, say so
  explicitly and OFFER a round 2 focused on the weaker side. Don't start it unasked.

## Guards (non-negotiable)

- Hard cap: 10 sources per run. Default: 6, balanced across sides.
- The claim's variables gate every import — no scope creep into general research.
- No link-following inside imported sources.
- Subagents search and report; only the main agent writes to the repo.
- Verdicts state uncertainty honestly; `insufficient evidence` is a valid outcome, not
  a failure.
