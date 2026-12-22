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
   journal and generated catalog; `figures` owns `figures/` — one generated package per live
   entry, with its generator, PNG/SVG pairs and optional `.drawio` sources. The figure commands and
   `FIG-*` rules are in [tools/figures/README.md](tools/figures/README.md).
4. `.agents/skills/` holds four method assets. Before writing, reviewing or changing the state
   of an entry, follow the [text-workflow skill](.agents/skills/text-workflow/SKILL.md) and its
   [chapter form](.agents/skills/text-workflow/references/chapter.md),
   [quality bar](.agents/skills/text-workflow/references/quality.md) and
   [review briefs](.agents/skills/text-workflow/references/review.md). Before designing, building,
   rebuilding or visually reviewing a figure, follow the
   [figure-workflow skill](.agents/skills/figure-workflow/SKILL.md) and its
   [figure design](.agents/skills/figure-workflow/references/figure.md),
   [style](.agents/skills/figure-workflow/references/style.md),
   [engines](.agents/skills/figure-workflow/references/engines.md) and
   [review](.agents/skills/figure-workflow/references/review.md) references. Every chapter needs
   at least one generated figure; the two methods meet at the chapter's one
   `library verify --note`. For a state matrix, use the
   [state-transition-matrix skill](.agents/skills/state-transition-matrix/SKILL.md). When
   delegating independent work to subagents, use the
   [subagent-workflow skill](.agents/skills/subagent-workflow/SKILL.md) for briefs, scopes,
   evidence and integration. Each skill is self-contained as a method package; the two chapter
   skills intentionally cross-reference at their shared chapter/verify seam. A skill never enables
   a tool or invents an entry type.
5. `update status` is an explicit read-only network query; `check` stays offline.

## Work

- The **library is the durable truth**. `library/entries/<KNW…>.md` holds authored knowledge
  entries; `library/journal/events.tsv` is the append-only editorial log; `library/catalog/` is a
  generated view. Read the catalog; regenerate it with `library index`; never hand-edit the
  catalog or the journal. `library/entries/` and `library/journal/` are instance-owned;
  `figures/` packages are instance-owned too; `.agents/skills/`, tools, tests and docs are
  template-owned.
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
  `drafted`. `library new` creates no figure package; after the entry exists, use
  `python tools/tools.py figures new <KNW…>` to scaffold one.
- **Author.** Follow the chapter form: the fixed opening labels and the numbered H2 spine
  (sections 0–9 required, 10 optional); the exact headings and content expectations are in
  `chapter.md`. Write the body in Chinese with English technical terms where useful, as standard
  Markdown/GFM. Cite public authoritative sources inline at the claim with ordinary Markdown
  links; do not add a `sources` field or bibliography block. Do not rely on Obsidian-only syntax.
- **Figure.** Every chapter carries at least one generated figure: `tools/library/chapter.toml`
  declares `[figures] minimum = 1`, and tables or prose do not replace it. A package is one flat
  `figures/<KNW…>/` per live entry, holding `figures.py`, `<stem>.png`, `<stem>.svg` and optional
  `<stem>.drawio`; every stem has a PNG/SVG pair, a `.drawio` has matching exports, and stems are
  lowercase-hyphenated and semantic. `figures new <KNW…>` scaffolds `figures.py` for a live entry
  and never builds a placeholder; edit that copy, never `tools/figures/figure_template.py`.
  `python tools/tools.py figures build [<KNW…>]` runs the generator(s) from the repository root
  and writes PNG/SVG; it needs local matplotlib/numpy, and the draw.io CLI only for `.drawio`
  sources. `python tools/tools.py figures check` is static and read-only, runs inside the
  aggregate `check`, and needs no engine; `figures list` is a read convenience. The draw.io CLI
  is located through `[tools.figures].drawio` in the instance `config.toml`, then `DRAWIO_EXE`,
  then `drawio`/`draw.io` on `PATH`; never hard-code a machine path in a generator, package or
  template. Choose the engine by the figure's job — matplotlib for data plots, formula-driven
  geometry and simple annotated schematics; draw.io + ELK for layered structures; draw.io with
  `layout=None` or formula-driven matplotlib for geometry-critical figures — and follow the shared
  semantic style. Matplotlib gets it from `tools/figures/figure_style.py` (`style.ROLES`,
  `style.apply()`, `style.require_cjk()` for Chinese labels, `style.save(...)`); draw.io sources
  must author the same role palette, ink, type and CJK family explicitly, while
  `drawio.export(..., layout=...)` only runs layout and exports. Derive plotted or encoded values from the chapter's inputs
  and cited sources and assert what carries the claim. Never use a screenshot, a raw editor
  export or a hand-edited PNG/SVG. Open every PNG and review it against `figure-workflow`'s
  checklist; a green `figures check` is never a quality verdict. Embed only the PNG, with a
  relative Markdown image inside the entry's own package (`../../figures/<ID>/<stem>.png`),
  non-empty alt text describing the visible elements, and an italic caption on the next non-empty
  line whose first sentence states the claim. Every PNG in a package must be referenced; no image
  may point outside its entry's own package. The exact form is in `tools/figures/README.md` and
  `figure.md`.
- **Edit.** After a body or metadata change, run `python tools/tools.py library touch <ID>` to set
  `updated_at` and regenerate the catalog; run `library index` after a direct edit as well. After
  changing or rebuilding a figure run `python tools/tools.py figures build <ID>`, then
  `python tools/tools.py library index` so the catalog is current; `library touch` does not cover
  figure files. Keep entries flat under `library/entries/`: no topic folders. Topics and aliases
  are catalog inputs.
- **Quality gate.** Before verifying, pass mechanical readiness (including the figure floor) and
  complete the reviews named in `text-workflow`'s `review.md` and `figure-workflow`'s `review.md`:
  a fresh-context **verifier** recomputes examples, answers, numeric checkpoints and figure data
  from the prompt and sources, opens every PNG, and checks source locators; a fresh-context **cold
  reader** reads using only the entry knowledge declared at the opening, tries checkpoints and
  exercises before answers, and reports blockers, including unexplained figures. The author opens
  every PNG and applies the figure checklist as preparation, not as an independent pass. Fix
  findings, rebuild changed figures, and recheck the changed parts. Then record the gate:

  ```text
  python tools/tools.py library verify <ID> --note "scope=...; verification=...; cold=...; findings=...; not_checked=...; evidence=..."
  ```

  `verify` runs strict chapter readiness (the figure floor included), requires all five review
  fields in the note (`scope`, `verification`, `cold`, `findings`, `not_checked`; `evidence`
  optional but expected when figures were rendered or reviewed), appends a `verify` event with the
  **chapter material digest**, moves the entry to `verified` and regenerates the catalog. The
  chapter material digest is the canonical body digest plus every file in the entry's
  `figures/<ID>/` package (sorted relative path and bytes: PNG, SVG, generator and `.drawio`
  source); a chapter with no package or an empty package keeps the body-only digest. `verify` is allowed from
  `drafted` and `verified` (a self-transition). `verified` means the chapter material at that
  digest passed the quality gate — not truth, not owner acceptance. There is no owner `accept` or
  `submit` command and no review queue. Do not verify an entry you have not reviewed; there is no
  score, only pass/fail findings and an honest `not_checked`.
- **Revise, retire, restore.** `python tools/tools.py library revise <ID> --reason "..."` reopens
  a `verified` entry as `drafted`; the old verification stays in the journal. Then edit, rebuild
  figures, `touch`, review and `verify` again. To withdraw an entry, run
  `python tools/tools.py library retire <ID> --reason CODE --note "..."` with `CODE` one of
  `superseded`, `duplicate`, `obsolete`, `withdrawn`, `scope-change`; it works from `drafted` and
  `verified`, records the current chapter material digest and keeps the entry for history.
  `library restore <ID>` returns a `retired` entry to `drafted`; verification is not restored.
  There is **no delete or purge command**: never delete an entry file, a journal row or its figure
  package; use `retire`. There is no revision packet, revision token or mutable ledger.
- **State is the journal fold.** Current state is the last event for the ID (none means
  `drafted`); `library check` replays the full event sequence and reports invalid transitions.
  A verified chapter whose body or figure package was edited directly is `changed since
  verified`: run `library index`, then `library check` reports a note and the catalog marks the
  drift until a new `verify` (or `revise` then `verify`). `library touch` changes only
  `updated_at` and never clears figure drift. A retired chapter whose body or figure package no
  longer matches its recorded digest is a problem (`JRN-3`). `library new` is initialization, not
  an event. The protocol is `tools/library/protocol.toml`; the matrix is `tools/library/stm.md`.
- **Check behavior.** `python tools/tools.py check` is the aggregate gate and shows problems only.
  `python tools/tools.py library check` shows problems and notes: a drafted entry's chapter
  readiness gaps — including a missing figure — are notes that do not turn the aggregate gate red;
  the same gaps in a `verified` entry are problems. A stale catalog is a problem (run `library
  index`); verified drift is a note once the catalog is fresh; retired material mismatch is a
  problem. `figures check` is static, part of the aggregate gate, and never needs an engine;
  `figures build` is a separate local step whose failure is not a `check` failure. `library verify`
  runs strict readiness and writes no event on failure. Library exit codes: 0 success; 1 check or
  verify readiness failure; 2 usage, I/O or unknown ID; 3 a transition the current state refuses.
  Figures exit codes: 0 success; 1 check or build failure; 2 usage, an unknown or non-live entry,
  a missing package, or an existing package for `new`. Checks are read-only; never edit check or
  view output.
- **One catalog.** `library` owns `library/catalog/`: `index.md`, `contents.md`, `topics/*.md`,
  `terms.md` — four kinds of page in one projection, not four owners. Index and contents show all
  states; topics and terms list `verified` entries only. Generated views stay with their entries:
  deterministic output, generated marker, freshness check and view-owned order. There is no
  separate catalog tool, figure catalog or database.
- **Where a thing goes.** `library/entries/` — authored entries (instance-owned);
  `library/journal/` — append-only events (instance-owned); `library/catalog/` — generated views;
  `figures/` — generated figure packages (instance-owned, one flat `<KNW…>/` per live entry, owned
  by `figures`); `tools/figures/` — figure tool code, style helpers and checks (template-owned);
  `.agents/skills/` — one self-contained method per directory: `text-workflow`,
  `figure-workflow`, `state-transition-matrix`, `subagent-workflow` (template-owned, not areas or
  tools); `docs/` — design, reference, how-to, decisions; `tools/` — source only; `tests/` —
  behavior suite; `tmp/` — disposable `tmp scratch new` entries and `tmp/cache/<tool>/`. Do not
  write scratch, caches, probes or generated output at the repository root.
- **Template updates.** Template-owned: `tools/`, `tests/`, `docs/`, `.agents/skills/`,
  `.github/`, root policy (`README.md`, `AGENTS.md`, `LICENSE`, `.gitattributes`, `pytest.ini`,
  `VERSION`). Instance-owned: `config.toml` (including the optional `[tools.figures]` table),
  `library/entries/`, `library/journal/`, `figures/`. Generated: `library/catalog/` (regenerate,
  never merge). Follow [apply a template update](docs/how-to/apply-template-update.md) for the
  merge and the migrations: v0.1 `library/<KNW…>.md` entries move to `library/entries/` with the
  same ID, relative links are updated, no journal rows are created (so they are `drafted`). From
  v0.2 to v0.3, `knowledge-lifecycle` becomes `text-workflow` beside the new `figure-workflow`;
  every chapter needs at least one generated figure, and a v0.2 verified entry without a figure
  package keeps its body-only digest but must add a figure and re-verify under the chapter
  material digest before it is clean under the v0.3 floor. Merge `[tools.figures]` into
  `config.toml` by hand; never overwrite `figures/` packages.
- **Code.** Read the owner README before adding or changing code in `tools/`. A tool owns its
  area, commands and checks and does not import another tool's internals. `library` is the only
  protocol-owning tool; the kernel has no generic state engine. `figures` owns figure packages,
  builds and static checks; it imports shared helpers from its own directory and `lib`, never
  `library`'s internals.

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
- No figure editorial lifecycle, figure approval queue, figure catalog, screenshot import or
  attachment store. A figure is generated chapter material bound to the chapter's `verify`;
  `figures check` proves the artifact contract and visual quality is judged in `figure-workflow`.
  Non-generated attachments and screenshots remain a later concern.
- No optional tools and no hand-maintained corpus index. The directory, the owner READMEs, the
  generated catalog and the skills are the discovery surface.
- The chapter template, quality bar and review briefs live in the `text-workflow` skill; figure
  design, style, engines and visual review live in the `figure-workflow` skill. Docs describe the
  system and do not duplicate them. `tools/library/chapter.toml` and the `figures` check rules are
  the machine floors.
- No hard-coded machine path in template code, docs or a figure package. The draw.io CLI location
  belongs in the instance `config.toml` (`[tools.figures].drawio`), `DRAWIO_EXE` or `PATH`.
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

`python tools/tools.py library check` shows library notes as well as problems. `python
tools/tools.py figures check` runs inside the aggregate gate; `python tools/tools.py figures build`
is a local step that needs matplotlib/numpy and, for `.drawio`, the draw.io CLI. `check` is the
structural gate over the current tree; `pytest` is the behavior gate for tools and their entry
contracts. Report in three parts: what changed, how it was verified, and what is left.

`update` reports and downloads snapshots; it never merges, applies, commits or edits knowledge.
To update, follow [apply a template update](docs/how-to/apply-template-update.md); the owner
decides whether to take a release that needs conflict resolution.
