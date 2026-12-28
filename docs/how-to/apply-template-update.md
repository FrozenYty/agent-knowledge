# Apply a template update

This is the Agent-owned procedure for moving a knowledge workspace to a newer agent-knowledge
release. `update` reports, prints a cached notice and downloads; it never merges, applies, commits
or touches knowledge entries, the journal, the catalog or figure packages. Read
`tools/update/README.md` for the release and cache contract.

## Before you start

- Read `AGENTS.md`, the [architecture](../reference/architecture.md) and
  [tools/update/README.md](../../tools/update/README.md).
- Run `python tools/tools.py update status`. It is read-only and tells you the local and latest
  release. Update releases may be pre-releases; the owner decides whether to take one.
- The `update notice` startup step (order 50; [its owner README `## Start`](../../tools/update/README.md#start)
  owns the response) is a cached hint, not the live answer. A known update prints from cache
  even after `notice_ttl_hours` until the local version changes; an up-to-date observation may be
  refreshed at most that old. Failed network attempts are retried silently first; a
  configuration, local-version, missing-`git` or missing-annotated-release-tag error prints
  `update: check failed (...)` on stderr and exits 2 immediately on the first invocation. If
  retryable network attempts or the shared deadline are exhausted, it also prints that line and
  exits 2; the check did not complete — do not read it as up to date. Continue with `update
  status` for the live answer and raw details (stderr, exit 2) only when the owner asks for
  details or requests this update procedure; a Start-time Agent does not run it automatically.
- If status says `up to date` or `local version is ahead`, there is nothing to download.
- The finish view is the closure checklist. `python tools/tools.py finish` includes `check` at
  order 10; carry out its steps in ascending order and follow each owner README `## Finish`
  before reporting. `check` always runs as that first step.
- Have a clean or understood working tree. Do not start a merge over unrelated edits.
- `update status`, `update notice` and `update download` require `git` on `PATH` and network
  access to the configured source; `check` remains offline. `update notice` is only a cached
  reminder and writes `tmp/cache/update/notice.toml`; it never downloads or applies. Failed
  network git attempts (including timeouts) are retried silently within `max_retries` and one
  shared `total_timeout_seconds` deadline. Configuration, local-version, missing-`git`, missing
  annotated release tag and clone-validation errors are not retried and are reported on the
  first invocation. A deadline stop is `network operation timed out after <N>s` (notice
  category `network timeout`).

## Download the snapshots

```text
python tools/tools.py update download
```

The bundle for a target release is:

```text
tmp/cache/update/<target-release>/
  update.toml
  from/       # the template at your local VERSION
  to/         # the template at the target VERSION
```

`update.toml` records the versions and commits, the releases crossed, changed paths and this
guide. `from/` and `to/` are pristine template snapshots, not your workspace. Your local
checkout is the third tree. No downloaded template code is executed.

`update download` retries failed network attempts (including timeouts) within `max_retries` and
the one `total_timeout_seconds` deadline; download's `ls-remote`, both clones and all retries
share that deadline. A failed/partial clone is removed before its retry; a successful first clone
is kept, and commit/VERSION validation runs once after a successful clone (not retried).

The bundle is a disposable cache. Running download again replaces that target directory;
`python tools/tools.py tmp cache clean update` removes the whole update cache.

## Ownership

Use the local, `from/` and `to/` trees to decide every conflict. A path belongs to one category:

| Category | Paths | Rule |
|---|---|---|
| template-owned | `tools/`, `tests/`, `docs/`, `.agents/skills/`, `.github/`, `README.md`, `AGENTS.md`, `LICENSE`, `.gitattributes`, `.gitignore`, `pytest.ini`, `VERSION` | Take `to/` changes; re-apply local template edits intentionally. `VERSION` is copied last. |
| instance-owned | `config.toml`, `vault/library/entries/`, `vault/library/journal/`, `vault/figures/` | Never overwrite; merge `config.toml` by hand and keep the entries, journal and figure packages. |
| generated | `vault/library/catalog/` | Do not merge or hand-edit. Regenerate with `library index` (or any lifecycle command). |
| local reader state | `vault/.obsidian/`, `vault/.trash/` | Ignore; never merge, overwrite or treat as authored content. |
| local-only | files that exist only because this instance added them | Keep them; take `to/` only if it adds the same path. |

`update` never performs this merge; the table is the policy for the Agent's manual three-way merge,
not an automatic overwrite. Local edits to a template-owned path (for example a skill or a docs
page) are conflicts to inspect and merge by hand: the tool neither preserves nor overwrites them.
Compare the local checkout with `from/` for local edits, and read `update.toml` for `from/`→`to/`
template changes.

`tmp/` is runtime-only and never copied. `vault/library/catalog/` is generated by the library
tool; update snapshots never carry authoritative catalog state for your knowledge.
`vault/library/journal/` is append-only: never replace or merge it with a snapshot, and never
hand-edit it. `vault/figures/` packages are instance-owned assets: keep them and their generator
sources; never copy packages from `to/` or overwrite local figures.

The ownership table and the sections below use the current v0.5 paths. The historical migration
sections for v0.1, v0.2→v0.3 and v0.3→v0.4 describe the paths of those releases; apply their work
first, then the v0.5 vault migration below moves the result under `vault/`.

`config.toml` is instance-owned and merged by hand. If the new release adds a setting, copy the
commented example from `to/config.toml` rather than the whole file. Since v0.3 that is the optional
`[tools.figures]` table: set `drawio` to your local draw.io CLI path, or leave it out and rely on
`DRAWIO_EXE` then `PATH`. Never move a machine path into template code or a figure package.
A missing draw.io CLI fails only a `.drawio` build, never `check` or reading. v0.4 adds no
`config.toml` setting of its own.

`[tools.update]` now has seven fields. Merge `max_retries = 1` and
`total_timeout_seconds = 360` after `git_timeout_seconds` by hand, in that order (and keep your
`source`); the existing `notice`, `notice_ttl_hours` (24), `notice_timeout_seconds` (10) and
`git_timeout_seconds` (120) stay. An older config without the new fields still works with the
code defaults. The template writes all seven explicitly. v0.8.0 retired `notice_retry_minutes`;
remove it if your local config still has it (it is ignored).

## Migrate v0.13 to v0.14

v0.14.0 is the documentation self-sufficiency release. It makes this template's current docs,
output examples and release record describe agent-knowledge only; sibling repositories own their
own versions, releases and contracts. It changes no knowledge entry, journal row, figure
package, record field, config value or protocol:

1. **Merge the template-owned changes.** Take the `to/` versions of the template-owned changes in
   `README.md`, `AGENTS.md`, `docs/`, `tools/README.md` and `tools/update/README.md`, including
   the self-contained lifecycle/view-format/output-contract docs and the updated current-version
   examples and roadmap record. Keep local `config.toml`, entries, journal, catalog, figure
   packages and caches; none is migrated.
2. **Change no configuration or data.** There is no new or changed `[tools.*]` setting, entry
   field, journal event, figure rule, catalog layout, vault layout or cache schema. Do not edit
   entries, the journal or `catalog/`.
3. **Regenerate and check as normal.** Run `python tools/tools.py check` and confirm it exits 0;
   this release changes no generated view format. No entry, config, journal, vault or schema
   migration is required.
4. **Update the version last.** Copy `to/VERSION` (`v0.14.0`) only after the merge and gates pass;
   `--version` and `spec.version` then report `knowledge v0.14.0`.

The migrations below are historical records for earlier releases; apply them in order only if
your checkout is older than the version they start from.

## Migrate v0.12 to v0.13

v0.13.0 was the family-positioning documentation release. It aligned the README family paragraph
with the family's user-global instruction baseline positioning and updated the current-version
examples for `knowledge v0.13.0`. It changes no knowledge entry, journal row, figure package,
record field, config value or protocol:

1. **Merge the template-owned changes.** Take the `to/` versions of the template-owned changes in
   `README.md`, `AGENTS.md`, `docs/`, `tools/README.md` and `tools/update/README.md`, including
   the README family paragraph, the current-version examples and the roadmap record. Keep local
   `config.toml`, entries, journal, catalog, figure packages and caches; none is migrated.
2. **Change no configuration or data.** There is no new or changed `[tools.*]` setting, entry
   field, journal event, figure rule, catalog layout, vault layout or cache schema. Do not edit
   entries, the journal or `catalog/`; `library index` keeps recomputing the views from the same
   entries and journal fold.
3. **Regenerate and check as normal.** Run `python tools/tools.py library index` only when your
   normal lifecycle edits require it; this release changes no generated view format. Run
   `python tools/tools.py check` and confirm it exits 0. No entry, config, journal, vault or
   schema migration is required.
4. **Update the version last.** Copy `to/VERSION` (`v0.13.0`) only after the merge and gates
   pass; `--version` and `spec.version` then report `knowledge v0.13.0`.

## Migrate v0.11 to v0.12

v0.12.0 is the generated-view format release. It turns catalog `index.md` and `terms.md` into
consistent Markdown tables under the [view format](../reference/view-format.md), shares the table
cell grammar and keeps the narrative catalog lists as an explicit exception; it changes no
knowledge entry, journal row, figure package, record field, config value or protocol:

1. **Merge the template-owned changes.** Take the `to/` versions of the template-owned changes in
   `tools/`, `tests/`, `docs/`, `README.md` and `AGENTS.md`, including the `library_views.py` and
   `tmp.py` renderer changes, the shared `lib.table_cell`/`lib.table_markup`/`lib.table_row`
   helpers (catalog link and bold cells use `table_markup`), the new
   [view format](../reference/view-format.md),
   [ADR 0023](../decisions/0023-generated-record-views-are-tables.md) and the format note on
   [ADR 0003](../decisions/0003-library-owns-its-generated-catalog.md), the updated library and
   tmp READMEs and the updated AGENTS Work pointer. Keep local `config.toml`, entries, journal,
   catalog, figure packages and caches; none is migrated.
2. **Change no configuration or data.** There is no new or changed `[tools.*]` setting, entry
   field, journal event, figure rule, catalog layout or cache schema. Do not edit entries, the
   journal or `catalog/` to fit a table; `library index` recomputes the views from the same
   entries and journal fold.
3. **Regenerate the views.** Run the owning commands; do not copy generated files from `to/`
   and do not hand-edit them:

   ```text
   python tools/tools.py library index
   python tools/tools.py tmp index
   ```

   Run `tmp index` unconditionally: a v0.11 header-only `tmp/index.md` (for example after the
   last scratch entry was removed) must be rewritten to the new `- none yet` form, and a missing
   index is created too. `tmp check` compares any existing index with the fresh render.

   `vault/library/catalog/index.md` now renders `| ID | Title | Verified |`,
   `| ID | Title | Updated |` and `| Topic | Verified entries |`; `terms.md` renders
   `| Alias | Verified entries |`; sections without rows keep `- none yet`. `contents.md` and
   `topics/<topic>.md` stay narrative lists (linked title + summary + date) and are not
   converted; `vault/library/journal/events.tsv` and `library list`/`search`, `figures list`,
   help and `spec` output are unchanged. `tmp/index.md` puts the ID in backticks and writes
   `- none yet` when empty. Order, links and counts are unchanged.
4. **Check the new surface.** `python tools/tools.py check` validates the regenerated catalog
   (`VIEW-1`…`VIEW-4`) and `tmp/index.md` (`GEN-1`) against fresh renders and must exit 0. The
   reference suite and exact-output tests were updated for the tables; run the affected library
   and tmp tests. No entry, config, journal or schema migration is required.
5. **Update the version last.** Copy `to/VERSION` (`v0.12.0`) only after the merge and gates
   pass; `--version` and `spec.version` then report `knowledge v0.12.0`.

## Migrate v0.10 to v0.11

v0.11.0 is the two-phase lifecycle release. It adds the symmetric `finish` view, explicit
`finish_order` metadata and owner README `## Finish` sections; it changes no knowledge entry,
journal row, figure package, catalog view, config value or protocol:

1. **Merge the template-owned changes.** Take the `to/` versions of the template-owned changes in
   `tools/`, `tests/`, `docs/`, `README.md` and `AGENTS.md`, including the kernel/view changes,
   `finish_order` on `check`, the [start and finish lifecycle](../reference/lifecycle.md),
   [ADR 0022](../decisions/0022-two-phase-lifecycle.md), the updated AGENTS Start and new Finish
   steps and the owner README `## Start`/`## Finish` sections. Keep local `config.toml`, entries,
   journal, catalog, figure packages and caches; none is migrated.
2. **Change no configuration or data.** `startup_order` and `finish_order` are command metadata
   in `tools/*/tool.toml`; the kernel-owned `spec` step stays in `KERNEL_STARTUP_STEPS` and
   there is no kernel finish step. There is no new `[tools.*]` setting, footer, phase STM, entry
   field, journal event, figure rule, catalog layout or cache schema. Existing `[tools.update]`
   settings and field order stay as they are; do not reorder TOML keys.
3. **Follow the two-phase boot and owner READMEs.** Startup is unchanged: 30 `check`, 40 `spec`,
   50 `update notice`. Finish adds 10 `check`. AGENTS Start keeps its fixed three steps; AGENTS
   Finish begins with `python tools/tools.py finish` and reads each step's owner README
   `## Finish`. Finish is strictly read-only; `update notice` remains the only required mutating
   startup step and writes only its disposable cache. Read the
   [start and finish lifecycle](../reference/lifecycle.md) for admission and the full tables.
4. **Check the new surface.** `spec` is unchanged: it remains the capability inventory with no
   `startup`/`finish` array and no `startup_order`/`finish_order` field; root `--help` still
   lists tools only. `python tools/tools.py check` validates startup and finish declarations
   (`STARTUP-1`/`FINISH-1`, including finish read-only rules, protocol-manifest rejection and
   kernel-step collisions), owner `## Start`/`## Finish` sections (`STARTUP-2`/`FINISH-2`) and
   the AGENTS boots (`ROUTE-4`, `ROUTE-5`); it must exit 0. `library index` is needed only if
   your normal lifecycle edits require it; no record, cache, config or schema migration is
   required.
5. **Update the version last.** Copy `to/VERSION` (`v0.11.0`) only after the merge and gates
   pass; `--version` and `spec.version` then report `knowledge v0.11.0`.

## Migrate v0.9 to v0.10

v0.10.0 is the explicit startup-order release. It adds the generated startup view and boot
contract and startup declarations on existing commands; it changes no knowledge entry, journal
row, figure package, catalog view, config value or protocol:

1. **Merge the template-owned changes.** Take the `to/` versions of the template-owned changes in
   `tools/`, `tests/`, `docs/`, `README.md` and `AGENTS.md`, including the startup-order
   kernel/view, `startup_order` on the `check` and `update` commands,
   [ADR 0021](../decisions/0021-explicit-startup-order.md), the three-step AGENTS Start and the
   owner document `## Start` sections (tool READMEs plus `tools/README.md` for `spec`). Keep
   local `config.toml`, entries, journal, catalog, figure packages and caches; none is migrated.
2. **Change no configuration or data.** `startup_order` is command metadata in
   `tools/*/tool.toml`, and the kernel-owned `spec` step lives in a kernel table; there is no new
   `[tools.*]` setting, entry field, journal event, figure rule, catalog layout or cache schema.
   Existing `[tools.update]` settings and field order stay as they are. No TOML key needs
   reordering: field order is not normative.
3. **Follow the new boot and owner READMEs.** `python tools/tools.py startup` prints the steps
   in ascending order: 30 `check`, 40 `spec`, 50 `update notice`. AGENTS Start keeps only the
   generic boot and the owner README rule; `check` and `update` READMEs own their `## Start`,
   and `tools/README.md` owns the kernel `spec` step's `## Start`. The update-notice response
   rules (ask before inspecting or applying, report a failed check, never auto-run `update
   status`) moved from AGENTS to the update README; AGENTS keeps the generic failed-step rule.
4. **Check the new surface.** `spec` is unchanged: it remains the capability inventory with no
   `startup` array or `startup_order` field. `python tools/tools.py check` validates startup
   declarations (`STARTUP-1`, including protocol-manifest rejection and kernel-step collisions),
   tool and kernel-step owner `## Start` sections (`STARTUP-2`), and the AGENTS boot
   (`ROUTE-4`); it must exit 0. Kernel discovery also rejects duplicate static command paths
   within one tool. `library index` is needed only if your normal lifecycle edits require it;
   no record, cache or schema migration is required.
5. **Update the version last.** Copy `to/VERSION` (`v0.10.0`) only after the merge and gates
   pass; `--version` and `spec.version` then report `knowledge v0.10.0`.

## Migrate v0.8 to v0.9

v0.9.0 is the update retry and invocation-deadline release. It changes update network timing and
configuration, not knowledge records:

1. **Merge the template-owned changes.** Take the `to/` versions of the template-owned `tools/`,
   `tests/`, `docs/`, `.agents/skills/`, `.github/`, `README.md` and `AGENTS.md` changes,
   including the retry/deadline code, [ADR 0020](../decisions/0020-bound-update-retries-with-an-invocation-deadline.md),
   this guide and the updated shared docs. No entry, journal row, figure package, catalog view,
   notice cache or snapshot layout changes.
2. **Add the two new `[tools.update]` fields in order.** After `git_timeout_seconds` in
   `[tools.update]`, add:

   ```toml
   max_retries = 1
   total_timeout_seconds = 360
   ```

   `max_retries` is an integer from 0 to 10: the maximum extra attempts after the first per
   network operation; 0 disables retries. `total_timeout_seconds` is a positive integer: one
   wall-clock ceiling shared by all network work in one update invocation. Keep your `source`
   and the existing `notice`, `notice_ttl_hours`, `notice_timeout_seconds` and
   `git_timeout_seconds`; `notice_retry_minutes` stays removed and ignored if an old local
   config still carries it. An old config without the two new keys still works and uses the
   code defaults `max_retries = 1` and `total_timeout_seconds = 360`.
3. **Keep caches and data.** The schema-2 notice cache, downloaded snapshots and `update.toml`
   are unchanged; no entry, journal, figure package, catalog, cache or schema migration is
   needed.
4. **Check the new timing.** `check` validates all fields offline. Per-attempt timeouts are
   unchanged; any failed network attempt (including a timeout) is retryable, and a fixed 1 s
   silent pause precedes each retry. Each attempt gets `min(per-attempt timeout, remaining
   budget)`, and raising `max_retries` never raises the total ceiling. For the old single-attempt
   bound, set `max_retries = 0` (the shared deadline still applies). A deadline stop is
   `network operation timed out after <N>s` on stderr, exit 2 (notice category
   `network timeout`); `update notice` still writes no cache on failure, and the Start
   instruction still does not auto-run `update status`.

## Migrate v0.7 to v0.8

v0.8.0 is the tool output contract and update-notice reliability release. It changes CLI output
and the notice cache, not knowledge records:

1. **Merge the template-owned output strings and docs.** Event lines, check findings and
   summaries, library action arrows, `library search` no-match output and the `figures build`
   streams follow the [tool output contract](../reference/output-contract.md). No entry, journal
   row, figure package, catalog view or record field changes; do not rewrite vault content.
2. **Remove `notice_retry_minutes` from `[tools.update]` and keep the rest.** The notice now
   caches only successful checks; a failed check writes nothing and retries on the next
   invocation. An old config with the retired field still works (ignored); the template no
   longer writes it. Keep `notice`, `notice_ttl_hours`, `notice_timeout_seconds` and
   `git_timeout_seconds`, and your `source`.
3. **Let the old notice cache go.** The v0.7.0 `tmp/cache/update/notice.toml` (schema 1) is
   disposable and is ignored and refreshed on the next successful check. No cleanup is required;
   `python tools/tools.py tmp cache clean update` removes it with the other update caches.
4. **Check the new surfaces.** `python tools/tools.py --version` and `spec.version` keep the
   `v`-prefixed tag (`knowledge v0.8.0`). A failed notice check now prints
   `update: check failed (...)` on stderr and exits 2; it is not an "up to date" result.

## Migrate to the v0.5 vault layout

v0.5 moves the reader-facing content from the repository-root `library/` and `figures/` into
`vault/`, which becomes the Obsidian vault. This is a path migration: entries, journal rows,
digests and protocol state are unchanged, and reading requires no projection or export. A v0.5
template merge must never copy the template's `vault/` or `vault/figures/` data over this instance.

1. **Prepare and move the content.** After merging the v0.5 template-owned files (and after any
   older migration that applies), create `vault/` if needed. Move the existing `library/` to
   `vault/library/` and `figures/` to `vault/figures/`, keeping every filename and byte intact.
   Use `git mv` for tracked content so history follows the rename; untracked entries, journal and
   figure packages move with their directory. Do not copy `to/vault/library` over your entries or
   `to/vault/figures` over your packages, and do not add `.gitkeep`.
2. **Fix the generator root only where needed.** The old figure scaffold derived the repository
   root as `ROOT = HERE.parents[1]`. In a `vault/figures/<KNW…>/figures.py` the repository root is
   `HERE.parents[2]`; update that path setup if the generator uses it. Existing chapter image links
   stay `../../figures/<KNW…>/<stem>.png`, and catalog links stay relative as they are. Do not
   rewrite entry bodies, journal rows or catalog pages merely for the move; the exception is a
   chapter local link that pointed at a former repository-root target outside the vault (step 3).
3. **Audit chapter local links against the vault boundary.** After moving content, scan every
   entry body for local Markdown links and images (not `http(s)`, `mailto`, `data` or an in-page
   `#` target). Relative image links `../../figures/<KNW…>/<stem>.png` and catalog links stay
   valid. A link to a former repository-root target such as `docs/...`, `tools/...`, `README.md`
   or `../docs/...` is now missing inside `vault/` or escapes it; chapter readiness rejects it.
   Replace such a link with an inline prose mention, a public URL or remove it. Never add another
   `..` to reach root tooling or docs, and never copy those files into `vault/` just to satisfy a
   link: keep local links only when they resolve to a file inside the vault. If an entry body
   changes, treat it as chapter material, run readiness, and follow the normal review and
   verification path for the changed scope; do not leave a verified digest stale.
4. **Treat a changed generator as changed chapter material.** A generator file is inside the
   verified figure package. If changing its root line alters its bytes, rebuild the package,
   repeat the required review for the affected figure(s), and record a new `library verify` by the
   normal workflow before calling the chapter verified. If a package and its generator bytes did
   not change, the move does not create a digest difference and no re-verification is needed.
5. **Move the reader, not a copy.** In Obsidian, stop using the old repository-root vault entry
   and open the `vault/` directory as the vault
   ([open and read the vault in Obsidian](open-in-obsidian.md)). Take the `.gitignore` rules that
   ignore legacy root `.obsidian/`, `vault/.obsidian/` and `vault/.trash/`; local app state is not migrated or
   committed. Do not open both the old root and `vault/` as vaults.
6. **Refresh and check.** Run `python tools/tools.py library index` to regenerate the catalog at
   its new path, then `python tools/tools.py figures check`, `python tools/tools.py library check`
   and `python tools/tools.py check`; when behavior or tests changed, run
   `python -B -m pytest -q -n 8`.
   Move any local scripts or notes that still name `library/...` or `figures/...` to the
   `vault/...` path, then open the catalog home and a verified chapter in Obsidian.

The historical migration sections below describe the paths used before v0.5. Apply the v0.5 move
to their result as the final structural step.

## Migrate v0.1 entries

If the local checkout was on v0.1.x, the template moved knowledge entries under a class
directory. Do this before regenerating the catalog and running the gates:

1. Create `library/entries/` if it does not exist. Move every v0.1 entry `library/<KNW…>.md` to
   `library/entries/<KNW…>.md` with the same filename and ID. Do not rename, renumber or
   re-verify anything. Leave `library/catalog/` in place; do not copy catalog pages from `to/`.
2. Update relative link depths in moved entries and in any other authored page that links to
   them. A link that was `../figures/...` from `library/` becomes `../../figures/...` from
   `library/entries/`; a sibling entry remains a sibling file. A local `docs/` link was tolerated
   by the older checks, but is not reader content in v0.5: the v0.5 link audit above removes or
   retargets it, and a `../../docs/...` link that escapes the vault is a readiness finding.
   Generated catalog links are rewritten when the catalog is regenerated.
3. Do not create journal rows. An entry with no journal event is `drafted`; no v0.1 content is
   assumed to have passed a later quality gate. Do not verify automatically.
4. Run `python tools/tools.py library index` to regenerate the catalog for the new layout. The
   generated index and contents list drafts; topic pages and terms list verified entries only,
   so migrated drafts do not appear there until they are reviewed and verified.
5. `figures/` is unaffected by the v0.1 layout move: keep any figure material and its generator
   sources. A v0.3 checkout owns `figures/<KNW…>/` packages through the `figures` tool; if an old
   checkout kept images elsewhere, move them into the entry's own package as part of the v0.2 to
   v0.3 migration below.
6. A pristine clone may have no `library/entries/`, `library/journal/` or `figures/`; absence
   means empty. Do not add `.gitkeep`; `library new`, the first lifecycle event and `figures new`
   create what they need.

If a v0.1 entry is no longer relied on after migration, use
`python tools/tools.py library retire <ID> --reason CODE --note "..."`; do not delete it.

## Migrate v0.2 entries to v0.3

v0.3 adds the `figures` tool and the figure floor, binds the figure package into verification, and
splits the chapter method skill. A checkout coming from v0.2 needs these steps after the template
files are merged:

1. **Take the skill rename.** `.agents/skills/knowledge-lifecycle/` does not exist in v0.3. It is
   replaced by `.agents/skills/text-workflow/` (same `chapter.md`, `quality.md` and `review.md`
   roles), and `.agents/skills/figure-workflow/` is new with `figure.md`, `style.md`, `engines.md`
   and `review.md`. `.agents/skills/` is template-owned, so take the `to/` tree and re-apply any
   local edits to the old skill into `text-workflow` deliberately. Update references in
   instance-owned notes or docs that named `knowledge-lifecycle` to `text-workflow`; there is no
   `figure-authoring` skill.
2. **Merge the new tool and setting.** Take `tools/figures/`, the new `tools/library/` files,
   `tools/library/chapter.toml` (`[figures] minimum = 1`), tests and docs from `to/`. Merge the
   optional `[tools.figures]` table into your local `config.toml` by hand. Do not copy the
   template's `config.toml` over yours.
3. **Keep figure material; bring it into the package contract.** `figures/` is instance-owned and
   is never overwritten. If the instance already had figure material, keep it, but v0.3 expects
   one flat package per entry: `figures/<KNW…>/` with a `figures.py` generator, a PNG and SVG for
   every lowercase-hyphenated stem, and optional matching `.drawio` sources. Every chapter image
   must live inside the entry's own `figures/<ID>/` package, and every package PNG must be
   referenced from its chapter. Run `python tools/tools.py figures check` to see the gaps; move or
   regenerate material in the package rather than hand-editing outputs.
4. **Add the figure floor to every chapter.** v0.3 readiness requires at least one generated
   figure: `tools/library/chapter.toml` declares `[figures] minimum = 1`, and tables do not
   replace it. A `drafted` entry reports its missing figure as a note in `library check`; a
   `verified` entry reports it as a problem. To reach a clean state, add at least one figure to
   `figures/<ID>/` — `figures new <ID>`, edit the generator or `.drawio` source, `figures build
   <ID>` — embed the PNG in the chapter inside its own package with non-empty alt text and an
   italic caption, and run the figure review. Do not copy a screenshot or a hand-edited image
   into the package.
5. **Re-verify verified entries under the chapter material digest.** A v0.2 `verified` entry with
   no figure package keeps its recorded body-only digest: it is not marked as drift merely for
   lacking a package. But the v0.3 figure floor still applies, so it cannot pass `library verify`
   until it has a generated figure. After adding, building and visually reviewing at least one
   figure, run `python tools/tools.py library verify <ID> --note "..."` again (from `verified`, as
   a self-transition, or after `library revise`). The new event records a **chapter material
   digest** covering the body and every file in `figures/<ID>/`; after that, any change to a PNG,
   SVG, generator or `.drawio` source makes the chapter `changed since verified` after
   `library index` refreshes the catalog, until the next verify. Drafted entries need no
   re-verification now; their missing figure is a note until they are ready.
6. **Regenerate and run the gates.** Run `python tools/tools.py library index` to refresh the
   catalog. If `figures/` packages changed, run `python tools/tools.py figures build` where local
   matplotlib or draw.io is available, then `python tools/tools.py figures check` (static), then:
   `python tools/tools.py check` and `python -B -m pytest -q -n 8`. `library check` additionally shows
   library notes; after migration, missing figures in verified entries and `changed since
   verified` entries are things to resolve before claiming the update is applied. Do not run
   `library verify` on an entry whose figure review has not happened.

`figures/` is also unaffected by the v0.1 layout move; the v0.2 to v0.3 steps above apply to any
checkout, whatever its earlier version.

## Migrate v0.3 to v0.4

v0.4 adds the read-only `library search` command and the `search-workflow` skill; it changes no
entry, journal, figure, catalog or config format. A checkout coming from v0.3 only takes the
template-owned files:

1. **Take the updated library, skills and docs.** Merge `tools/library/`,
   `.agents/skills/search-workflow/`, tests and docs from `to/`; `tools/library/library_search.py`
   and the `search` command in `tools/library/tool.toml` are new, and `tools/library/README.md`
   documents the command. Do not copy `config.toml`: v0.4 adds no setting to merge.
2. **Keep all knowledge state as it is.** Entries, journal rows, figure packages, verification
   digests, catalog views and `config.toml` need no migration. Do not re-verify entries, rewrite
   `updated_at`, or hand-edit the journal or catalog; search never changes any of them. Run
   `python tools/tools.py library index` only if your normal lifecycle edits already need it.
3. **Check search, not state.** After the merge, `python tools/tools.py spec` should list
   `library search`; `python tools/tools.py library search <term>` and `library check` should work
   without any new area or file. `library search` is read-only and adds no `check` domain;
   `check`, `figures check` and `library check` keep their v0.3 meaning.
4. **Update local notes that list methods.** If instance-owned notes name the method skills, add
   `search-workflow` to the five: `text-workflow`, `figure-workflow`, `search-workflow`,
   `state-transition-matrix` and `subagent-workflow`. Answers from the library follow
   `search-workflow`; it is not external research and not authoring.

The v0.2 to v0.3 migration above still applies to checkouts joining from v0.2 or earlier.

## Merge

1. Read `update.toml` and compare `from/` with `to/` to see what the template changed:

   ```text
   git diff --no-index tmp/cache/update/<target>/from tmp/cache/update/<target>/to
   ```

2. Compare the local files with `from/` to see what this checkout changed. Files unchanged
   locally can move to `to/` directly; files changed only locally stay local; files changed on
   both sides need a three-way manual merge.
3. Apply additions, modifications and deletions from `to/`. For a rename, move local content to
   the new path instead of leaving both. Resolve conflicts by hand; do not use `git merge`,
   `git pull` or a remote.
4. Preserve instance-owned files and local entries. Do not copy the template's `config.toml`
   over your own; merge new settings by hand. Never copy `tmp/`, the journal, the catalog or
   `figures/` packages from `to/`. If a v0.1 entry exists at `library/<KNW…>.md`, migrate it as
   described above rather than leaving it at the old path; if the checkout was on v0.2, apply the
   v0.2 to v0.3 migration steps; the v0.3 to v0.4 step needs only the updated template-owned
   files; then apply the v0.5 vault migration so the content lives under `vault/`.
5. Regenerate catalog views with `python tools/tools.py library index`. Do not copy generated
   files from `to/`.
6. Run the finish view before marking the update applied. `python tools/tools.py finish` starts
   with `check` at order 10; carry out its steps in ascending order and follow each owner
   README `## Finish`. `check` always runs; pytest is proportional to the change:

   ```text
   python tools/tools.py finish
   python -B -m pytest -q -n 8
   ```

   `check` always runs. A clean template-owned merge with only docs or vault data changed needs
   `check` and the affected owner checks; changed tools get their targeted tests. Run the full
   parallel suite for shared runtime/harness changes (`tools/kernel.py`, `tools/lib.py`,
   `tools/host/`, `tests/support.py`, `tests/conftest.py`, `pytest.ini`), local code/test
   conflicts or edits, and before a release. CI always runs the full suite and coverage.

   Where figure packages were added or changed, also run `python tools/tools.py figures build`
   (needs local matplotlib and, only for `.drawio`, the draw.io CLI) and then
   `python tools/tools.py figures check`. `python tools/tools.py library check` additionally shows
   library notes; a migrated draft's readiness notes and missing figure are expected until the
   chapter is completed and reviewed.
7. Only after the whole merge and the gates pass, copy the target release marker:

   ```text
   cp tmp/cache/update/<target>/to/VERSION VERSION
   ```

8. Commit the merged result with the template version in the message:

   ```text
   sync: agent-knowledge@v0.14.0 — <change>
   ```

   Do not add a remote or merge git histories. The template commit SHA is in `update.toml` if a
   reader needs the exact source.
9. After the commit and a final `check`, optionally clean the cache:
   `python tools/tools.py tmp cache clean update`. Then `python tools/tools.py update status`
   should report up to date for that release (unless a newer release exists).

## If the update cannot be completed

- Leave `VERSION` at the old version and keep the target cache for retry.
- Do not claim the update is applied and do not commit a half-merged `VERSION` bump.
- Resolve conflicts or ask the owner; do not replace instance entries, the journal or figure
  packages with template files, and do not auto-verify entries whose figures have not been
  reviewed.
- A failed `update download` (after any silent retries or a deadline stop) leaves an existing
  target cache untouched. Re-run download or run `tmp cache clean update` to discard cached
  data.

## Do not

- Do not add a git remote to the checkout.
- Do not merge the template and specialization histories.
- Do not overwrite `config.toml`, `vault/library/entries/`, `vault/library/journal/`,
  `vault/figures/` or `tmp/` with template files.
- Do not hand-edit `vault/library/journal/events.tsv` or `vault/library/catalog/`; use the owning
  commands.
- Do not copy a template `vault/` over instance content, register the repository root as an
  Obsidian vault, or migrate legacy `.obsidian/` reader state into the repository.
- Do not hand-edit a PNG, SVG or `.drawio` output to pass `figures check`; rebuild it with
  `figures build` or fix the generator or source.
- Do not put a machine draw.io path in template code or a package; keep it in `config.toml` or
  the environment.
- Do not delete v0.1 entries during migration; move them, then retire if they are not relied on.
- Do not edit `VERSION` before the merge passes its gates.
- Do not use an untagged template commit or a lightweight tag as a release.
