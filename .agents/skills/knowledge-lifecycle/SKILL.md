---
name: knowledge-lifecycle
description: Author, review, verify, revise, retire, or restore a knowledge entry — build a self-contained chapter, run independent verification and a cold read, and record the result through the library lifecycle.
---

# Knowledge lifecycle

One knowledge entry is one stored record whose body is a complete teaching chapter. This method takes that chapter from a draft to a verified body, binds verification to the digest that was reviewed, and makes every later change, withdrawal, or return deliberate. `verified` is a quality-gate record for one body digest, not truth and not owner acceptance. The skill names only stable contract paths: record IDs, titles, counts, and dates belong in the library, not here.

## When to use

- Writing a new knowledge entry or reworking an existing chapter.
- Reviewing a chapter as the independent verifier or as the cold reader.
- Recording a quality-gate pass with `library verify --note`, reopening a verified entry, retiring an entry, or restoring a retired one.
- Checking whether an entry is ready to rely on or ready for the verified catalog.

## When not to use

- A typo, formatting, or other meaning-preserving fix that needs no review: use the `editorial` scope in `review.md`, run `library check`, and do not invent review passes that did not happen.
- A read-only question about an entry, a catalog lookup, or a list of records.
- Linking entries or designing routes, prerequisites, or figures as assets; those belong to later, separate work.
- A different record type, a task, a hand-off, or another tool's protocol.

## Before you start

- Read `tools/library/README.md` for the record schema, commands, journal rules, and catalog behavior. Run `python tools/tools.py spec`; if `library` is not listed, stop and do not hand-create its area.
- Read `chapter.md` for the chapter form and `quality.md` for the bar. Read `review.md` before any review pass or before writing a `library verify --note`.
- If you delegate a verifier or cold-reader pass to subagents, use the `subagent-workflow` basic skill for the briefs, read-only review scopes and evidence rules. Its acceptance remains the quality bar and review briefs in this skill.
- Read the machine contract `tools/library/chapter.toml` for the floor: opener labels, required sections, marker syntax, and forbidden placeholders. This `chapter.toml` is not the quality bar and does not judge whether the chapter teaches.
- Read the current state before acting. State is the fold of the library journal: an entry with no event is `drafted`. Do not look for a status field in the record, and never hand-edit the journal or the generated catalog.
- For a new entry, `library new` allocates the ID and writes the scaffold; for an existing entry, use its ID. Confirm the scope of the change before editing: new, substantive, targeted, or editorial, as defined in `review.md`.

## Method

1. **Open the entry.** For a new entry, run `library new` with the title, summary, and topic flags; it allocates the ID, writes the scaffold, and enters `drafted` (initialization is not a journal event). Copy the body form from `chapter.md` into that record, replacing the H1 placeholder with the exact `title`. For an existing entry, read its state from the journal fold. If it is `verified` and you want to reopen it explicitly for editing, run `library revise <ID> --reason "..."`, which returns it to `drafted`; a direct body edit can instead be re-verified through the `verified` self-transition in step 8. Do not edit the journal or generated views by hand.
2. **Draft against the form and the bar.** Write the opener and §0–§9 as specified in `chapter.md`; add §10 only when a real attachment exists. Keep the declared reader, prerequisites, objectives, scope, and non-coverage consistent across the opener, §0, §5, and the practice. Each idea has its definition, instance, micro example, and checkpoint where they apply; examples include a complete one and a fading or transfer one; practice is tiered and mapped to objectives; every checkpoint answer, exercise answer, fading ending, and target prequestion has its answer in §7. Remove all placeholders, including `TODO`, `TBD`, and instruction text.
3. **Update the timestamp and pass mechanical readiness.** After editing body or metadata, run `library touch <ID>` so `updated_at` reflects the change; it does not alter the body digest or the state. Then run `library check` and fix every structural gap it reports: opener labels, required headings and order, empty sections, unmatched checkpoint/answer or exercise/answer numbers, forbidden placeholders, and broken local links or image alt/caption rules. Drafts may show readiness gaps as notes; a `verified` entry must have none. The rules come from `tools/library/chapter.toml`. Passing this floor only means the chapter is structurally fit to review; it does not mean the chapter is correct, clear, or closed.
4. **Run the verifier pass.** Give a fresh-context verifier the brief in `review.md`. The verifier independently recomputes worked examples, fading endings, numbered answers, numeric checkpoints, and figure or table data from the stated inputs rather than trusting the author's answers; opens load-bearing sources and checks their locators; and reports findings with location, severity, evidence, and minimal fix, plus what was not checked. The author does not serve as their own verifier. Fix blocking findings and recheck the changed parts.
5. **Run the cold-reader pass.** After the verifier findings are resolved, give a separate fresh-context cold reader the brief in `review.md`. The cold reader enters only through the §0-declared prerequisites, attempts checkpoints and exercises before reading §7, and reports stalls, undefined terms or symbols, missing prerequisites, unexplained figures or tables, and objectives not taught or assessed. The cold reader reports and does not rewrite; the author remains the only writer. Fix closure findings and recheck what changed; if a fix changes what a reader learns or must do, run a fresh cold read of that part.
6. **Judge the bar.** Using `quality.md`, mark the eight closure items and the seven dimensions pass or fail with locations, and collect findings. A pass requires every closure item and dimension to pass and no blocking finding to remain open; there is no score to average and no finding quota. Non-blocking findings may remain if recorded. Record what was not checked; missing evidence is not a pass. If the bar fails, return to drafting and repeat the affected review.
7. **Record verification.** When readiness passes and the required review for the scope is complete, run `library verify <ID> --note "..."` (the `library verify --note` step). The one-line note uses `scope=...; verification=...; cold=...; findings=...; not_checked=...; evidence=...` as defined in `review.md`; the tool checks that the required field names are present, not that their values are honest. `library verify` refuses to record an event without strict readiness, appends a `verify` event with the canonical body digest, sets the entry `verified`, and regenerates the catalog. It is allowed from `drafted` and from `verified` (a self-transition that records a fresh gate for the current body). There is no owner accept step and no review queue. `verified` is a quality-gate record for that digest, not truth and not owner approval.
8. **Reopen and re-verify after change.** If a verified entry needs a content change, you may reopen it explicitly with `library revise <ID> --reason "..."`, which returns it to `drafted` and leaves the earlier verification in history; or, when the change is ready for a fresh gate, edit and use the `verified` self-transition. Either way: run `library touch <ID>`, run readiness, repeat the review depth that `review.md` requires for the new scope, and run `library verify --note` again. A body edited after verification is `changed since verified` once the catalog is current, until a new `verify`. To repeat the gate on an unchanged body, `library verify` may be used directly on a `verified` entry.
9. **Retire or restore.** Use `library retire` to withdraw: `library retire <ID> --reason CODE --note "..."` records the current digest and reason for a `drafted` or `verified` entry and keeps its history; it is not deleted. `library restore <ID>` returns a `retired` entry to `drafted`; verification is not restored, so review and `library verify` are required again before it is relied on. The state and event rules belong to the library protocol and journal; this skill does not create a second state.
10. **Close with evidence.** End with `library check` reporting no problems and a fresh catalog. Confirm that the journal's last event for the entry gives the state you report: `verify` gives `verified`; `revise` or `restore` gives `drafted`; `retire` gives `retired`; no event gives `drafted`. If the catalog is stale, run `library index` and check again. Report the entry ID, state, scope reviewed, any recorded `not_checked` or open non-blocking findings, and the next action. Do not report an entry as verified when a required pass, answer, or source is still missing.

## Done when

- `library check` reports zero problems for the entry and catalog, and the workspace check passes.
- For a verified outcome, the entry's last journal event is `verify`, its recorded digest matches the current canonical body, the entry appears as `verified` in a fresh catalog, and no `changed since verified` mark is present.
- The `library verify --note` value carries non-empty `scope`, `verification`, `cold`, `findings`, and `not_checked`, plus `evidence` where external computation, sources, or rendered figures were used; the recorded scope matches the change.
- The review depth required for the recorded scope was met: for `new` and `substantive`, a fresh-context verifier re-derived the examples, answers, figures, and sources and a fresh-context cold reader attempted the tasks from the declared entry before reading §7; for `targeted`, the changed material was rechecked and a cold read was done if reader understanding changed; for `editorial`, `library check` passed with meaning unchanged. No blocking finding remains, and `not_checked` names any gap.
- Every checkpoint, exercise, fading ending, and target prequestion has its answer in §7; no `TODO`, `TBD`, or placeholder remains; mechanical closure holds.
- For `library revise`, `library retire`, or `library restore`, the last journal event, reported state, and catalog agree; a retired entry keeps its history, and a restored entry is `drafted`, not `verified`.
- The entry is readable from the catalog without an owner accept step or review queue; if required evidence is missing, the entry stays `drafted` and the gap is named.

## Failure modes

- A checkpoint, exercise, fading step, or target prequestion has no answer → fix the closure before requesting review; do not verify around it.
- A `library verify --note` is empty or missing scope, verification, cold, findings, or not_checked → the command rejects it; fill the fields from the actual review, never invent them.
- Only `library check` was run and the chapter was verified anyway → stop; the check is a structural floor, not the quality bar, and cannot replace the verifier and cold reader.
- The verifier only reread the author's answers, or the author verified their own chapter → that is not independent; use a fresh-context verifier and state what was actually re-derived.
- The cold reader read §7 first or used undeclared entries or hidden context → rerun from the declared entry and attempt the tasks before the answers.
- The catalog is stale after an edit → run the owning lifecycle command or `library index`, then `library check`; never hand-edit generated catalog pages.
- A verified body was edited and still reported as verified → it is `changed since verified`; reopen or re-verify it through the gate.
- A substantive change was recorded as editorial or `cold=not_applicable` → match the scope to the change; if in doubt, use the higher scope and both passes.
- `verified` is treated as truth or owner acceptance → it is a quality-gate record for one digest, not a truth certificate and not approval; later evidence can require revise or retire.
- An entry has a `status` field, a hand-edited journal, or was deleted to withdraw it → state is the journal fold; use `library retire` and `library restore`, not deletion or a duplicate state.
- A source could not be opened or a figure could not be rendered and the gap is left out of `not_checked` → record it; unverified load-bearing evidence is not a pass.

## Resources

| Resource | Use when |
|---|---|
| `references/chapter.md` | Drafting or reshaping a chapter; checking the required opener, section headings, and marker conventions. |
| `references/quality.md` | Deciding whether a chapter closes for its declared reader; applying the pass/fail closure items and quality dimensions. |
| `references/review.md` | Running the verifier or cold-reader pass; matching review depth to scope; writing the `library verify --note` evidence line. |
