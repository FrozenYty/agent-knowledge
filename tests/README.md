# tests — reference behavior suite

This directory is the development-time behavior suite for the reference knowledge template. It is
not a tool, is not discovered by the kernel, and is not part of a configured vault. A configured
vault can run it against a normalized temporary copy; see
[ADR 0017](../docs/decisions/0017-inject-the-knowledge-root-and-run-tests-in-process.md) for the
root-bound, in-process rule. CLI output is part of the tested interface: the
[tool output contract](../docs/reference/output-contract.md) is normative, and exact-output
tests assert its stream, exit and line-shape properties.

## The two gates

```text
python tools/tools.py check   the current checkout; local; no pytest dependency
python -B -m pytest -q -n 8   reference behavior in normalized temporary copies
```

`check` verifies the current checkout's structure and contracts, including its vault and figure
packages. `pytest` verifies what the root-bound kernel does in a reference tree: the fixture
builds one normalized temporary baseline per pytest worker and resets its exact bytes before and
after every test. Tools, tests, docs and skills remain as checked out. The fixture never writes to
the real checkout.

The baseline before root injection took 192.85 s for 139 tests. On the implementation host the
current suite (212 passed) took 18.38 s in warm `-n 8` runs; the coverage run took
19.70 s at 84.30% total coverage (floor 75%). The v0.10.0 release measured 193 passed in
23.23 s, with 26.90 s coverage at 84.16%; the v0.6.0 release measured 148 passed in 21.90 s
with 31.53 s coverage at 82.97%. `-n` is optional: a serial run gives the same
results and is useful when debugging one failure. On a 32-thread host `-n auto` oversubscribed
and was slower; `-n 8` is the local recommendation. CI uses `-n auto` for its smaller runners
and always runs the full suite.

## Runtime: one root-bound kernel, in-process by default

`tests/support.py` is the test adapter. It imports `Kernel` and exposes the existing `Result`
shape:

```python
from tests.support import run_ws

def test_library_list(workspace):
    result = run_ws(workspace, "library", "list")
    assert result.ok
```

- `run_ws(root, *args, session=None, env=None, real_cli=False, cwd=None)` runs
  `Kernel(root).run(args)` **in the pytest process** by default and captures stdout/stderr into
  `Result`. `session` is accepted for source compatibility and ignored (knowledge has no session
  lifecycle). `env` applies only to a real child process; the parent environment and cwd are
  never mutated.
- `real_cli=True` starts a real `python -B tools/tools.py ...` process from `cwd` (default the
  supplied root). It is reserved for the small process-contract suite.
- `workspace` remains a `Path`: the worker's normalized baseline. `ReferenceWorkspace` restores
  baseline bytes and removes files/directories added by the previous test before and after each
  test. `tmp_path` remains per-test for independent data. A fresh `Kernel` is created per call;
  config, manifests, vault records and contracts are re-read each time. Imported code is keyed by
  source content, never workspace data.

Tool code must stay root-agnostic for this to work: mutable contracts and data come from
`ctx.root`, never from `Path(__file__)` or a module-level path. See `tools/README.md`.

## Instance data and the fixture

`copy_workspace` creates a normalized empty reference vault:

- `vault/library/entries/`, `vault/library/journal/`, `vault/figures/` are cleared;
  `vault/library/catalog/` is regenerated from the empty library with `library index`.
- The checkout is copied without `.github/`, `tmp/`, `.obsidian/` and `.trash/`. `tests/` is
  kept because `AGENTS.md`, the docs router and the tools contract link into this file;
  `tmp_path` remains per-test.
- Each pytest worker owns its baseline and resets it before and after every test; tests within a
  worker run serially, so state never crosses a test. `copy_workspace` still creates independent
  roots for tests that need them. No hardlink copy of mutable files is used.

Tests must not assume the live vault's entries or configuration; a test that needs a record
creates it explicitly through the owning command in its temporary copy.

## Layout

```text
tests/unit/           pure helpers, contract units and static runtime checks; no workspace copy
tests/integration/    kernel/tool behavior against a temporary workspace; in-process by default
```

`tests/integration/test_process_contract.py` is the real-process suite: actual entry,
`--version` without tool discovery, cwd independence, exit status/stdio and a representative
in-process/real parity matrix for successes and failures (including no writes); `startup` and
`finish` are part of the read-only success parity set.
`tests/integration/test_runtime_isolation.py` proves two roots do not share data or
configuration, world changes are visible on the next invocation and cwd/env do not leak.
`tests/unit/test_runtime_contract.py` statically forbids the old root/host/config globals.

`tests/integration/test_startup.py` covers both lifecycle contracts and generated views:
the exact knowledge startup and finish checklists (startup 30 `check`, 40 `spec`, 50
`update notice`; finish 10 `check`), ascending numeric order from `startup_order`/`finish_order`
rather than canonical tool order, both views and their order fields absent from `spec`,
invalid declarations failing kernel discovery with exit 2 (zero, negative or boolean values,
phase collisions, required params, session requirement, forbidden finish mutations),
duplicate static command paths rejected within one tool, argument refusal, `ROUTE-4` and
`ROUTE-5` requiring the literal startup/finish commands and "ascending order" in numbered
AGENTS Start/Finish steps, and the `STARTUP-2`/`FINISH-2` owner README failures. It also covers
the protocol-manifest `startup_order`/`finish_order` findings through aggregate `check`
(`STARTUP-1`/`FINISH-1`); both rules also require the kernel-step owner document
`tools/README.md` to have `## Start`.

Generated-view format tests in `tests/integration/test_library.py` cover the catalog index
Verified/Drafts/Topics tables, terms aliases table, title escaping, and the unchanged
summary-preserving list form of contents and topic pages; `tests/integration/test_tmp.py`
covers code-formatted tmp IDs, pipe escaping and the empty marker; `tests/unit/test_view_table.py`
checks the shared cell/row helper. See [generated view formats](../docs/reference/view-format.md).

`tests/integration/test_update.py` also covers the update notice: notice output and cache shape,
the success-only schema-2 cache, fresh-cache reads, local-version transitions, prerelease
labelling, sticky known updates beyond TTL, failure-no-write with retry on the next invocation,
the failure hint on stderr with exit 2, corrupt/source-mismatched/old-schema cache, disabled
and old-config defaults (including an ignored `notice_retry_minutes`), invalid config
validation and timeout plumbing. It also covers retry/deadline behavior: `max_retries` extra
attempts (0 disables them), any failed attempt including a timeout being retryable, the fixed
silent 1 s pause, one shared `total_timeout_seconds` budget across download `ls-remote` and
clones, deadline exhaustion with `network operation timed out after <N>s` and the notice
`network timeout` category, partial-clone cleanup, commit/VERSION validation not retried, and
`max_retries`/`total_timeout_seconds` config validation. Real `git` is exercised only against
local bare repositories created in `tmp_path`; no test contacts the network.

Exact-output assertions follow the [tool output contract](../docs/reference/output-contract.md):
library and figure results and check findings on stdout, diagnostics and `update: check failed`
on stderr, exit codes 0/1/2/3, one scope colon on event lines, no trailing period or Unicode
arrow, check summaries on stdout, and the `v`-prefixed version surfaces. Where possible, assert
the contract property (scope, stream, exit, prefix) rather than incidental prose.

The rest of the suite does not spawn a CLI process. External commands that are part of a tool's
behavior — `git` for `update`, the figure generator for `figures build` — remain real processes.

Markers:

```text
process    real tools/tools.py subprocess contract
```

## Coverage

CI runs the full suite under pytest-cov:

```text
python -B -m pytest -q -n auto --cov=tools --cov=tmp/cache/pytest/tmp \
  --cov-config=tests/coverage.ini --cov-report=term-missing
```

`tests/coverage.ini` maps both repository `tools/` and the temporary copy's tool code onto the
same source tree and enforces the 75% floor. Real subprocess entry code (`tools/tools.py`) is
not measured by pytest-cov; the root-bound kernel is. Coverage is a maintenance signal, not a
substitute for a failing behavior test or `check`.

## Rules

- Use `run_ws(..., real_cli=True)` only for the process boundary; do not spawn a CLI process for
  every assertion.
- Keep the fixture root isolated: all writes stay under the temporary root or `tmp_path`; never
  run a mutating command against the real checkout in a test.
- Do not depend on test order, generated IDs, exact timestamps or whole-file snapshots when an
  observable view, returned ID or check code proves the rule.
- A new branch that can fail gets a focused behavior test; a new tool gets an integration test
  file and its owner README.
- Update notice tests stay offline: use local bare Git repositories under `tmp_path` and never
  query the network or the real template source.
- When CLI output changes, update the exact-output test and the owner README/example in the same
  change. The contract's checklist in
  [the tool output contract](../docs/reference/output-contract.md) is the review list for the
  new line.
