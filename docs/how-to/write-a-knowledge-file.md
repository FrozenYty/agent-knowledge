# Write or revise a knowledge entry

This is the command walkthrough for creating, verifying, revising and retiring a knowledge entry.
The chapter form, the quality bar and the review briefs are method resources: read the
[text-workflow skill](../../.agents/skills/text-workflow/SKILL.md) and its
[chapter form](../../.agents/skills/text-workflow/references/chapter.md),
[quality bar](../../.agents/skills/text-workflow/references/quality.md) and
[review briefs](../../.agents/skills/text-workflow/references/review.md) before writing. Every
chapter must also carry at least one generated figure; the figure method is the
[figure-workflow skill](../../.agents/skills/figure-workflow/SKILL.md), with the command walkthrough
in [make or revise a chapter figure](make-a-figure.md). This page does not repeat those methods.
For a new chapter or a substantive change, the evidence base comes first: follow the
[research-workflow skill](../../.agents/skills/research-workflow/SKILL.md) and its
[evidence reference](../../.agents/skills/research-workflow/references/evidence.md) before
drafting. The chapter is written under `vault/library/entries/`; the reader opens the `vault/`
directory in Obsidian per [open and read the vault](open-in-obsidian.md).
The exact entry, journal and catalog contract is
[tools/library/README.md](../../tools/library/README.md). To check existing coverage before
writing, use the read-only `library search` command described below; the
[search-workflow skill](../../.agents/skills/search-workflow/SKILL.md) is the method for
answering a library question with citations.

## Before you start

- Read [AGENTS.md](../../AGENTS.md), [tools/library/README.md](../../tools/library/README.md) and
  the `text-workflow` `SKILL.md`. If the chapter needs a figure — every chapter does — also read
  [tools/figures/README.md](../../tools/figures/README.md) and the `figure-workflow` `SKILL.md`
  with its references, or follow [make a figure](make-a-figure.md).
- For a new chapter or a substantive change, read the `research-workflow` skill and its
  `references/evidence.md`. Keep the research brief, source ledger and evidence map as working
  files in a disposable scratch entry; they are inputs to authoring, not a new library record or
  a verification pass.
- Run `python tools/tools.py check` and note any pre-existing problem.
- Look for an existing entry before creating one: read the generated
  [`vault/library/catalog/index.md`](../../vault/library/catalog/index.md) and
  [`contents.md`](../../vault/library/catalog/contents.md), run `python tools/tools.py library list`
  (`--state drafted|verified|retired` narrows the list), and search by concept terms with
  `python tools/tools.py library search <terms...>`. Search defaults to `live` entries —
  `verified` and `drafted`, verified first on ties — matches all terms unless `--any` is given,
  and returns candidate sections with locations and snippets, not answers. Use `--state verified` to
  check authoritative coverage, `--state drafted` to check for an unverified gap, `--state all`
  to include history and `--topic TOPIC` to narrow the list. Read the matched section at the
  reported path and line before deciding; a hit or a snippet is not coverage.
- If the owner's wording hides the real concept, use `research-workflow` to research public
  authoritative sources and choose the concept title from them before drafting.

## Create a drafted entry

For a new or substantively changed chapter, do the research pass first: frame the reader,
objectives, scope and load-bearing claims; open the sources and map each claim to a locator and
limit; narrow the claim or record the gap before writing. Continue with the entry steps below only
when the evidence base supports the chapter you are about to declare.

1. Allocate the ID and scaffold the entry with the owning command:

   ```text
   python tools/tools.py library new --title "Concept title" --summary "One or two sentences." --topic concept-topic --alias "alternative name"
   ```

   `--topic` may repeat and at least one is required; `--alias` is optional and may repeat. The
   command prints the `KNW…` ID, creates `vault/library/entries/<ID>.md` and regenerates the catalog.
   Do not hand-write or copy an ID. With no journal event the entry is `drafted`.

2. Author `vault/library/entries/<ID>.md` using the chapter form. The frontmatter keeps exactly six
   fields: `id`, `title`, `summary`, `topics`, `aliases` and `updated_at`; the H1 equals `title`.
   Write the body in Chinese with English technical terms where they are the concept, cite public
   authoritative sources inline where the claim is made, keep the evidence map's conditions and
   limits, and use standard Markdown/GFM. Do not add a status field.

3. Add at least one generated figure. `tools/library/chapter.toml` declares
   `[figures] minimum = 1`, so a chapter is not ready to verify without a generated figure: tables
   and prose do not replace it. The short form is: run `python tools/tools.py figures new <ID>`,
   edit the copied `vault/figures/<ID>/figures.py` (or author a `.drawio` source and wrapper), run
   `python tools/tools.py figures build <ID>`, and embed the resulting PNG in the chapter inside
   its own package with non-empty alt text and an italic caption on the next non-empty line. The
   full walkthrough — engine choice, shared style, data assertions and visual review — is
   [make or revise a chapter figure](make-a-figure.md). One figure is the floor, not a quota; add
   more only where a claim needs one.

4. Run `python tools/tools.py library touch <ID>` after a content or metadata edit. It sets
   `updated_at` and regenerates the catalog. If you edited files without `touch` — including a
   figure package — run `python tools/tools.py library index` before checking. A figure file
   change made before verification is covered by the next `verify`; `touch` does not cover it.

5. Run `python tools/tools.py library check` and `python tools/tools.py figures check`. The
   library check shows problems and notes; a draft is expected to have readiness notes until it is
   complete, including a missing figure, and notes do not make the aggregate
   `python tools/tools.py check` red. The figures check is static and needs no engine; it proves
   the package contract and references, not quality. A problem must be fixed in the entry or its
   handling, not in the check.

6. Review before verifying. Run the verifier and cold-reader reviews described in `review.md`
   for the scope of the change: the verifier recomputes examples, answers, numeric checkpoints
   and figure data and checks sources; the cold reader reads with only the declared entry
   knowledge and reports blockers, including unexplained figures. The figure-specific briefs and
   checklist are in
   [figure-workflow/references/review.md](../../.agents/skills/figure-workflow/references/review.md):
   open every PNG, recompute its data and check it against caption and alt. Fix the findings and
   recheck the changed parts. The author is the only writer. The research note is not a substitute
   for the verifier opening the load-bearing sources independently.

7. Record the quality gate:

   ```text
   python tools/tools.py library verify <ID> --note "scope=...; verification=...; cold=...; findings=...; not_checked=...; evidence=..."
   ```

   `verify` runs strict chapter readiness — including the figure floor — and requires a non-empty
   note with the five review fields present. On success it appends a `verify` event with the
   **chapter material digest** and regenerates the catalog. That digest covers the canonical body
   plus every file in the entry's `vault/figures/<ID>/` package (generator, PNG/SVG outputs and
   `.drawio` source); a chapter with no package or an empty package has a body-only digest. The state becomes
   `verified`. The note carries `scope`, `verification`, `cold`, `findings` and `not_checked`,
   plus optional `evidence` (expected when figures were rendered and reviewed). Only run it after
   the reviews. There is no owner `accept` command and no review queue.

8. Run `python tools/tools.py library check` and the finish view (`python tools/tools.py
   finish`; its order-10 `check` is the aggregate gate). Both should report no problems. A
   missing figure in a verified entry is a problem, not a note.

## Revise a verified entry

- To reopen a verified entry for editing, run
  `python tools/tools.py library revise <ID> --reason "..."`. It returns to `drafted`; the
  earlier verification stays in the journal.
- Edit the body or metadata, run `python tools/tools.py library touch <ID>`, rebuild any changed
  figure with `python tools/tools.py figures build <ID>`, review again and run
  `library verify <ID> --note "..."`.
- If the body or a figure is changed and is ready to verify without reopening, `library verify
  <ID> --note "..."` is allowed directly from `verified` (a self-transition).
- `changed since verified` now covers the figure package as well as the body. If a verified body
  or any file in `vault/figures/<ID>/` was changed directly, run `library index`; `library check` then
  reports `changed since verified` as a note and the catalog marks the drift. A new `verify`
  clears it. `library touch` changes only `updated_at`; it does not affect the figure package or
  clear figure drift.
- Retitle by changing `title` and the H1 together; the ID and path stay stable, and so does the
  figure package directory `vault/figures/<ID>/`. `aliases` may absorb the old name when it remains a
  plausible search term. Keep topic keys lowercase-hyphenated; aliases are free-text search
  names, and `library search` matches both aliases and topics, so record the abbreviations,
  translations and synonyms a reader is likely to try.

## Retire or restore

- Withdraw an entry that is no longer relied on:

  ```text
  python tools/tools.py library retire <ID> --reason CODE --note "..."
  ```

  `CODE` is one of `superseded`, `duplicate`, `obsolete`, `withdrawn` or `scope-change`. `retire`
  works from `drafted` and `verified`; it records the current chapter material digest and reason.
  The entry stays at its path and in the catalog's history groups; it is no longer listed in topic
  pages or terms. A `retire` on an already retired entry succeeds without appending a row. Changing
  a retired chapter's body or any file in its figure package afterwards makes the recorded digest
  mismatch a `JRN-3` problem.

- Bring a retired entry back to drafting:

  ```text
  python tools/tools.py library restore <ID>
  ```

  State becomes `drafted`; verification is not restored. Review and `verify` again; the figure
  floor still applies.

- There is no delete or purge command. Never delete an entry file, a journal row or its figure
  package: an entry with journal history is kept for the record. Use `retire`, not deletion.
  `library list --state retired` shows the retired entries.

## Gate reminders

- `python tools/tools.py check` is the aggregate gate and shows problems only.
  `python tools/tools.py library check` shows problems and notes; it exits 1 on problems and 0
  when only notes remain. A drafted entry's readiness gaps — including a missing figure — are
  notes; the same gaps in a verified entry are problems.
- `python tools/tools.py figures check` is static and runs inside the aggregate gate.
  `python tools/tools.py figures build` is a local step that needs matplotlib/numpy, and the
  draw.io CLI only for `.drawio` packages; it is not part of `check`. A build failure is fixed in
  the generator or local environment, never by hand-editing an output.
- `library verify` runs strict readiness and writes no event when it fails. A stale catalog is
  a problem, not a note; run `library index`.
- `library search` is read-only: it never changes entries, state, journal or catalog and adds no
  check domain. Use it to find candidates, then read the section and follow the
  [search-workflow skill](../../.agents/skills/search-workflow/SKILL.md) when answering from the
  library. Exit 0 includes no matches; usage errors exit 2; library read/parse errors exit 1
  with findings and a `library <command>: N problem(s); run ... library check` summary on
  stdout.
- Exit codes: `library` — 0 success (including `search` with no matches); 1 check or verify
  readiness failure or a `list`/`search` read/parse failure; 2 usage, I/O or unknown ID; 3 a
  transition the current state refuses. `figures` — 0 success; 1 check or build failure; 2 usage,
  unknown or non-live entry, missing package, or an existing package for `new`.
- Catalog pages are generated. Never edit them; changes of state, digest or metadata are
  followed by regeneration from the owning command.
- `verified` means the chapter material at the recorded digest — body and figure package — passed
  the quality gate. It is not truth and not owner acceptance; see
  [the quality model](../explanation/quality-model.md).
