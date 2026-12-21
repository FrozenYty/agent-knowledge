# Write or revise a knowledge entry

This is the command walkthrough for creating, verifying, revising and retiring a knowledge entry.
The chapter form, the quality bar and the review briefs are method resources: read the
[knowledge-lifecycle skill](../../.agents/skills/knowledge-lifecycle/SKILL.md) and its
[chapter form](../../.agents/skills/knowledge-lifecycle/references/chapter.md),
[quality bar](../../.agents/skills/knowledge-lifecycle/references/quality.md) and
[review briefs](../../.agents/skills/knowledge-lifecycle/references/review.md) before writing.
This page does not repeat them. The exact entry, journal and catalog contract is
[tools/library/README.md](../../tools/library/README.md).

## Before you start

- Read [AGENTS.md](../../AGENTS.md), [tools/library/README.md](../../tools/library/README.md) and
  the skill's `SKILL.md`.
- Run `python tools/tools.py check` and note any pre-existing problem.
- Look for an existing entry before creating one: read the generated
  [`library/catalog/index.md`](../../library/catalog/index.md) and
  [`contents.md`](../../library/catalog/contents.md), and run `python tools/tools.py library list`
  (`--state drafted|verified|retired` narrows the list).
- If the owner's wording hides the real concept, research public authoritative sources first and
  choose the concept title from them.

## Create a drafted entry

1. Allocate the ID and scaffold the entry with the owning command:

   ```text
   python tools/tools.py library new --title "Concept title" --summary "One or two sentences." --topic concept-topic --alias "alternative name"
   ```

   `--topic` may repeat and at least one is required; `--alias` is optional and may repeat. The
   command prints the `KNW…` ID, creates `library/entries/<ID>.md` and regenerates the catalog.
   Do not hand-write or copy an ID. With no journal event the entry is `drafted`.

2. Author `library/entries/<ID>.md` using the chapter form. The frontmatter keeps exactly six
   fields: `id`, `title`, `summary`, `topics`, `aliases` and `updated_at`; the H1 equals `title`.
   Write the body in Chinese with English technical terms where they are the concept, cite public
   authoritative sources inline and use standard Markdown/GFM. Do not add a status field.

3. Run `python tools/tools.py library touch <ID>` after a content or metadata edit. It sets
   `updated_at` and regenerates the catalog. If you edited files without `touch`, run
   `python tools/tools.py library index` before checking.

4. Run `python tools/tools.py library check`. It shows problems and notes. A draft is expected
   to have readiness notes until it is complete; notes do not make the aggregate
   `python tools/tools.py check` red. A problem must be fixed in the entry or its handling, not
   in the check.

5. Review before verifying. Run the verifier and cold-reader reviews described in `review.md`
   for the scope of the change: the verifier recomputes examples, answers, numeric checkpoints
   and figure data and checks sources; the cold reader reads with only the declared entry
   knowledge and reports blockers. Fix the findings and recheck the changed parts. The author is
   the only writer.

6. Record the quality gate:

   ```text
   python tools/tools.py library verify <ID> --note "scope=...; verification=...; cold=...; findings=...; not_checked=...; evidence=..."
   ```

   `verify` runs strict chapter readiness, requires a non-empty note with the five review fields
   present and appends a `verify` event with the canonical body digest; the state becomes
   `verified` and the catalog is regenerated. The note carries `scope`, `verification`, `cold`,
   `findings` and `not_checked`, plus optional `evidence`. Only run it after the reviews. There
   is no owner `accept` command and no review queue.

7. Run `python tools/tools.py library check` and `python tools/tools.py check`; both should
   report no problems.

## Revise a verified entry

- To reopen a verified entry for editing, run
  `python tools/tools.py library revise <ID> --reason "..."`. It returns to `drafted`; the
  earlier verification stays in the journal.
- Edit the body or metadata, run `python tools/tools.py library touch <ID>`, review again and
  run `library verify <ID> --note "..."`.
- If the body changed and is ready to verify without reopening, `library verify <ID> --note "..."`
  is allowed directly from `verified` (a self-transition).
- If a verified body was edited directly, run `library index`; `library check` then reports
  `changed since verified` as a note and the catalog marks the drift. A new `verify` clears it.
- Retitle by changing `title` and the H1 together; the ID and path stay stable. `aliases` may
  absorb the old name when it remains a plausible search term. Keep topic keys
  lowercase-hyphenated; aliases are free-text search names.

## Retire or restore

- Withdraw an entry that is no longer relied on:

  ```text
  python tools/tools.py library retire <ID> --reason CODE --note "..."
  ```

  `CODE` is one of `superseded`, `duplicate`, `obsolete`, `withdrawn` or `scope-change`. `retire`
  works from `drafted` and `verified`; it records the current body digest and reason. The entry
  stays at its path and in the catalog's history groups; it is no longer listed in topic pages or
  terms. A `retire` on an already retired entry succeeds without appending a row.

- Bring a retired entry back to drafting:

  ```text
  python tools/tools.py library restore <ID>
  ```

  State becomes `drafted`; verification is not restored. Review and `verify` again.

- There is no delete or purge command. Never delete an entry file or a journal row: an entry
  with journal history is kept for the record. Use `retire`, not deletion. `library list
  --state retired` shows the retired entries.

## Gate reminders

- `python tools/tools.py check` is the aggregate gate and shows problems only.
  `python tools/tools.py library check` shows problems and notes; it exits 1 on problems and 0
  when only notes remain. A drafted entry's readiness gaps are notes; the same gaps in a
  verified entry are problems.
- `library verify` runs strict readiness and writes no event when it fails. A stale catalog is
  a problem, not a note; run `library index`.
- Exit codes: 0 success; 1 check or verify readiness failure; 2 usage, I/O or unknown ID; 3 a
  transition the current state refuses.
- Catalog pages are generated. Never edit them; changes of state, digest or metadata are
  followed by regeneration from the owning command.
- `verified` means the body at the recorded digest passed the quality gate. It is not truth and
  not owner acceptance; see [the quality model](../explanation/quality-model.md).
