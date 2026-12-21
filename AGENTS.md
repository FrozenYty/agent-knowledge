# Knowledge workspace contract

This repository is a knowledge library first and a git checkout second. The artifact beats every
description of it, including this page, and **done means a check that can fail**, never a feeling.

## Start

1. Read `README.md`, this page, the [docs router](docs/README.md) and
   [architecture](docs/reference/architecture.md); [concepts](docs/reference/concepts.md) is the
   one-page vocabulary map and [quality model](docs/explanation/quality-model.md) explains the
   gate.
2. Run `python tools/tools.py check` before you change anything, so a pre-existing failure is not
   attributed to your work.
3. Read the owner README of the tool whose area you touch. `library` owns `library/` — entries,
   journal and generated catalog; `figures` will own `figures/` when that tool lands.
4. `.agents/skills/` holds method assets. Before writing, reviewing or changing the state of an
   entry, follow the [knowledge-lifecycle skill](.agents/skills/knowledge-lifecycle/SKILL.md) and
   its [chapter form](.agents/skills/knowledge-lifecycle/references/chapter.md),
   [quality bar](.agents/skills/knowledge-lifecycle/references/quality.md) and
   [review briefs](.agents/skills/knowledge-lifecycle/references/review.md). For a state matrix,
   use the [state-transition-matrix skill](.agents/skills/state-transition-matrix/SKILL.md). When
   delegating independent work to subagents, use the
   [subagent-workflow skill](.agents/skills/subagent-workflow/SKILL.md) for briefs, scopes,
   evidence and integration. A skill is self-contained; it never enables a tool or invents an
   entry type.
5. `update status` is an explicit read-only network query; `check` stays offline.

## Work

- The **library is the durable truth**. `library/entries/<KNW…>.md` holds authored knowledge
  entries; `library/journal/events.tsv` is the append-only editorial log; `library/catalog/` is a
  generated view. Read the catalog; regenerate it with `library index`; never hand-edit the
  catalog or the journal. `library/entries/` and `library/journal/` are instance-owned;
  `.agents/skills/`, tools, tests and docs are template-owned.
- A **knowledge entry** is the stored artifact; its reading form is a **chapter** — one complete
  textbook chapter, not a summary or a Q&A card. Title it with the concept after research; put
  colloquial phrasings, abbreviations and synonyms in `aliases`. Do not store a `question` field.
- **Entry fields.** Exactly six frontmatter fields: `id`, `title`, `summary`, `topics`, `aliases`
  and `updated_at`; the H1 equals `title`. No `status` or `state` field, no `kind`, `shape`,
  `level`, `sources`, `prereqs`, `next` or `reviewed` field. State lives only in the journal.
- **Create.** New entries get their ID only from the owning command:

  ```text
  python tools/tools.py library new --title "..." --summary "..." --topic ... [--alias ...]
  ```

  `--topic` may repeat and at least one is required; `--alias` is optional and may repeat. The
  command allocates a `KNW…` ID, creates `library/entries/<KNW…>.md`, regenerates the catalog and
  prints the ID. Never hand-write an ID or rename an entry file. With no journal row the entry is
  `drafted`.
- **Author.** Follow the chapter form: the fixed opening labels and the numbered H2 spine
  (sections 0–9 required, 10 optional); the exact headings and content expectations are in
  `chapter.md`. Write the body in Chinese with English technical terms where useful, as standard
  Markdown/GFM. Cite public authoritative sources inline at the claim with ordinary Markdown
  links; do not add a `sources` field or bibliography block. Do not rely on Obsidian-only syntax.
- **Edit.** After a body or metadata change, run `python tools/tools.py library touch <ID>` to set
  `updated_at` and regenerate the catalog; run `library index` after a direct edit as well. Keep
  entries flat under `library/entries/`: no topic folders. Topics and aliases are catalog inputs.
- **Quality gate.** Before verifying, pass mechanical readiness and complete the reviews named in
  `review.md`: a fresh-context **verifier** recomputes examples, answers, numeric checkpoints and
  figure data from the prompt and sources and checks source locators; a fresh-context **cold
  reader** reads using only the entry knowledge declared at the opening, tries checkpoints and
  exercises before answers, and reports blockers. Fix findings and recheck the changed parts.
  Then record the gate:

  ```text
  python tools/tools.py library verify <ID> --note "scope=...; verification=...; cold=...; findings=...; not_checked=...; evidence=..."
  ```

  `verify` runs strict chapter readiness, requires all five review fields in the note
  (`scope`, `verification`, `cold`, `findings`, `not_checked`; `evidence` optional), appends a
  `verify` event with the canonical body digest, moves the entry to `verified` and regenerates
  the catalog. It is allowed from `drafted` and `verified` (a self-transition). `verified` means
  the body at that digest passed the quality gate — not truth, not owner acceptance. There is no
  owner `accept` or `submit` command and no review queue. Do not verify an entry you have not
  reviewed; there is no score, only pass/fail findings and an honest `not_checked`.
- **Revise, retire, restore.** `python tools/tools.py library revise <ID> --reason "..."` reopens
  a `verified` entry as `drafted`; the old verification stays in the journal. Then edit, `touch`,
  review and `verify` again. To withdraw an entry, run
  `python tools/tools.py library retire <ID> --reason CODE --note "..."` with `CODE` one of
  `superseded`, `duplicate`, `obsolete`, `withdrawn`, `scope-change`; it works from `drafted` and
  `verified`, records the current body digest and keeps the entry for history. `library restore
  <ID>` returns a `retired` entry to `drafted`; verification is not restored. There is **no
  delete or purge command**: never delete an entry file or a journal row; use `retire`. There is
  no revision packet, revision token or mutable ledger.
- **State is the journal fold.** Current state is the last event for the ID (none means
  `drafted`); `library check` replays the full event sequence and reports invalid transitions.
  A verified body edited directly is `changed since verified`: run `library index`, then
  `library check` reports a note and the catalog marks the drift until a new `verify` (or
  `revise` then `verify`). `library new` is initialization, not an event. The protocol is
  `tools/library/protocol.toml`; the matrix is `tools/library/stm.md`.
- **Check behavior.** `python tools/tools.py check` is the aggregate gate and shows problems only.
  `python tools/tools.py library check` shows problems and notes: a drafted entry's chapter
  readiness gaps are notes that do not turn the aggregate gate red; the same gaps in a `verified`
  entry are problems. A stale catalog is a problem (run `library index`); verified drift is a note
  once the catalog is fresh. `library verify` runs strict readiness and writes no event on
  failure. Exit codes: 0 success; 1 check or verify readiness failure; 2 usage, I/O or unknown ID;
  3 a transition the current state refuses. Checks are read-only; never edit check or view output.
- **One catalog.** `library` owns `library/catalog/`: `index.md`, `contents.md`, `topics/*.md`,
  `terms.md` — four kinds of page in one projection, not four owners. Index and contents show all
  states; topics and terms list `verified` entries only. Generated views stay with their entries:
  deterministic output, generated marker, freshness check and view-owned order. There is no
  separate catalog tool or database.
- **Where a thing goes.** `library/entries/` — authored entries (instance-owned);
  `library/journal/` — append-only events (instance-owned); `library/catalog/` — generated views;
  `.agents/skills/` — one self-contained method per directory (template-owned, not areas or
  tools); `docs/` — design, reference, how-to, decisions; `tools/` — source only; `tests/` —
  behavior suite; `tmp/` — disposable `tmp scratch new` entries and `tmp/cache/<tool>/`. Do not
  write scratch, caches, probes or generated output at the repository root.
- **Template updates.** Template-owned: `tools/`, `tests/`, `docs/`, `.agents/skills/`,
  `.github/`, root policy (`README.md`, `AGENTS.md`, `LICENSE`, `.gitattributes`, `pytest.ini`,
  `VERSION`). Instance-owned: `config.toml`, `library/entries/`, `library/journal/`, `figures/`.
  Generated: `library/catalog/` (regenerate, never merge). Follow
  [apply a template update](docs/how-to/apply-template-update.md) for the merge and the v0.1
  migration: `library/<KNW…>.md` entries move to `library/entries/` with the same ID, relative
  links are updated, no journal rows are created (so they are `drafted`), and `figures/` is
  unaffected.
- **Code.** Read the owner README before adding or changing code in `tools/`. A tool owns its
  area, commands and checks and does not import another tool's internals. `library` is the only
  protocol-owning tool; the kernel has no generic state engine.

## Boundaries

- The repository root is authored only: `README.md`, `AGENTS.md`, `VERSION`, `config.toml`,
  `LICENSE` and the docs. No cache, probe, log or generated view belongs there.
- No Python package, console script or `pyproject.toml`; specialization edits the checkout.
- No generic state tool or state engine, no task/handoff/succession protocols and no session
  registry. `library` owns one fixed `knowledge-entry` protocol; git and the journal are the
  history.
- No owner acceptance, `submitted` state or review queue. No status fields in entries, no
  revision packets, revision tokens or mutable ledger. No delete or purge command: `retire` and
  `restore` keep history.
- No optional tools and no hand-maintained corpus index. The directory, the owner README, the
  generated catalog and the skills are the discovery surface.
- The chapter template and rubric live in the `knowledge-lifecycle` skill; docs describe the
  system and do not duplicate them. `tools/library/chapter.toml` is the machine floor.
- English is the language of code, docs, frontmatter keys, generated scaffolding and skills.
  Knowledge entry bodies are the reader's language (Chinese, with English technical terms where
  they are the concept). Standard Markdown only; do not rely on Obsidian-only syntax in stored
  content.
- Do not add a remote, write secrets, or commit and push without the owner's request.

## Finish

Always run:

```text
python tools/tools.py check
```

When code or tests changed, also run:

```text
python -B -m pytest
```

`python tools/tools.py library check` shows library notes as well as problems. `check` is the
structural gate over the current tree; `pytest` is the behavior gate for tools and their entry
contracts. Report in three parts: what changed, how it was verified, and what is left.

`update` reports and downloads snapshots; it never merges, applies, commits or edits knowledge.
To update, follow [apply a template update](docs/how-to/apply-template-update.md); the owner
decides whether to take a release that needs conflict resolution.
