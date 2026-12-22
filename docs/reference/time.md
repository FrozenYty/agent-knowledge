# Time — one timestamp format

Every instant in the workspace is written one way:

```text
2026-12-18T22:30:00+08:00
```

`T` separates the date and time, seconds are always present, and the offset is explicit. The
host offset is produced, so a reader sees local time without converting; the offset also states
the exact instant for a parser.

## Where it applies

| Surface | Form |
|---|---|
| entry field `updated_at` | RFC 3339 with host offset |
| journal `at` field | RFC 3339 with host offset |
| generated views of an instant | the same, rendered by `view_stamp` |
| entry IDs | compact UTC `YYYYMMDDTHHMMSSZ` inside the ID |
| ADR and doc dates | `YYYY-MM-DD` only |
| scratch entry display | the UTC stamp inside the ID, rendered by `view_id_stamp` |

## Two kinds of time

`updated_at` is **content freshness**. It records when an entry's body or metadata last changed;
`library new` sets it and `library touch` refreshes it. It is not editorial state.

`at` is **event time**. Each journal row records when an editorial event occurred: a `verify`,
`revise`, `retire` or `restore`. Lifecycle commands leave `updated_at` untouched; the time of a
state change lives on the journal row, not in the entry.

The `at` of an ID's events must not go backwards. If the system clock is earlier than that ID's
previous event, the tool clamps `at` to the previous value or refuses with a message. Timestamps
never order state: an entry's state is the fold of its journal rows in file order, so two events
may share an instant without losing their order.

Accept and reject rules are the same for both fields. Parsers accept `Z`, any `±HH:MM` offset and
legacy fractional seconds. Writers emit whole seconds; views truncate legacy fractions. They
reject a space separator, minute precision, a date without a time, and a timestamp without an
offset.

The ID's stamp orders entries inside a second by its suffix; the `updated_at` field is for
content freshness, not identity. A content edit sets `updated_at` with `lib.now_stamp()`; it
never changes the ID.

## The boundary

Inside the workspace, timestamps stay in the host offset. A boundary that exchanges them with
another system converts to UTC `Z` there; storage does not pre-pay for an exchange that may never
happen. If a second timezone, an external API, future events or DST scheduling appears, this
page and the decision behind it are the places to revisit.

## The helpers

| Helper | Use |
|---|---|
| `lib.now_stamp()` | write a new instant |
| `lib.parse_stamp(value)` | parse one instant; raises on a non-timestamp |
| `lib.view_stamp(value)` | render a stored instant in a generated view |
| `lib.view_id_stamp(id)` | render the UTC stamp embedded in an ID |
| `lib.date_of(value)` | take the local date of an instant |

`host.clock.now_local()` is the single clock source; `lib.now_stamp()` is the writer every tool
calls. No tool formats time itself.

## Relation to the earlier knowledge workspace

The old knowledge workspace stored a UTC `created` timestamp beside the ID and a date-only
`checked` field for review. Both were dropped for this library: `created` repeated the ID's UTC
stamp, and `checked` belonged to an owner acceptance flow that no longer exists. `updated_at` is
an instant and therefore uses the full host-offset timestamp, not a date. v0.3 does not revive a
date field: verification is a journal event with its own `at` and a chapter material digest, not a
field in the entry.
