# IDs — format and ordering

An ID is a fixed-shape knowledge entry key and the ordering key inside `vault/library/entries/`. The same
ID names the entry's figure package directory, `vault/figures/<ID>/`:

```text
KNW20261218T213000Z0ABC
└prefix┘└──── UTC ────┘└suffix┘
```

The prefix is three letters, the timestamp is UTC at whole seconds, and the suffix is four
characters from the ordered Crockford Base32 alphabet:

```text
0123456789ABCDEFGHJKMNPQRSTVWXYZ
```

The alphabet excludes `I`, `L`, `O` and `U`; the fixed width makes string order equal numeric
order. An ID is not a display timestamp; `lib.view_id_stamp` renders the instant.

## The creation gate

`lib.new_id` chooses the suffix before the entry file exists:

```text
stamp  = max(now in UTC seconds, the newest stamp already in vault/library/entries)
max    = highest suffix value among IDs with that stamp, or -1 when there is none
low    = max + 1
cap    = min(low + 4096 - 1, 1048575)
suffix = random value in [low, cap] encoded as four Crockford characters
```

- The suffix is strictly greater than every suffix already present for that second, so an entry
  created later sorts later.
- The first suffix of a second is drawn from `[0, 4095]`; the window leaves room for later
  entries instead of letting the first one land near the top.
- A suffix is random inside that window, not a secret.
- `lib.IdAllocator` carries a reservation set so several IDs created before their files exist
  stay ordered; one allocator belongs to one directory (`vault/library/entries/`) and one process.
- There is no ledger or external sequence. The directory of existing entries is the record of
  existing IDs.

## Prefixes

Prefixes are declared in `config.toml` under `[ids.prefixes.<tool>]`:

| Prefix | Owner | Meaning |
|---|---|---|
| `KNW` | library | knowledge entry |
| `SCR` | tmp | scratch entry |

`KNW` is allocated by `library new` and is the filename stem of a knowledge entry at
`vault/library/entries/<KNW…>.md`. It is never typed by hand; reusing or editing an ID is a migration,
not a rename. Journal rows refer to entries by the same ID, and the ID is never reused: a retired
entry keeps its file and its ID. A figure package is `vault/figures/<KNW…>/`, named by the same ID; it is
never renamed or moved on retitle, and it must belong to a live entry (`figures check`, `FIG-2`).

## Boundaries

| Situation | Behaviour |
|---|---|
| a second is full | `new_id` raises a clear error; it never moves the stamp into the future |
| the clock steps back | the stamp stays at the newest existing stamp; the suffix gate still applies |
| several writers | ordering is defined for a single writer; concurrent writes are outside the guarantee |
| an entry is created outside `library new` | the gate does not see it; the check rejects the malformed ID |
| a journal row names an ID with no entry | orphan journal row; `library check` reports a problem |
| legacy random suffixes | stay outside this template; no compatibility branch |

The timestamp says *when*; the suffix says *in what order*. The rest of the design follows the
same rule as the older agent-workspace: a timestamp alone cannot order two entries made in one
second, and a full-width random suffix can leave no room for the next entry. The bounded window
keeps 40 bits of ordering room while staying cheap to allocate before writing anything.

## Audit and tests

Unit tests cover encoding round-trips, lexicographic order, the first suffix staying in the
window, strictly increasing suffixes, an existing maximum, exhaustion, a clock regression and
the reserved batch. There is no automatic repair: an entry created outside the gate keeps its
stored identity, and a one-off migration is the only remedy if it ever matters. That migration
would move the path, never rewrite the ID.
