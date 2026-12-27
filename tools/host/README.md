# host — foundation ports

`host` is the base every other tool is built on. It owns no area, no record and no state machine.
It receives the checkout root from `lib.host()` and serves the machine ports every tool needs.

## Shape

```text
tools/host/
├── tool.toml
├── host.py          command entry: host check
├── host_core.py     stdlib-only host ports
└── README.md
```

`host_core.py` imports the Python standard library only and knows no workspace record, rule or
tool. `host.py` adapts the ports to a command.

## Ports

- **filesystem** — read text, atomic text write, exists, list, stat, mkdir and remove. All text
  is UTF-8; writes go through a same-directory temporary file and `os.replace`.
- **clock** — `now_local` emits RFC 3339 with host offset; `now_utc` returns an aware UTC
  datetime; `today` returns the local date.
- **lock** — an advisory cross-process exclusive lock used by writing tools where concurrent
  writes need serialization.

There is no environment/session port: this workspace has no session-scoped records or handoffs.

## Command

```text
python tools/tools.py host check
```

`host check` probes every port and prints one row per operation. Exit code 0 means no failure;
warnings are informational. A write/remove probe lives under `tmp/cache/host/` and is removed
in `finally`; a cleanup failure is reported as a problem.

`host check(ctx)` is also aggregated by the top-level `check`; a failed port is a failed gate.

## Lifecycle

`host` declares no `startup_order` or `finish_order` and owns no phase step. `host check` is a
diagnostic and setup verification command with an ephemeral probe, not an unconditional
Startup or Finish obligation. See the [Start and finish lifecycle](../../docs/reference/lifecycle.md).
