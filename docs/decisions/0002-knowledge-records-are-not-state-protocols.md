# 0002 — knowledge records are not state protocols

- **Status:** Superseded
- **Date:** 2026-12-18
- **Supersedes:** —
- **Superseded by:** 0009

## Context

The sibling workspace centres on a state protocol stack: tasks, handoffs, successions, a
session registry and generated current/history views. A knowledge record could be wrapped as a
protocol to reuse that machinery.

## Decision

agent-knowledge has no state tool, no task/handoff/succession protocols, no session registry and
no lifecycle status on a record. A knowledge record is a content schema: `id`, `title`,
`summary`, `topics`, `aliases`, `updated_at` and a Markdown body. `library` owns the records and
their generated catalog views; the view contract — deterministic fold, marker, freshness check,
view-owned order — is reused without the protocol engine.

## Rationale

State protocols exist for records whose truth changes by recorded events. A concept explanation
has no open/claimed/done lifecycle; review and acceptance status were explicitly removed. A
single-problem library needs no task queue or handoff queue. Forcing a protocol would add a
status field, an STM and a hidden area, and still would not generate topic or term views.

## Consequences

- `.agents/state/`, state records, session ledger and lifecycle fields are absent.
- A record is live when it is written; git is its history and `updated_at` is its freshness.
- Generated catalog views belong to `library`; there is no separate catalog tool or store.
- If a future workflow truly needs claims or lifecycle, it must earn its own protocol at the edge.

## Revisit when

- multiple agents genuinely need to claim and hand off unfinished knowledge work;
- a knowledge artifact gains a real lifecycle whose transitions must be enforced, not just
  recorded in git.
