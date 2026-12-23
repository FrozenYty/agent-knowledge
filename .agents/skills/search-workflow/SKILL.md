---
name: search-workflow
description: "Answer from the local knowledge library — use library search to find candidate entries and sections, prefer verified chapters, read full sections, cite KNW IDs and sections, and state gaps instead of guessing."
---

# Search workflow

This is the method for using the local knowledge library as evidence: find candidate entries and sections with `library search`, read the relevant material in full, answer with entry and section citations, and state what the library does not cover. The search command returns evidence candidates only; the answer belongs here.

## When to use

- The owner or another agent asks a question that the local knowledge library should answer.
- You need to find which chapter covers a concept, term, alias or topic.
- You need to compare claims across entries or identify a drafted or missing area.
- You need library evidence and exact `KNW… §` references for an answer or a recommendation.

## When not to use

- The question needs external, current or literature evidence: use `research-workflow`; do not present web findings as library evidence.
- You are writing, reviewing, revising or verifying a chapter: use `text-workflow` and `figure-workflow`.
- You want to edit an entry or change editorial state: use the relevant library command. Personal learning progress is a later capability; do not assume a study command exists.
- The work is a connection, route, prerequisite or study-planning request: those are later library capabilities; do not invent them here.

## Before you start

- Read `tools/library/README.md` for the `search` command, matching fields, state filters and JSON output contract.
- Run `python tools/tools.py spec`. Confirm `library` lists `search`; if it does not, stop and report the missing capability instead of inventing a parallel search or using another store.
- Know the state labels: `verified`, `drafted`, `retired`. A verified entry has passed the quality gate at its recorded material digest; it is not automatically true. A draft is not verified; retired material is historical, not current.
- Search reports the journal's editorial state only; it does not compute the chapter material digest. A `verified` hit may be `changed since verified`; check the current catalog and `library check` notes (and the current entry) before presenting it as freshly verified, and do not claim drift status from search alone.
- `library search` is read-only. You need read access to the repository, not write access to the library.

## Method

1. **Frame the question and sufficiency.** State in one sentence what the owner needs to know. Decide whether this is a library question, an external research question, or an authoring task. If it is not a library question, route it to the right workflow and stop; do not mix external findings into an answer presented as library evidence.
2. **Build short search terms.** Start from the question's concepts, likely titles, aliases, topics and summaries; include Chinese and English forms where relevant. Use exact `KNW` IDs or titles when you already know them. Prefer two or three focused queries over one long natural-language sentence.
3. **Search verified first.** Run `library search <terms> --state verified`. Inspect each candidate's state, matched section and snippet; use `--json` when you need its `path`, `field` or `why`. If verified coverage is unclear, retry with aliases, topics, related terms or `--any`; a single miss is not evidence that the library is empty.
4. **Check drafts only as a gap.** If verified search does not answer the question, run `library search <terms> --state drafted` to see whether an unverified draft exists. Treat it explicitly as a draft: it may be incomplete or wrong. Retired entries are historical; use `--state retired` only when the question is about history.
5. **Read the full sections.** For every load-bearing candidate, read the complete matched section at the reported `path` and line (use `--json` for the path; human output carries the ID, state, section and line), plus the surrounding context. Do not answer from snippets alone. Check relevant figures, captions/alt, definitions, prerequisites and the chapter's inline sources. If the answer spans entries, read each one.
6. **Evaluate the evidence.** Separate what the library says from your own inference. Note conflicts between entries, missing prerequisites, unverified claims and anything you could not check. Do not upgrade a draft to verified, and do not equate verified with truth.
7. **Answer with citations and state.** Answer directly, not as a list of search hits. Put a citation such as `[KNW… §2.2]` behind each load-bearing claim, follow the chapter's inline source links for external support, and state the evidence status where it matters. Preserve genuine disagreement instead of smoothing it into a false consensus.
8. **Report gaps and stay read-only.** If no relevant entry exists, say the library does not cover the question; if only a draft exists, say so. Use `research-workflow` for external evidence when needed and label it. Do not create or edit entries, write the journal, regenerate the catalog, save answers or queries, or write any state; if the gap matters, report it to the owner as a suggested future chapter or source.

## Done when

- The question is answered from the library, or the library gap is stated explicitly.
- Every load-bearing claim has a real `KNW… §` citation, or is clearly labelled as external research or inference.
- The evidence state is stated where it matters; verified and drafted material were not conflated, and retired material was not presented as current.
- Where current verification matters, the catalog or `library check` was checked for `changed since verified`; search state alone was not presented as current verification.
- The relevant sections were read in full, and conflicts, uncertainty and `not_checked` items are visible rather than hidden.
- The library, journal and catalog are unchanged, and no state was written.

## Failure modes

- A snippet alone was treated as the chapter's complete answer.
- A draft was presented as verified; a verified label was presented as proof of truth.
- The model used memory to fill a library gap instead of reporting the gap.
- One failed query became "the library has nothing"; aliases, topics and `--any` were never tried.
- External findings were mixed into the answer without being labelled as external.
- A claim has no `KNW… §` citation, or the citation does not support it.
- `verified` was treated as a permanent guarantee despite a changed digest or a later revision.
- A `verified` search hit was treated as current without checking the catalog or `library check` for drift.
- A query wrote a journal row, changed editorial state, or claimed a learning-progress update; no study capability exists in v0.4.
- The answer hides a conflict, a missing prerequisite or a check that was not performed.
