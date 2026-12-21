# 0009 — knowledge entries have a verified lifecycle

- **Status:** Accepted
- **Date:** 2026-12-20
- **Supersedes:** 0002
- **Superseded by:** —

## Context

[ADR 0002](0002-knowledge-records-are-not-state-protocols.md) rejected lifecycle state for
knowledge records: an entry was live when written, git was its history and no `status` field
existed. v0.2 makes each knowledge entry a chapter that must pass a quality gate. A reader needs
to distinguish a draft from an entry whose body at a recorded digest passed that gate, and an
entry that is no longer relied on must remain in history instead of being deleted. A generic
state engine, task queue or owner acceptance step is still unwanted.

## Decision

`library` owns one fixed editorial protocol for knowledge entries, named `knowledge-entry`.
It is declared in `tools/library/protocol.toml` and its complete event-by-state matrix is
`tools/library/stm.md`. There is no generic state tool or state engine.

**States.** `drafted` (initial), `verified`, `retired`. There is no `submitted`, `accepted`,
`reviewed` or `stale` state. `drafted` is implicit: an entry with no journal row is drafted.

**Events.**

- `verify` records that the current canonical body digest passed the quality gate. It is allowed
  from `drafted` and from `verified` — a self-transition that re-verifies the current body after
  review, without reopening the entry. It requires strict chapter readiness and a non-empty
  `--note` carrying the review fields (the tool checks that the fields are present). It is not
  owner acceptance.
- `revise` reopens a `verified` entry as `drafted` with a reason; the earlier verification stays
  in the journal.
- `retire` withdraws a `drafted` or `verified` entry with a reason code and note and records the
  current body digest. A `retire` on `retired` is a no-op that appends no event.
- `restore` returns a `retired` entry to `drafted`; verification is not restored.

There is no terminal state and no delete or purge event. An entry with journal history is never
physically deleted. Removal from reliance is `retire`; coming back is `restore` followed by a new
verification.

**Journal.** Editorial state is the fold of an append-only file,
`library/journal/events.tsv`. Its first line is exactly
`id<TAB>event<TAB>at<TAB>digest<TAB>by<TAB>note`; each following line is one event. The tool
appends rows and never sorts or edits old ones; the order of rows for an ID defines the state.
`note` and `by` are single-line, tab-free values; a tab or newline is rejected. There is no
mutable ledger, revision token or per-revision packet.

- `at` is RFC 3339 with the host offset. It must not go backwards for the events of one ID: the
  tool clamps a clock regression to the previous event's `at` or refuses it with a message.
  Timestamps never decide the order of state; file order does.
- `digest` is `sha256:<64 lowercase hex>` over the canonical body: frontmatter removed, CRLF/CR
  normalized to LF, trailing whitespace stripped, encoded as UTF-8. `verify` and `retire` record
  it; `revise` and `restore` record `-`. Changing frontmatter or `library touch` does not change
  the body digest.
- `by` records a session or agent label; it is a note, not an authentication.
- `note` is non-empty. A `verify` note carries `scope`, `verification`, `cold`, `findings` and
  `not_checked`; the tool rejects a verify note that omits one of those field names but cannot
  judge the values. `revise` and `retire` carry the reason; `restore` may carry a note.

**Derived state.** State comes only from the journal fold. An entry has no `status` field in its
frontmatter or body. `library check` replays each entry's full event sequence: invalid
transitions, bad timestamps, malformed digest fields and IDs without an entry are problems. A
`verified` entry whose body digest no longer matches its recorded verify digest is
`changed since verified` until a new `verify`; once the catalog is regenerated the catalog marks
the drift and `library check` reports it as a note, not a failure. `library verify` must be run
again to return the changed body to verified.

**No acceptance queue.** There is no owner accept or submit command and no review queue. The
owner reads verified entries and responds by asking for a revision, or by `revise` or `retire`;
an AI may also redo the work and verify again. `verified` means the quality gate passed for the
body at that digest. It is not a truth certificate and not owner acceptance.

This ADR supersedes ADR 0002's no-lifecycle decision. ADR 0002's rejection of task, handoff,
succession and session protocols still stands: none of those is added, and the protocol is one
fixed protocol owned by `library`, not a generic layer. The layout is [ADR 0008](0008-library-holds-entries-catalog-and-journal.md);
the quality mechanism behind `verify` is [ADR 0010](0010-chapters-follow-a-textbook-form-and-a-quality-gate.md).
ADR 0003's catalog ownership remains; the catalog now groups by the journal-derived state.

## Rationale

A quality gate has to be evidence about a particular text. A digest binds the `verified` claim
to the exact canonical body, so an edit cannot silently inherit an earlier pass, and formatting
or frontmatter changes do not break the binding. An append-only journal makes the editorial
history auditable without mining git for it, while a state field in the entry would be a second
copy of that history and could disagree with it.

Three states are enough for the editorial question: may the reader rely on this body, or is it
still being drafted, or has it been withdrawn? `verify` being allowed on `verified` avoids a
ceremonial reopen before re-verifying a changed body; `restore` returning to `drafted` prevents a
withdrawn entry from becoming verified again without a fresh gate. `retired` is not terminal
because withdrawal is not destruction.

Rejected alternatives: an owner `accept` step or a `submitted`/review queue adds a second
approval truth beside the quality evidence and makes the owner a bottleneck; a mutable ledger,
revision token or per-revision packet duplicates history and adds machinery the single-writer
checkout does not need; deleting old entries loses the reason and history a reader needs; a
generic state engine imports task and handoff concepts for one fixed lifecycle.

## Consequences

- `tools/library/tool.toml` declares `protocol = "protocol.toml"`; `protocol.toml` names
  `knowledge-entry`, its states, events and command mapping; `stm.md` holds the complete matrix.
  Every other tool still declares `protocol = "none"`.
- Entry frontmatter remains exactly six fields; there is no `status` field.
- `library new` is initialization, not an event. `verify`, `revise`, `retire` and `restore` append
  journal events and regenerate the catalog; `verify` refuses to write an event when strict
  readiness fails.
- `library check` reports drafted readiness gaps as notes and verified readiness gaps as
  problems; the aggregate `python tools/tools.py check` shows problems only. A stale catalog is
  a problem; `library index` repairs it.
- `library retire <ID> --reason CODE --note "..."` accepts the reason codes `superseded`,
  `duplicate`, `obsolete`, `withdrawn` and `scope-change`; successor relations are deferred.
- Catalog `index.md` and `contents.md` show drafted, verified and retired entries; topic pages
  and `terms.md` list verified entries only.
- ADR 0002 is marked Superseded with a pointer to this ADR; its historical text is not rewritten.
  Current paths follow ADR 0008: `library/entries/<KNW…>.md`, not `library/<KNW…>.md`.

## Revisit when

- an evidence file, revision token or multi-party review queue becomes necessary and earns its
  own design;
- a state other than the three is required, or retirement must become terminal;
- journal schema, digest or time semantics need to change (a schema change needs a new ADR);
- a second protocol or a generic state engine is genuinely justified.
