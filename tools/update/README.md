# update — agent-knowledge releases and snapshots

`update` is a required tool with no area, no record protocol and no IDs. It reports whether this
checkout is based on an older agent-knowledge release and, on explicit request, downloads the two
template snapshots an Agent needs to merge an update. It never merges, applies, commits or
touches knowledge records.

The tool manifest declares `protocol = "none"`; an update is not a state record. Git tags,
`VERSION` and the `sync:` commit are the durable history.

## Commands

```text
python tools/tools.py update status
python tools/tools.py update download
```

`status` is strictly read-only. `download` owns only the cache and writes only under
`tmp/cache/update/`. Neither command changes tracked files, `VERSION`, `config.toml`, Git
remotes or any library record.

### `update status`

Reads the local root `VERSION`, the configured source and the source's annotated release tags.
It prints the local version, latest SemVer release and a status:

- `up to date` — local equals latest;
- `update available` — local is lower than latest;
- `local version is ahead` — local is higher than the latest upstream release.

It also lists release tags between local and latest and a GitHub compare URL when the source
is a GitHub URL. It exits 0 when it completes, including when an update is available. Network,
configuration, `VERSION`, tag and git errors exit 2. A local version below the latest release
that is not an annotated upstream tag cannot provide a `from/` snapshot and is an error.

`status` is **not** a gate and does not call or affect `check`; the top-level `check` stays
offline and deterministic.

### `update download`

Downloads the complete template trees for the local release and the latest release into:

```text
tmp/cache/update/<target-release>/
  update.toml
  from/             # the template at the local release
  to/               # the template at the target release
```

Each snapshot has its own `VERSION` file. The two snapshots are complete trees; they let an
Agent compare `from/`, `to/` and its local checkout. The tool does not merge them or decide
conflicts.

`download` does nothing when the local version is up to date or ahead. It clones each tag with a
shallow clone, verifies the checkout commit against `git ls-remote`, verifies the snapshot
`VERSION`, removes the clone's `.git`, and atomically replaces the target release directory only
after staging succeeds. Old target caches are left alone; clean them with
`python tools/tools.py tmp cache clean update`.

`update.toml` records the source, creation time, `from_version`/`from_commit`,
`to_version`/`to_commit`, releases crossed, the optional compare URL, changed paths and the
merge guide path. `changed_files` is computed by comparing the two snapshots; there is no
separate patch file.

## Configuration

```toml
[tools.update]
source = "https://github.com/FrozenYty/agent-knowledge"
```

`source` is a Git URL or path accepted by `git ls-remote` and `git clone`. The tool stores no
credentials and does not add a remote. Git's own authentication applies if the source requires
it; `GIT_TERMINAL_PROMPT=0` prevents interactive prompts.

The update tool contributes a local, offline `check(ctx)` to the top-level gate: `VERSION` must
exist and be one SemVer tag, and `[tools.update].source` must be non-empty. That check never
contacts the network or touches the cache.

## Versions and releases

- Release identity is an **annotated SemVer tag** `vMAJOR.MINOR.PATCH` or
  `vMAJOR.MINOR.PATCH-prerelease`; lightweight tags and non-SemVer tags are ignored.
- `VERSION` contains the tag this checkout is based on, for example `v0.1.0`. It is the only
  local version record. Release tags are annotated release commits of the source repository.
- Bump `VERSION` only for a template release (tools, docs, policy, schema), not for knowledge
  content edits. Publish by changing `VERSION`, passing the gates, committing, creating
  `git tag -a vX.Y.Z -m "..."`, and pushing the tag.
- `update` is the template's own release channel; it does not track agent-workspace or a second
  upstream.

## Merge is Agent-owned

The tool stops after writing the cache. An Agent reads `update.toml`, compares `from/`, `to/`
and the local checkout, preserves instance-owned files, merges template-owned changes, runs
`check`/pytest, updates `VERSION` last, and commits with
`sync: agent-knowledge@vX.Y.Z — ...`. The complete procedure and ownership table live in
[`docs/how-to/apply-template-update.md`](../../docs/how-to/apply-template-update.md).

No merge, conflict classification, ownership automation, `apply` or `plan` command exists in
this tool.

## Safety and failure

- `git ls-remote` does not add a remote or write the checkout's Git state.
- Both clones live only in `tmp/cache/update/`; their `.git` directories are removed before
  snapshots are exposed. Clone uses `--template=` and does not run repository hooks.
- No downloaded template code is executed. Snapshots are data for review.
- Invalid local `VERSION`, missing local tag, no release tags, a non-annotated tag, network
  failure, or a clone/commit mismatch produce an error and exit 2.
- `tmp/cache/update` is disposable and not backed up. Deleting it never changes what version the
  workspace is on; `VERSION` and git do.

## Check ownership

`python tools/tools.py check` runs this tool's local `check(ctx)` as part of its aggregate gate;
there is no user-facing `update check` command. The update gate is local only.

## Tests

Tests use local bare Git repositories with annotated tags as the upstream; they do not use the
network. They cover SemVer/prerelease ordering, latest selection, read-only status, target
layout, overwrite/failure preservation, snapshot contents and the local gate.
