# matrix: knowledge-entry

initial: drafted

## States

- `drafted` — author holds the entry; content may be incomplete.
- `verified` — the chapter material at the recorded digest passed the quality gate; in the reader catalog.
- `retired` — no longer relied on; history retained; restorable.

## Events

- `verify` — record a quality-gate pass for the current chapter material digest.
- `revise` — reopen a verified entry for editing; state becomes drafted.
- `retire` — withdraw an entry with a reason; keep it for history.
- `restore` — return a retired entry to drafting; verification is not restored.

## Matrix

| state \ event | verify | revise | retire | restore |
|---|---|---|---|---|
| drafted (initial) | [readiness + note + digest] verify() → verified | ✗ | [reason + digest] retire() → retired | ✗ |
| verified | [readiness + note + digest] verify() → verified | [reason] revise() → drafted | [reason + digest] retire() → retired | ✗ |
| retired | ✗ | ✗ | retire() — | [record exists] restore() → drafted |

## Guards

- `drafted/verify`, `verified/verify` — chapter readiness passes; `--note` non-empty; chapter material digest recorded.
- `verified/revise` — a non-empty reason; old verification remains in history.
- `drafted/retire`, `verified/retire` — a reason code; current chapter material digest recorded.
- `retired/restore` — the record exists; state becomes drafted; verification is not restored.

## Invariants

- State is the fold of the last journal event; no event means drafted.
- `verify` and `retire` record the canonical chapter material digest; `revise`/`restore` record `-`.
- A verified chapter whose material digest changed is `changed since verified` until a new `verify`.
- `retired` is not terminal: `restore` returns it to drafted; deletion is not an event.
- Every non-retired record's state is derived only from its journal rows; no status field exists.
