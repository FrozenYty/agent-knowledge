# Knowledge workspace contract

This repository is a knowledge library first and a git checkout second. The artifact beats every
description of it, including this page, and **done means a check that can fail**, never a feeling.

## Start

1. Read `README.md`, this page, the [docs router](docs/README.md) and
   [architecture](docs/reference/architecture.md); [concepts](docs/reference/concepts.md) is the
   one-page vocabulary map.
2. Run `python tools/tools.py check` before you change anything, so a pre-existing failure is not
   attributed to your work.
3. Read the owner README of the tool whose area you will touch. `library` owns `library/` and
   its generated catalog; `figures` will own `figures/` when that tool lands.
4. If `.agents/skills/` contains a method for the task, follow it: a skill is self-contained
   and never enables a tool or invents a record type.
5. `update status` is an explicit read-only network query; `check` stays offline.

## Work

- The **library is the durable truth**. `library/catalog/` is a generated view of the library;
  read it and regenerate it with `library index`, never edit it.
- A knowledge record is a concept explanation, not a Q&A card. Title it with the concept after
  research; put colloquial phrasings, abbreviations and synonyms in `aliases`. Do not store a
  `question` field.
- New records get their ID only from the owning command:

  ```text
  python tools/tools.py library new --title "..." --summary "..." --topic ... [--alias ...]
  ```

  The command allocates a `KNW…` ID, creates `library/<ID>.md`, and regenerates the catalog. Never
  hand-write an ID or rename a record file.
- Author the body as plain Markdown (CommonMark/GFM, standard links, Chinese prose with English
  technical terms where useful). The H1 must equal `title`. Cite public authoritative sources
  inline at the claim with ordinary Markdown links; do not add a `sources` field or a
  bibliography block.
- After changing a record, run `library touch <ID>` to set `updated_at` and regenerate the
  catalog. Run `library index` after any direct record edit as well.
- Keep the library flat: records are `library/<ID>.md`; no topic folders. Topics live in
  `topics`; synonyms live in `aliases`.
- A record is live immediately. There is no `status`, `verified`, review queue or acceptance
  step. If the owner reports a problem, revise the record and touch it.
- Every generated view stays with its records: `library` owns `library/catalog/`; there is no
  separate catalog tool or database. The same view-generation discipline applies to every view
  the template adds: deterministic output, generated marker, freshness check and view-owned
  order.
- Use `tmp scratch new` for disposable scratch; put tool caches under `tmp/cache/<tool>/`; never
  write scratch, caches or generated output at the repository root.
- Read the owner README before adding or changing code in `tools/`. A tool owns its area,
  commands and checks, and does not import another tool's internals.

## Boundaries

- The repository root is authored only. `README.md`, `AGENTS.md`, `VERSION`, `config.toml`,
  `LICENSE` and the docs are authored; no cache, probe, log or generated view belongs there.
- No Python package, console script or `pyproject.toml`; specialization edits the checkout.
- No state protocol layer, no task/handoff/succession records and no session registry. The
  library is the current truth; git is the history.
- No optional tools and no hand-maintained corpus index. The directory, the library owner README
  and the generated catalog are the discovery surface.
- English is the language of code, docs, frontmatter keys and generated scaffolding. Knowledge
  record bodies are the reader's language (Chinese) and may keep English technical terms.
  Standard Markdown only; do not rely on Obsidian-only syntax in stored content.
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

`check` is the structural gate over the current tree. `pytest` is the behavior gate for tools
and their record contracts. Report in three parts: what changed, how it was verified, and what
is left.

`update` reports and downloads snapshots; it never merges, applies, commits or edits knowledge.
To update, follow [apply a template update](docs/how-to/apply-template-update.md); the owner
decides whether to take a release that needs conflict resolution.
