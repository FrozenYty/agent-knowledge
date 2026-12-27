# tools — contract

`tools/` holds the workspace's programs. It is source only: no cache belongs here. The design
reasoning is in [`docs/explanation/tool-design.md`](../docs/explanation/tool-design.md); this
page is the local contract a tool change must obey.

## Start

`python tools/tools.py spec` is kernel startup step 40: it prints the enabled command inventory
as JSON and does not execute a command or change the checkout. The ordered startup checklist is
separate: `python tools/tools.py startup` (see [Startup order and view](#startup-order-and-view)).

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

The shared kernel is [`kernel.py`](kernel.py): one root-bound `Kernel(root)` and the
per-invocation `Context`. [`tools.py`](tools.py) is only the thin process entry that resolves the
checkout root; [`lib.py`](lib.py) holds root-independent helpers. None has a tool manifest.

## Manifest

`tool.toml` requires:

```toml
schema = 1
name = "<name>"           # matches the directory
summary = "<one line>"    # shown by the command surface
entry = "<name>.py"       # imported by the kernel
protocol = "none"         # "none" or "protocol.toml"; library uses protocol.toml

[[commands]]
path = ["..."]
summary = "..."
mutates = false

[[commands.params]]
name = "id"              # lowercase-hyphenated; unique within the command
kind = "value"           # "flag" (boolean switch) or "value" (takes a value)
required = true          # true or false
```

`description`, `base_order`, command `startup_order` and command params are optional.
`base_order` is a unique positive integer for foundation tools only. Static command paths are
unique within one tool's manifest: the kernel rejects a duplicate path in the same `tool.toml`,
while different tools may share a path (for example a `check` subcommand). The kernel
validates the manifest, builds the command tree and refuses a command with no handler.
`python tools/tools.py spec` renders the capability surface a caller sees; do not maintain a
second command list. Every accepted option or positional argument is declared in `params`; the
kernel checks the shape and `<command> --help` prints `--flag` for a flag and `<name>` for a
value parameter, with its required status.

`protocol` is either `none` or `protocol.toml`. A tool that declares `protocol.toml` must ship the
manifest beside its entry; the tool itself owns and enforces that protocol. In this checkout
`library` declares `protocol.toml` and owns the `knowledge-entry` protocol (three states, four
events, a full STM in `stm.md`, and a fixed library lifecycle implementation). The kernel validates
the declaration and file presence; it does not dispatch a generic state engine. Other tools keep
`protocol = "none"`. There is no state tool and no session lifecycle.

## Startup order and view

Startup order is explicit per-command metadata, not derived from canonical tool order, and there
is no `startup = true` flag:

```toml
[[commands]]
path = ["..."]
summary = "..."
mutates = false
startup_order = 30      # optional positive integer; presence means a startup obligation
```

- `startup_order` is allowed only on static `[[commands]]` in `tool.toml`. Presence makes the
  command a startup obligation. It must be a positive integer, not a boolean. Values are
  globally unique across all tool manifests and kernel-owned steps; gaps of 10 are recommended
  and not enforced. The shared kernel validates disabled optional tool manifests too, though
  this template ships none. A collision names the conflicting owner.
- A startup command takes no required params (optional params with defaults are allowed) and
  must not require a session (`requires_session = false`; knowledge has no session lifecycle or
  session-gated commands). `mutates` may be true only for a safe cache-writing command;
  currently `update notice` writes only `tmp/cache/update/notice.toml`.
- Dynamic commands from `extra_commands` cannot declare `startup_order` (kernel discovery rejects
  them), and a `protocol.toml` command cannot declare it (`STARTUP-1` reports it). Kernel
  discovery validates static declarations before dispatch: an invalid or colliding value makes
  ordinary dispatched commands fail with exit 2 (`--version` and `version` are handled before
  discovery). `STARTUP-1` also checks the static declaration rules and kernel-step collisions.
- The kernel owns startup steps that have no manifest (`spec`, order 40, summary "Show enabled
  commands for this instance.", owner `tools/README.md#start`) in
  `KERNEL_STARTUP_STEPS`. `check` declares its root command at order 30 in its own manifest.
  Current knowledge order: 30 `check`, 40 `spec` (kernel-owned), 50 `update notice`. `library`
  and `figures` have no startup command. This README's [Start](#start) is the kernel `spec`
  step's owner `## Start`.
- `python tools/tools.py startup` is the generated, read-only root view: no arguments, runs no
  tool command or handler (discovery still imports tool modules and calls their
  `extra_commands(ctx)` where defined), prints the steps in ascending numeric order with order,
  copyable command, step summary and owner pointer (`tools/<name>/README.md#start` for tool
  commands; `tools/README.md#start` for `spec`). The summary comes from the command manifest for
  tool steps and from `KERNEL_STARTUP_STEPS` for the kernel `spec` step. Root `--help` still
  lists tools only; `startup` is a view, not a tool. The startup view is the sole ordered
  startup contract.
- `spec` remains the capability inventory and is unchanged: no `spec.startup`, and no `startup`
  or `startup_order` field in its commands. The manifest is the source for machine consumers.
- Every tool declaring a startup command must have a `## Start` section in its owner README, and
  every kernel-owned startup step's owner document must have one (`tools/README.md#start` for
  `spec`); `STARTUP-2` checks both. Each owner document owns the step's procedure and failure
  response. `ROUTE-4` checks that the numbered AGENTS Start step contains
  `python tools/tools.py startup` and "ascending order". The AGENTS boot is fixed at three
  steps: tool steps use their owner README `## Start`, and the kernel `spec` step is described
  in `tools/README.md`; conditional procedures live in Work or owner READMEs. This template has
  no handbook route, so there is no workspace `ROUTE-3` clause.
- TOML field order is not normative. A new field sits near its command flags where the owner
  reads it best; only semantic arrays/tables and config order are authoritative. `[tools.update]`
  keeps its locked field order
  ([ADR 0020](../docs/decisions/0020-bound-update-retries-with-an-invocation-deadline.md));
  there is no role-order normalization, `docs/reference/toml.md` or field-order check.
- Decision: [ADR 0021](../docs/decisions/0021-explicit-startup-order.md).

## Entry contract

A tool module exports:

- `HANDLERS: dict[tuple[str, ...], callable]` — static command handlers;
- `check(ctx) -> list[str]` — optional, read-only area checks;
- `extra_commands(ctx)` — optional, only for a fixed engine with adapter-discovered commands; no
  current tool uses it.

A command receives `(ctx, argv)` and returns an exit code. A handler that mutates must say so in
its manifest. The tool's README owns its exact grammar and refusals; `--help` and
`python tools/tools.py spec` own the printed surface.

## Boundaries

- **Runtime rule.** The root is supplied to the kernel, never read from a module global. A tool or
  check derives workspace/vault paths from `ctx.root`, host services from `ctx.host`, and config
  from `ctx.config` at call time. `Path(__file__)` locates code and code-owned assets only. Never
  add module-level `ROOT`, `VAULT`, `LIBRARY`, `FIGURES`, `TMP_ROOT`, `CACHE_ROOT`, host, config
  or record-cache globals; use `ctx.path()`, `ctx.now_stamp()`, `ctx.now_utc()`, `ctx.new_id(...)`
  and `ctx.host.fs`. Imported code may be cached by source content; mutable data and manifests are
  read fresh. The root-bound runtime is [ADR 0017](../docs/decisions/0017-inject-the-knowledge-root-and-run-tests-in-process.md).
- A tool may use `tools/lib.py` and the host through `ctx`; it does not import another tool's
  internals. Shared helpers live in `lib.py`; host ports live in `tools/host/`.
- Workspace facts come from `config.toml`, the owned area and the host ports, not from ambient
  environment variables. Environment lookup may locate an external tool only through a documented
  fallback (for example `DRAWIO_EXE`) or configure a subprocess; it is never a record channel.
- Area rules live in the owning tool's `check(ctx)`. Repository-wide contracts belong under
  `tools/check/checks/`, not in a tool and not in `check.py`.
- A read-only owner check may be exposed for another tool's contract seam rather than reimplemented:
  `library verify` calls `figures.check_record(ctx, id)` through the tool registry before recording
  a verify event. The owner still owns the rule.
- `library` is the only protocol-owning tool: the fixed `knowledge-entry` protocol is declared in
  `tools/library/protocol.toml` and specified by `tools/library/stm.md`. Every other tool declares
  `protocol = "none"`; a new protocol is an architecture decision, not an implementation detail.
- Every shipped tool in this workspace is required. The inherited kernel and check still read the
  `optional` flag and the owner-README `## Enablement` contract, but this workspace has no
  optional tools, no optional-tools policy and no enablement section; do not mark a tool optional
  without that owner decision and the full policy.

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
Canonical tool order is display/ownership order; startup order is separate explicit metadata
([Startup order and view](#startup-order-and-view)).

## Areas and ownership

- The reader-facing content areas live under `vault/`, the Obsidian vault opened directly by the
  owner. It is the authored content directory, not an export or projection: tools write it in
  place. The repository root is the agent workbench; content paths below are repo-relative.
- A tool that has durable records owns one area named after it. `host`, `check` and `update`
  own no area.
- The owner's area classes live in the owning area. `library` owns `vault/library/entries/` (authored
  knowledge entries), `vault/library/catalog/` (generated views) and `vault/library/journal/` (append-only
  editorial events); there is no independent catalog tool and no second state store.
- `figures` owns `vault/figures/`: one instance-owned package per live knowledge entry
  (`vault/figures/<KNW…>/`), holding its generator, PNG/SVG outputs and optional `.drawio` source.
  The area is a separate asset class, not a library projection, and has no lifecycle or catalog.
- Generated views carry a marker and are validated by their owner; no reader edits them.
- A tool's check owns the rules of its area; repository-wide contracts that no single tool owns
  live in `tools/check/`.
- Tools do not import another tool's internals. Shared helpers live in `lib.py`; host ports in
  `tools/host/`.
- Method assets live in `.agents/skills/`; their package contract is checked by
  `tools/check/checks/skills.py`. A skill never owns records or enables a tool.

## Output contract

Every CLI line a tool or check prints follows the [tool output contract](../docs/reference/output-contract.md)
(ADR 0019). It is an interface, not a style suggestion, and it has no legacy exception list:

- stdout is the answer; stderr is why there is no answer. Exit 0 means the command produced its
  result, 1 a negative verdict (findings and summary on stdout), 2 that it could not produce a
  result and 3 a policy or state refusal.
- A one-line event uses `<scope>: <event> [(<qualifier>)] [; <next step>]`: one scope colon
  (`library:`, `figures:`, or `<tool> <command>:` for a command-level verdict), lowercase
  event, a parenthesised qualifier, at most one next step with commands in backticks, no
  trailing period and ASCII `->`. The kernel writes the root command prefix `knowledge:` once;
  a tool never includes it.
- Structured formats are not event lines: check findings keep `path: CODE message: detail`,
  check summaries end the report (`check:`, `library check:`, `figures check:`), label blocks
  use lowercase aligned keys, `library list` and views keep their own layout, `library search
  --json` stays pure JSON on stdout and `library new` prints only its bare ID. Invalid library
  data is reported as findings plus a summary on stdout with exit 1; a search miss is a
  successful empty result (`library search: no matches`, exit 0).
- `figures build` reports per-package failures as event lines on stderr, may print raw
  generator detail after them, and keeps the summary on stdout with exit 1.
- Version surfaces use the release tag with its `v` prefix (`knowledge v0.10.0`,
  `spec.version` `"v0.10.0"`), read through `lib.root_version(path)`.

`update notice` reports a failed check on stderr with exit 2 and stays silent (exit 0) when
`notice = false`; `update status` is the live diagnostic. Failed network git attempts
(including timeouts) are retried silently within `max_retries` and one shared
`total_timeout_seconds` deadline in each update command; the failure line appears only after
those retryable attempts or the deadline are exhausted. Configuration, local-version,
missing-`git`, missing annotated release tag and clone-validation errors are not retried and
report immediately on the first invocation
([ADR 0020](../docs/decisions/0020-bound-update-retries-with-an-invocation-deadline.md)). New
output follows the checklist in the contract and updates its exact-output test and owner
README/example in the same change. The contract applies to both this template and the sibling
workspace template.

## Outputs and caches

Every write has an owner and a deterministic location. The repository root is authored-only: no
tool writes a generated file, cache, probe or log there.

- Durable records and generated views belong to the owning tool's area; its README lists them.
- Regenerable output — cache, probe, log or temporary data — lives under `tmp/cache/<tool>/`;
  scratch work belongs in `tmp/scratch/` and is created through `tmp scratch new`. Tool output
  never goes to the repository root or `tmp/` root.
- A tool cleans transient output in `finally` and reports a cleanup failure with the path; an
  empty cache directory is acceptable, a leftover probe is a problem. `tmp cache clean <tool>` is
  the recovery.
- A tool that writes declares its write locations in its owner README and adds a test that its
  commands leave no residue outside them.

Python bytecode is never written: every tool sets `sys.dont_write_bytecode` before importing its
own modules, and the kernel does the same before importing `lib`. A `__pycache__`, `.pytest_cache`
or stray cache outside `tmp/` is a check failure, not an ignore rule.

## Adding a tool

1. Create the directory, manifest, entry module and README. If the tool has a startup
   obligation, declare a unique `startup_order` on that static command and add a `## Start`
   section to the README.
2. Add one handler per static command and `check(ctx)` if the tool owns area rules.
3. If the tool writes anything, declare every write location in its owner README and add a test
   that commands leave no residue outside them: durable output in its area, regenerable output
   under `tmp/cache/<tool>/`.
4. Declare `protocol = "none"`. Only a deliberate design change adds another protocol with its
   paired STM; the fixed `knowledge-entry` protocol stays owned by `library`.
5. Add the tool to the three `## Tools` maps (README, architecture, roles) and to `AGENTS.md`'s
   area table if it owns an area. Add config or prefix rows in canonical order if it has them.
6. Follow the [output contract](../docs/reference/output-contract.md) for every line the tool
   prints; add the exact-output test and the owner README example in the same change.
7. Run `python tools/tools.py spec`, `python tools/tools.py check` and pytest; add a behavior
   test when the new branch can fail.

If the tool needs another tool's internals, the boundary is wrong: move the shared helper into
`lib`, or keep the capability in its owner. A one-off task, a document or a second spelling of an
existing command does not earn a tool.

## Tests

Behavior lives under `tests/`, with unit tests for helpers and tool contracts and integration
tests for CLI behavior. Run `python -B -m pytest -q -n 8` for the full suite; use
`python -B -m pytest -q` for a serial run when debugging one failure or a quick check. Tests
run the kernel in-process by default against a normalized temporary copy; the small `process`
suite exercises the real entry. See [tests/README.md](../tests/README.md).
