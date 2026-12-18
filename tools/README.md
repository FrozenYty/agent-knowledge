# tools — contract

`tools/` holds the workspace's programs. It is source only: no cache belong here. The design
reasoning is in [`docs/explanation/tool-design.md`](../docs/explanation/tool-design.md); this
page is the local contract a tool change must obey.

## Shape

Each tool is a directory with a manifest, an entry module and an owner page:

```text
tools/<name>/
├── tool.toml      schema, name, summary, entry, protocol posture, commands
├── <name>.py      HANDLERS, optional extra_commands(), check(ctx)
└── README.md      the tool's contract
```

The entry is whatever `tool.toml` names. A helper module is named `<tool>_<role>.py` — for
example `library_views.py` when a view module is split out — so top-level imports cannot collide
with another tool's helper. A package directory is its own namespace.

The shared kernel is [`tools.py`](tools.py); shared helpers are [`lib.py`](lib.py). Neither has a
tool manifest.

## Manifest

`tool.toml` requires:

```toml
schema = 1
name = "<name>"           # matches the directory
summary = "<one line>"    # shown by the command surface
entry = "<name>.py"       # imported by the kernel
protocol = "none"         # this workspace has no stateful record protocol

[[commands]]
path = ["..."]
summary = "..."
mutates = false
```

`description`, `base_order` and command params are optional. `base_order` is a unique positive
integer for foundation tools only. The kernel validates the manifest, builds the command tree
and refuses a command with no handler. `python tools/tools.py spec` renders the same surface a
caller sees; do not maintain a second command list.

Every tool in this template declares `protocol = "none"`. Knowledge records are a content schema,
not a stateful protocol; there is no STM, no state tool and no session lifecycle.

## Tool order

Canonical order is derived from the manifests; there is no order field for ordinary tools:

1. foundation tools (`base_order` present), ascending by `base_order`;
2. other required tools, ascending by name.

`base_order` is a unique positive integer used only by foundation tools. A new required tool
inserts by name with no kernel or check change. The same order is used by `spec`, `--help`, the
`## Tools` tables in README, architecture and roles, `[ids.prefixes]` and `[tools.<name>]` in
`config.toml`.

`ARCH-1` checks tool tables in architecture, README and roles (membership and order); `ARCH-2`
checks every tool's owner README; `ARCH-3` checks config table and prefix-group names and order.

## Areas and ownership

- A tool that has durable records owns one area named after it. `host`, `check` and `update`
  own no area.
- Records and generated views live in the owning area. `library` owns `library/` and its
  `library/catalog/` views; there is no independent catalog tool.
- Generated views carry a marker and are validated by their owner; no reader edits them.
- A tool's check owns the rules of its area; repository-wide contracts that no single tool owns
  live in `tools/check/`.
- Tools do not import another tool's internals. Shared helpers live in `lib.py`; host ports in
  `tools/host/`.

## Temporary output

All tool-owned caches, probes and logs belong under `tmp/cache/<tool>/`; scratch work belongs in
`tmp/scratch/`. Python bytecode is never written (`sys.dont_write_bytecode`). A `__pycache__`,
`.pytest_cache` or stray cache outside `tmp/` is a check failure, not an ignore rule.

## Tests

Behavior lives under `tests/`, with unit tests for helpers and tool contracts and integration
tests for CLI behavior. Run `python -B -m pytest` when code or tests change.
