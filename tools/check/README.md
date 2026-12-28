# check — aggregate workspace gate

`check` is the workspace's green gate. It owns no area, no record and no state machine; it
aggregates the checks exported by every tool and owns the repository-level contracts that no
single tool owns.

## Start

`check` is startup step 30: run `python tools/tools.py check` as the baseline before changing
anything, so a pre-existing failure is not attributed to your work. Read findings on stdout and
name any remaining problem by path and cause; a red `check` is not done at Finish either. The
gate is read-only over authored files and records; its only writes are ephemeral host probes
and the command's own output. It is offline and never runs an update check. A failed startup step
is reported to the owner and followed in this README; do not skip it or claim success.

## Finish

`check` is finish step 10: `python tools/tools.py finish` includes
`python tools/tools.py check` as its first step, so a finish view is never empty in this
template. Run the finish view before reporting as the final closure gate over the current tree;
read findings on stdout, report a failed finish step to the owner and follow this README, and
name any remaining problem by path and cause. The gate remains read-only over authored files and
records; its ephemeral host probe and command output are unchanged. A red `check` is not done.

## Shape

```text
tools/check/
├── tool.toml
├── check.py          aggregate runner
├── checks/
│   ├── architecture.py  tool tables, owner docs and config order
│   ├── cache.py         bytecode and cache placement
│   ├── docs.py          docs layout, router, how-to and ADR contracts
│   ├── links.py         authored relative links
│   └── skills.py        `.agents/skills` package contract
└── README.md
```

`tool.toml` declares `protocol = "none"`: check has no persistent state or lifecycle.

## What it checks

- every discovered tool's exported `check(ctx)` result (`CHECK-1`/`CHECK-2` on a broken check),
  including each owner's generated-view comparison against a fresh render (`VIEW-1`…`VIEW-4`
  for the catalog, `GEN-1` for `tmp/index.md`); generated Markdown views follow the
  [view format](../../docs/reference/view-format.md) and `check` never rewrites a view;
- the docs layout, page H1s, English artifact language, ADR numbering and supersession links;
- docs/router navigation: `ROUTE-1` every how-to page is named in the router, `ROUTE-2` the root
   README links the router, `ROUTE-4` the AGENTS Start section has a numbered step containing
   `python tools/tools.py startup` that requires the ascending order shown, and `ROUTE-5` the
   AGENTS Finish section has a numbered step containing `python tools/tools.py finish` that
   requires the ascending order shown;
- the startup contract: `STARTUP-1` checks the static `startup_order` declarations: positive
   integers (not booleans), unique across tool manifests and kernel-owned steps, with no required
   params and no required session, and no `startup_order` in any `protocol.toml` command
   (tool.toml commands only); kernel discovery rejects invalid or colliding declarations—including
   a dynamic `extra_commands` declaration—with exit 2 before dispatch; `STARTUP-2` checks that
   every tool declaring a startup command has a `## Start` section in its owner README and that
   the owner document of every kernel-owned startup step (currently `tools/README.md`) has one;
- the finish contract: `FINISH-1` checks static `finish_order` declarations with the same
   positive-integer, per-phase uniqueness (tool manifests and kernel-owned steps), no-required-params
   and no-session rules, adds that every finish command has `mutates = false`, and rejects
   `finish_order` in protocol manifests; `FINISH-2` checks that every tool declaring a finish
   command has a `## Finish` section in its owner README and that any kernel-owned finish step's
   owner document has one (none currently). `AGENTS.md` Finish runs the generated view and
   carries out its steps in ascending order; `STARTUP-1` would reject mutation on an optional
   tool's startup command, though this template ships no optional tools;
- Python bytecode and tool caches outside `tmp/`;
- authored relative Markdown links: target exists and stays inside the repository;
- the `.agents/skills` package contract: frontmatter, required sections/order, resource tables,
  resource links stay inside the skill, English body, no fill placeholders;
- the tool order contract: `ARCH-1` checks the `## Tools` tables in architecture, README and
  roles (membership, order and required claims); `ARCH-2` checks every tool has an owner
  README; `ARCH-3` checks `[tools.<name>]` and `[ids.prefixes]` in `config.toml` (known names
  and canonical order).

A broken tool check does not hide the remaining checks. The gate is read-only over authored
files and records; the only writes are ephemeral host probes and the command's own output.
It consumes **problems only**: `library check` also prints readiness notes for drafts and
`changed since verified` notes, but those are deliberately visible only through the owning
command; the aggregate gate fails only on problems. Verified readiness failures, stale views,
journal/protocol errors and other problems still surface here through `library.check(ctx)`.

## Command

```text
python tools/tools.py check
```

No arguments. Exit code 0 means all checks passed; exit code 1 means at least one problem was
reported; usage or I/O errors use exit code 2.

## Extending

Add a tool-specific rule in that tool's `check(ctx)`, not in `check.py`. Add a repository-wide
contract under `checks/` only when no single tool owns it.
