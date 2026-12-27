# 0019 — Adopt a tool output contract

- **Status:** Accepted
- **Date:** 2026-12-27
- **Supersedes:** —
- **Superseded by:** —

> Amends the notice cache, retry, silent-failure and Start clauses of
> [ADR 0018](0018-add-a-cached-update-notice.md); section 4 records the accepted reliability
> revision.
>
> Amends the release-flow note in
> [ADR 0007](0007-template-releases-use-annotated-tags-and-update-snapshots.md) only where it
> describes the notice: the release, snapshot, merge-ownership and offline-`check` rules remain.
>
> Records the shared version-display rule: knowledge already printed the `v`-prefixed tag
> (`knowledge v0.7.0`, `spec.version` `"v0.7.0"`); there was no separate knowledge
> version-display ADR, so the rule is stated here and in the
> [tool output contract](../reference/output-contract.md).
>
> Amended by [ADR 0020](0020-bound-update-retries-with-an-invocation-deadline.md): update network
> retry and invocation-deadline timing/config are added (`max_retries`, `total_timeout_seconds`).
> The output contract, notice cache, commands and Start instruction are unchanged.
>
> Amended by [ADR 0021](0021-explicit-startup-order.md): the Start-instruction clause is amended.
> AGENTS Start now runs the generated `startup` view; tool steps use their owner README
> `## Start`, and `tools/update/README.md` `## Start` owns the notice response rules. The
> statement above that the Start instruction is unchanged no longer describes the current Start
> contract; the output contract itself is unchanged.
>
> Amended by [ADR 0022](0022-two-phase-lifecycle.md): the root-view documentation now covers the
> symmetric `finish` view as well as `startup`. Streams, exit codes, event grammar, structured
> formats and version display are unchanged.

## Context

Every CLI line printed by this template and its sibling agent-workspace template is something
an owner, an agent or a script reads and acts on: library and figure actions, notices, lists,
status blocks, check findings and diagnostics. That text is an interface, yet no document owned
it. The templates forked, grew organically and drifted: the root command doubled in unknown
tool/command errors, library list and search reported invalid data on stderr while verify
reported its verdict on stdout, `figures build` split per-package errors on stderr from summary
on stdout, library transitions used a Unicode arrow, `library check` dropped its note count on
failure, and several actions lacked the tool scope their neighbours used. Tests pinned the
incidental wording, so the gates stayed green.

The fix is not a longer exception list. Output is the CLI interface: derive a small contract
from established command-line conventions and apply it to every line in both templates. The
normative syntax and examples live in the [tool output contract](../reference/output-contract.md);
this ADR records why that contract exists, the three invariants and the decisions behind it.

The conventions are taken from the [POSIX Utility Conventions](https://pubs.opengroup.org/onlinepubs/9699919799/basedefs/V1_chap12.html)
(primary output on stdout, diagnostics on stderr, exit status 0 for success and greater than 0
for failure), the GNU Coding Standards' [Program Behavior](https://www.gnu.org/prep/standards/html_node/Program-Behavior.html)
(error messages identify the program, go to stderr and exit nonzero), the
[Command Line Interface Guidelines](https://clig.dev/) (stdout is primary output, stderr is
messages/logs/errors; consistency; human-first but scriptable) and
[12 Factor CLI Apps](https://medium.com/@jdxcode/12-factor-cli-apps-dd3c227a0e46) (human-readable
default plus explicit machine formats).

This template is one line with the workspace template: v0.8.0 carries the same contract and
the same update-notice reliability revision as workspace v0.5.0. Output is the only knowledge
surface changed by this decision; entries, the journal, the vault layout, figure packages,
catalog bytes and record formats stay as they are.

## Decision

### 1. Three invariants and one event grammar

The contract has three invariants; the first is the stream/exit interface, the second is the
event grammar, and the third keeps structured formats out of that grammar.

**Invariant 1 — stream and exit code are the interface.**

| Outcome | stdout | stderr | exit |
|---|---|---|---:|
| command produced its result: action, no-op, notice, list/status, check report, help/version | result | empty | 0 |
| command produced a negative verdict: check problems, verify/build failure, invalid data reported as findings | findings + summary | raw per-item failure detail only where a batch command needs it | 1 |
| command could not produce a result: usage, configuration, environment/network, I/O, missing record, unexpected error | empty | one diagnostic | 2 |
| policy or state refusal | empty | one diagnostic | 3 |

stdout is the answer; stderr is why there is no answer. `library check`, `figures check` and
`check` findings are the answer to "what is wrong with this tree": stdout, exit 1. Invalid
library data found by `library list` or `library search` is reported the same way, as findings
plus a summary, with no partial rows or search output. "Nothing matched" is a successful empty
result: `library search: no matches`, stdout, exit 0, not a failed probe. `figures build`
reports a negative verdict as its summary on stdout with exit 1, with per-item failure events
and raw generator detail on stderr. `update notice` exits 2 when it cannot check;
`notice = false` is an intentional silent no-op. No ANSI, prompts, progress bars or stack
traces appear in normal output.

**Invariant 2 — every one-line event uses one grammar.**

```text
<scope>: <event> [(<qualifier>)] [; <next step>]
```

`scope` is the manifest tool name (`library:`, `figures:`, `update:`) or, for a command-level
verdict or diagnostic, `<tool> <command>:` (`library verify:`, `library search:`,
`figures build:`); only the kernel's error wrapper writes the root command
`knowledge:`, once. The event starts lowercase (a past-tense verb or a state clause); the
qualifier/reason is parenthesised, never a second prose colon; at most one `; <next step>`
follows, with commands in backticks; one line, no trailing period, ASCII `->` for transitions.
Runtime IDs and values stay verbatim. Library transitions now use `->` in event lines. Failure
hint reasons are short categories (`network error`, `network timeout`, `source error`,
`local version error`, `configuration error`). Kernel diagnostics keep context chains (`root:
tool command: reason`); those are structured context, not event prose.

**Invariant 3 — structured formats are not event lines.**

- Check findings: `<repo-relative-path>: <CODE> <message>[: <detail>]`, one per line; rule codes
  and their meanings stay. `check` and `library check`/`figures check` end with `check: N
  problem(s)` or `<tool> check: N problem(s)[, M warning(s)][, N note(s)]`; caveats and notes
  precede the summary; exit 1 if there are problems and 0 otherwise. `library check` includes
  the note count whenever notes exist, on success and failure; the no-notes form stays `N
  problem(s)`.
- Label blocks: lowercase aligned keys (`source`, `local version`, `latest version`, `status`,
  ...); `update status` is the model.
- Lists and tables: one record per line, layout owned by the command; empty is a normal result,
  either empty output or a stable `<tool>: <state>` line such as `library: empty` or `figures:
  empty`, exit 0.
- Views and documents: generated catalog Markdown, `library list`, help, `--help`, `spec` JSON
  and `library search --json` keep their own schemas; their Markdown may use `—`, `·` and `→`.
- Machine seams: a command whose product is a new ID (`library new`) prints only that bare ID;
  JSON is stdout with no prose; human-readable output remains the default.
- Batch raw detail: `figures build` may print raw generator output after its per-item event line
  on stderr; its summary stays on stdout and the exit code is 1 on failure.

Ownership follows the same split: the kernel owns root help, tool and command help, `spec`,
`--version`, dispatch errors and the root prefix once. A tool owns its own area's action, info
and failure lines and never includes the root command. Check modules own findings and summaries;
views own their layout.

### 2. No legacy exception list

After the migration there is one contract for tool output in both templates, with no
grandfathered exception register. The structured formats above are first-class formats under
the contract, not deviations from it. Every current CLI event line, diagnostic, check finding
and summary, label block, list empty state, stream and exit code is migrated in the same
release, and the exact-output tests and owner documentation are updated with it. Where a
property can be checked mechanically (root prefix once, known removed forms, ASCII arrows in
event lines, version spelling), a static audit or test may guard it; such a test is
implementation detail, not a second contract.

### 3. Version display uses the release tag

User-facing version surfaces always use the release-tag spelling with `v`: `knowledge v0.8.0`,
`workspace v0.5.0`, `spec.version` `"v0.8.0"` / `"v0.5.0"`. `VERSION`, annotated tags and
`update status` keep the same `v` prefix. `lib.root_version(path)` is the one reader for the
root `VERSION`; there is no bare-SemVer display variant.

Knowledge already printed `knowledge v0.7.0` and `spec.version` `"v0.7.0"`; this rule records
the existing behaviour as the contract for both templates, so no knowledge version surface
changes. [ADR 0007](0007-template-releases-use-annotated-tags-and-update-snapshots.md) remains
the decision that `VERSION` is the single local version record and annotated SemVer tags are the
releases; the workspace template amends its own bare-SemVer display choice in workspace ADR
0042. `--version` remains the fast, tool-free path.

### 4. Update notice reliability is part of the same release

The accepted reliability revision is included in the contract release and amends the notice
cache, retry, silent-failure and Start clauses of
[ADR 0018](0018-add-a-cached-update-notice.md):

- **Cache only successful observations.** `tmp/cache/update/notice.toml` uses schema 2 and
  records only `schema`, `source`, `created_at`, `from_version`, `to_version` and `releases`.
  The older `result` field and error-record variant are removed; the schema-1 cache written by
  v0.7.0 is treated as unusable and refreshed. A failed check writes nothing and leaves an
  existing cache untouched, so the next invocation retries immediately. There is no negative
  cache and no `notice_retry_minutes` setting.
- **A known update stays visible.** When the cache has `local == from_version` and
  `from_version < to_version`, the update line prints from cache regardless of age, source
  availability or network. `notice_ttl_hours` is the refresh interval for up-to-date or ahead
  observations, not a suppressor of a known update.
- **A failed check is visible.** When `update notice` cannot produce its result, it prints the
  failure hint on stderr and exits 2; the exact line is
  ``update: check failed (<category>); will retry on next invocation; run `python tools/tools.py update status` for details``.
  `notice = false` remains an intentional silent no-op with exit 0; a successful check with no
  update is silent exit 0; a known update is stdout exit 0. `update status` remains the live
  diagnostic with raw detail (stderr, exit 2).
- **The Start instruction handles both streams.** `AGENTS.md` tells the agent to read stdout for
  a known update and ask the owner before inspecting or applying it. On the stderr
  `update: check failed` line the agent tells the owner that the check failed, does not report
  the checkout as up to date, and continues the task. It does not run `update status`
  automatically; the owner can ask for it.
- **Timing stays explicit.** `[tools.update]` keeps `notice`, `notice_ttl_hours` (24),
  `notice_timeout_seconds` (10) and `git_timeout_seconds` (120). An old config that still has
  `notice_retry_minutes` keeps working; the field is ignored. `check` stays offline and validates
  the remaining fields.

The rules above are the reliability half of the same tag: knowledge v0.8.0 and workspace
v0.5.0. No multi-channel fallback, in-call retry, `update plan`, auto-download/apply or
harness plugin is added.

### 5. Scope, migration and enforcement

In scope: every CLI event line (action, no-op, notice, failure, refusal), every diagnostic and
root-prefix fix, check findings and summaries, label blocks and list/table empty states, stream
and exit-code placement, and the docs, AGENTS, owner READMEs, examples and exact-output tests
that describe or pin them. For this template that includes `library` list/search/verify/check
findings and empty results, `figures build` streams, library action arrows and the update
notice's failure path.

Out of scope: record formats, the vault layout, generated catalog bytes, journal rows, JSON
keys and schemas (`spec`, `library search --json`), check rule codes and finding semantics,
ID/path/time formats, data ownership, write locations, and command paths or flags except where
a reliability or stream decision above changes them. No product feature is added beyond the
accepted notice reliability revision.

The migration is one release in both templates: knowledge v0.8.0 and workspace v0.5.0. Output
changes are breaking for callers and scripts, so they are called out in the release notes and
the compatibility guidance; no compatibility mode or legacy output flag is added. Existing
vaults take the template-owned files and merge the changed `[tools.update]` settings; no
entry, journal, figure package, catalog or record migration is needed. Every new or changed
output line updates its exact-output test and owner README/example in the same change.

## Rationale

- Output is the part of the tool a caller consumes. Once stdout, stderr, exit status and line
  shape are relied on by an owner, an agent or a script, changing them is an interface change.
  No document owning it is what allowed contradictory streams, missing summaries and a Unicode
  arrow to survive in one tool family.
- Unix and modern CLI conventions already answer the hardest cases: primary output on stdout,
  diagnostics on stderr, nonzero exits for failure. The three invariants are a small local
  reading of those conventions that fits a checkout-run knowledge template; the detailed syntax
  lives on one normative page instead of being repeated or contradicted in several READMEs.
- Structured formats are answers too. Forcing check findings (`path: CODE message: detail`),
  JSON, help, `library list` and generated views through the event grammar would destroy useful
  structure; making them first-class formats keeps the grammar one line and the machine seams
  stable. `library search --json` remains the machine contract of
  [ADR 0014](0014-search-is-a-read-only-library-command.md); only its human-readable no-match
  line changes to the successful empty result `library search: no matches`.
- One migration with no legacy register is simpler than a shrinking exception list. An
  exception list becomes a second style guide and invites new code to copy the old forms; a
  complete migration gives every tool the same model and lets exact tests enforce it. The cost
  is a breaking release, called out as such.
- Knowledge already uses the `v` tag spelling, so recording it as the shared rule costs nothing
  here and removes the workspace's bare-SemVer variant. `VERSION` remains the one local version
  record; one reader, `lib.root_version(path)`, keeps every surface aligned.
- Negative caching turned one network failure into an hour of silence. Caching only successful
  observations, keeping a known update visible, and reporting a failed check on stderr with
  exit 2 make the notice simple and honest: a check that did not happen is not an "up to date"
  result. The agent can tell the owner about a failure without running another network call.
- Combining the reliability revision and the contract migration in one tag avoids two
  consecutive output-breaking releases and leaves one coherent release to document, test and
  sync.

## Consequences

- CLI output is a breaking interface in knowledge v0.8.0 and workspace v0.5.0. Scripts and tests
  that matched old strings, read invalid-data findings from stderr, treated exit 1 as "nothing
  matched", expected `library list` partial rows on invalid data, or counted a dropped note in
  `library check` must be updated. No compatibility flag is provided.
- Every knowledge tool and check is migrated in the same release: event lines follow one
  grammar, `library list`/`search` invalid data is findings plus summary on stdout with exit 1,
  `library search` no match is `library search: no matches` on stdout with exit 0, `figures
  build` per-item failures stay on stderr with the summary on stdout and exit 1, library
  transitions use ASCII `->`, and `library check` reports the note count when notes exist.
  Check rule codes, JSON schemas, generated catalog bytes and record formats keep their
  meaning; `library verify` findings and summaries are unchanged apart from the shared grammar.
- `--version`, `spec.version` and `update status` keep the `v`-prefixed tag; `VERSION` and tags
  are unchanged. No knowledge version surface changes.
- `update notice` writes a success-only schema-2 cache. The v0.7.0 schema-1 cache and any
  `notice_retry_minutes` setting in a local config are ignored; the disposable cache refreshes
  on the next successful check. A failed check now writes one stderr line and exits 2 instead
  of printing nothing; `AGENTS.md` Start tells the agent to report the failure, not to claim the
  checkout is up to date, and not to run `update status` unless the owner asks. `notice = false`
  stays silent.
- The exact-output suite grows and owner README examples change, and the docs router gains the
  output-contract reference. `check` gains no network dependency and
  remains offline; the contract page and ADR are template-owned docs.
- No new tool, area, protocol, state, record field, config key or command is added by the
  contract itself; the only config change is the removal of `notice_retry_minutes`.

## Revisit when

- a new output class does not fit the three invariants (for example streaming, a progress
  protocol, binary output or interactive prompts);
- color, localization or a machine-readable default format is requested; that needs a designed
  opt-in, not an exception to the stream rule;
- a second caller needs a structured version object or numeric SemVer rather than the display
  string; add a structured field instead of restoring a display variant;
- the library search JSON shape or another machine contract needs a versioned schema separate
  from the human-readable grammar;
- output is consumed by a shared server or untrusted workspace, where the current
  trusted-checkout assumptions no longer hold;
- a harness adapter can inject notices at session start, or real sessions justify an in-call
  retry, a second discovery channel, or a read-only `update plan`;
- the static output guards become brittle enough that they test prose rather than contract
  properties; narrow them to the interface properties or remove them in favour of exact-output
  tests.
