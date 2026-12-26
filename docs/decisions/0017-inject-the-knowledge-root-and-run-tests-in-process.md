# 0017 — Inject the knowledge root and run tests in process

- **Status:** Accepted
- **Date:** 2026-12-26
- **Supersedes:** —
- **Superseded by:** —

## Context

The behavior suite copied the checkout for each test and launched a fresh Python process
for every CLI call. The baseline was 139 passed in 192.85 seconds. The tools could not run
against different roots in one process because the workspace root was ambient state:
`lib.ROOT`, `lib.VAULT`, `lib.LIBRARY` and `lib.FIGURES` were module-level paths, the host
had a `_CURRENT` singleton, and the check modules and tools held module-level `DOCS`,
`TOOLS`, `SKILLS`, `TMP_ROOT`, `CACHE_ROOT` and similar constants. `Context` and the host
were already the intended boundary; the globals were the exception.

The design is deliberately narrow: a root-bound kernel, a thin process entry, pure shared
helpers and in-process tests with a small real-process contract. It does not introduce a
separate code root, output/effect frameworks, snapshot semantics or update auto-detection.

## Decision

- **Root-bound runtime.** `tools/kernel.py` defines `Kernel(root)` and the per-invocation
  `Context`. `Kernel` owns config loading, host construction, tool discovery, per-instance
  command registration and dispatch. No workspace root, vault path, host, config or tool
  registry is a module global.
- **Thin entry.** `tools/tools.py` resolves the checkout root and calls `Kernel`; command
  names, output, exit codes and record formats stay unchanged.
- **Pure shared helpers.** `lib.py` keeps pure time/ID/Markdown helpers plus relative names
  (`VAULT_REL`, `LIBRARY_REL`, `FIGURES_REL`, `JOURNAL_REL`); absolute vault paths, config
  loading, host access, timestamps and atomic writes come from `ctx.root`/`ctx.host`.
  `host_core` is root-bound and has no process singleton. `HostUnavailable` remains an
  explicit exception alias; external-command adapters such as `update`'s git runner keep
  their own subprocess plumbing.
- **Tool contract.** Handlers stay `(ctx, argv)` and `check(ctx)` remains. Tools and checks
  derive workspace/vault data from `ctx.root` at call time: entries, journal, catalog,
  figure packages, `chapter.toml`, `protocol.toml`, `stm.md`, `DOCS`/`TOOLS`/`SKILLS` paths.
  `Path(__file__)` locates only code and code-owned assets. The root-bound kernel loads
  code by content so identical tool code serves many temporary roots.
- **In-process tests by default.** `tests/support.py`'s `run_ws` runs `Kernel(root).run` in
  the pytest process and captures stdout/stderr into the existing `Result`; `real_cli=True`
  starts the real entry and is reserved for the process-contract suite. The reference `check`
  and figure/build subprocesses remain real where they exercise another process.
- **Fixture mechanics.** Each pytest worker owns one normalized `ReferenceWorkspace`
  baseline, restored before and after every test; `tmp_path` stays per-test. The normalized
  copy skips `tests/` and `.github/` (knowledge docs do not link into them). Normalization
  clears vault entries/journal/catalog/figures and rebuilds the empty library index once.
  No shared mutable state crosses tests and no hardlink trick is used.
- **Fidelity and scale.** A small real-process suite covers entry, version/help/spec,
  cwd independence, exit/stdio and in-process/real parity; isolation tests cover two roots,
  fresh-world visibility and no cwd/env mutation. `pytest-xdist` and `pytest-cov` are
  test-only dependencies; the CI command runs `pytest -n auto` with coverage over both
  repository and temporary-root tool code.

## Rationale

- `Context` already carried root/config/host; removing the globals makes the tools
  consistent with the host-port design instead of adding a new framework.
- The measured cost was one Python process per command plus a full copy per test. In-process
  kernel execution removes the former; the worker-owned baseline with exact reset removes
  most of the filesystem churn; `-n 8` parallelizes the remaining work.
- A small real-process suite keeps the entrypoint honest while in-process tests cover the
  behavior. The knowledge vault, chapter and figure contracts are unchanged.
- The root seam is the extension point for future adapters; no speculative `ToolTree`,
  output port, effect boundary or snapshot system is added now.

## Consequences

- On the implementation host: the baseline 139 tests took 192.85 s; the implemented suite
  (148 passed) took 21.90–31.53 s with `-n 8` (the coverage run took 31.53 s), at 82.97%
  coverage (floor 75%). Serial in-process runs remain available for debugging and are slower.
- Every tool/check reads root/vault state through context. Future tools must not add
  module-level root/vault/host/config paths.
- Tests keep real vault copies and the real filesystem; tests that edit imported Python
  code need a new process.
- The workspace/vault is trusted code+data. Root injection is not a sandbox; `check` keeps
  its local/hermetic verdict; update auto-detection remains a separate deferred design.
- Full local behavior is parallel; `check` remains the fast local gate; template updates
  use targeted suites and CI full coverage.

## Revisit when

- a shared server must serve untrusted vaults or separate code from workspace data;
- the core is embedded in an asynchronous/long-running adapter needing output streams,
  capabilities or snapshot semantics;
- the fixture copy/reset remains the dominant cost or xdist is unavailable in a required
  environment;
- multiple vaults/writers become a product requirement rather than an adapter choice.
