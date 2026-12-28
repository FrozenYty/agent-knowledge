# tools — contract

`tools/` holds the workspace's programs. It is source only: no cache belongs here. The design
reasoning is in [`docs/explanation/tool-design.md`](../docs/explanation/tool-design.md); this
page is the local contract a tool change must obey.

## Start

`python tools/tools.py spec` is kernel startup step 40: it prints the enabled command inventory
as JSON and does not execute a command or change the checkout. The ordered startup checklist is
separate: `python tools/tools.py startup` prints the pre-work phase and `python tools/tools.py
finish` prints the closure phase (see [Start and finish lifecycle](#start-and-finish-lifecycle)).
The kernel owns no finish step.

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

`description`, `base_order`, command `startup_order`, command `finish_order` and command params
are optional.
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

## Start and finish lifecycle

Startup is the unconditional pre-work phase; Finish is the unconditional pre-report closure
phase. Both are generated, read-only root views with their own order metadata, and they are
distinct views: `startup` never includes finish steps and `finish` never includes startup steps.
The [Start and finish lifecycle](../docs/reference/lifecycle.md) owns phase semantics, admission
tests, the complete current phase tables and the tool-by-tool exclusion rationale; this section
owns the local tool contract and the shared format.

Phase order is explicit per-command metadata, not derived from canonical tool order, and there
is no `startup = true` or `finish = true` flag:

```toml
[[commands]]
path = ["check"]
summary = "Run every check."
mutates = false
startup_order = 30      # optional positive integer; presence means a startup obligation
finish_order = 10       # optional positive integer; independent finish namespace
```

- A static `[[commands]]` entry in `tool.toml` may declare `startup_order` and/or `finish_order`.
  Presence makes the command an obligation in that phase; a command may serve both (only
  `check` does today). There is no phase flag. Each value must be a positive integer, not a
  boolean. Each phase has its own namespace, unique across all tool manifests, disabled optional
  tools (none ship in this template) and kernel-owned steps; gaps are allowed and 10-spaced
  values are recommended. A collision names the conflicting owner.
- A phase command takes no required params (optional params with defaults are allowed) and must
  require no session (`requires_session` is absent or false; this workspace has no session
  lifecycle or session-gated commands). Every finish command must declare `mutates = false`;
  finish is strictly read-only
  over authored files and records. An optional-tool startup command must also declare
  `mutates = false`; this template ships no optional tools. A required-tool startup command may
  write only disposable cache, currently only `update notice`, which writes
  `tmp/cache/update/notice.toml`.
- Orders are allowed only on static `[[commands]]` in `tool.toml`. Dynamic `extra_commands` and
  `protocol.toml` commands cannot declare either order: kernel discovery rejects dynamic
  declarations, and `STARTUP-1`/`FINISH-1` report protocol-manifest declarations. Kernel
  discovery validates static declarations before dispatch: an invalid or colliding value makes
  ordinary dispatched commands fail with exit 2 (`--version` and `version` are handled before
  discovery). `STARTUP-1` and `FINISH-1` also check the static rules and kernel-step collisions
  in-tree.
- The kernel owns startup step `spec` at order 40 (summary "Show enabled commands for this
  instance.", owner `tools/README.md#start`) in `KERNEL_STARTUP_STEPS`. `KERNEL_FINISH_STEPS` is
  empty: there are no kernel-owned finish steps. `check` declares its root command at startup
  order 30 and finish order 10 in `tools/check/tool.toml`. This README's [Start](#start) is the
  kernel `spec` step's owner `## Start`; there is no kernel finish owner today.
- `python tools/tools.py startup` and `python tools/tools.py finish` are generated, read-only root
  views: no arguments, no tool command or handler (discovery still imports tool modules and
  calls their `extra_commands(ctx)` where defined). Each prints the steps in ascending numeric
  order with order, copyable command, summary and owner pointer
  (`tools/<name>/README.md#start` or `#finish`; `tools/README.md#start` for `spec`). The
  [tool output contract](../docs/reference/output-contract.md) owns the exact header, spacing
  and owner lines and shows the default outputs. Root `--help` still lists tools only;
  `startup` and `finish` are views, not tools.
- `spec` remains the capability inventory and is unchanged: no `spec.startup` or `spec.finish`
  array, and no `startup_order` or `finish_order` field in `spec` or command help. The manifests
  are the source for machine consumers; consumers that need an ordered checklist read the
  generated views. There is no footer, no `[tools.*]` phase setting, no phase array and no phase
  STM.
- Current knowledge orders: startup 30 `check`, 40 kernel `spec`, 50 `update notice`; finish 10
  `check`. `library`, `figures`, `host` and `tmp` have no phase command, and this template has
  no optional tools, state or handbook. The shared workspace template uses startup 10
  `state read`, 20 `handbook routes`, 30 `check`, 40 `spec`, 50 `update notice` by default, with
  optional identity rows (`identity read` startup 15, `identity check` finish 30) and optional
  memory rows (`memory list` startup 25, `memory check` finish 20); its default finish is 10
  `check`. The [lifecycle reference](../docs/reference/lifecycle.md) is the full map.
- Every tool declaring a startup command must have a `## Start` section in its owner README, and
  every kernel-owned startup step's owner document must have one (`tools/README.md#start` for
  `spec`); `STARTUP-2` checks both. Every tool declaring a finish command must have a `## Finish`
  section (`FINISH-2`), and any future kernel finish step's owner document would too. Each owner
  document owns the step's procedure and failure response. `ROUTE-4` checks that the numbered
  AGENTS Start step contains `python tools/tools.py startup` and "ascending order"; `ROUTE-5`
  checks that the numbered AGENTS Finish step contains `python tools/tools.py finish` and
  "ascending order". AGENTS Start remains the fixed three-step boot; AGENTS Finish starts with
  the finish view, reads each owner `## Finish`, carries out its steps in ascending order and
  reports failed steps, then keeps the conditional pytest, skill `Done when`, status and
  three-part report rules. This template has no handbook route, so there is no workspace
  `ROUTE-3` clause.
- TOML field order is not normative. A new field sits near its command flags where the owner
  reads it best; only semantic arrays/tables and config order are authoritative. `[tools.update]`
  keeps its locked field order
  ([ADR 0020](../docs/decisions/0020-bound-update-retries-with-an-invocation-deadline.md));
  there is no role-order normalization, `docs/reference/toml.md` or field-order check.
- Decisions: [ADR 0021](../docs/decisions/0021-explicit-startup-order.md) introduced explicit
  startup order and the generated startup view; [ADR 0022](../docs/decisions/0022-two-phase-lifecycle.md)
  adds the symmetric finish view and the two-phase contract.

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
Canonical tool order is display/ownership order; startup and finish order are separate explicit
metadata ([Start and finish lifecycle](#start-and-finish-lifecycle)).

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
  Generated Markdown presentation follows the [view format](../docs/reference/view-format.md):
  record inventory/index views are tables, the knowledge `contents` and topic views stay
  narrative lists, stable ledgers keep their existing headers and command output keeps its own
  layout. Cell escaping is shared through `lib.table_cell` (plain text), `lib.table_markup`
  (preformatted link/bold cells) and `lib.table_row`.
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
  use lowercase aligned keys, `library list` keeps its command layout, `library search --json`
  stays pure JSON on stdout and `library new` prints only its bare ID. Generated Markdown views
  follow the [view format](../docs/reference/view-format.md); `library search` human hits and
  help keep their own layout. Invalid library data is reported as findings plus a summary on
  stdout with exit 1; a search miss is a successful empty result (`library search: no matches`,
  exit 0).
- `figures build` reports per-package failures as event lines on stderr, may print raw
  generator detail after them, and keeps the summary on stdout with exit 1.
- Version surfaces use the release tag with its `v` prefix (`knowledge v0.13.0`,
  `spec.version` `"v0.13.0"`), read through `lib.root_version(path)`.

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

1. Create the directory, manifest, entry module and README. If the tool has a startup or finish
   obligation, run the [lifecycle admission tests](../docs/reference/lifecycle.md), declare a
   unique `startup_order` and/or `finish_order` on that static command, and add the matching
   `## Start` and/or `## Finish` section to the README. Finish commands and optional-tool
   startup commands must be read-only.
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
7. Run `python tools/tools.py spec`, `python tools/tools.py startup`,
   `python tools/tools.py finish`, `python tools/tools.py check` and pytest; add a behavior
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
