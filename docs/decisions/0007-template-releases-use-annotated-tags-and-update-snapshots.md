# 0007 — template releases use annotated tags and update snapshots

- **Status:** Accepted
- **Date:** 2026-12-18
- **Supersedes:** —
- **Superseded by:** —

## Context

agent-knowledge is a template whose tools, docs and policies will keep changing while each
checkout accumulates its own concept records. Owners need a way to notice new template releases
without losing their library or depending on a git remote merge.

[ADR 0018](0018-add-a-cached-update-notice.md) later adds the passive `update notice` command
and a disposable notice cache, plus explicit timing settings; [ADR 0019](0019-adopt-a-tool-output-contract.md)
later records the tool output contract, the `v`-prefixed version-display rule and the notice's
success-only cache and failure reporting. The release identity, snapshot, merge-ownership and
offline-`check` boundaries here remain unchanged.

## Decision

Releases are annotated SemVer tags `vMAJOR.MINOR.PATCH[-prerelease]` on the configured source
repository. `update status` is an explicit read-only network query comparing local `VERSION`
with the latest release. `update download` writes complete `from/` and `to/` snapshots under
`tmp/cache/update/<target>/`. An Agent merges by ownership: template-owned files take the new
version, instance-owned knowledge and config stay local, generated catalog views are regenerated,
and `VERSION` changes last. The tool never merges, commits or edits records; `check` stays
offline.

## Rationale

Reusing the family's snapshot contract gives an owner a reliable update signal and leaves
conflicts visible to a reader instead of hiding them in an automatic merge. A template release
is a tooling/policy event; knowledge content has its own `updated_at` and does not require a
version bump. The single `VERSION` and single source avoid the two-upstream ambiguity of a fork.

## Consequences

- The root `VERSION` and `[tools.update].source` are the only version facts.
- `tmp` and its cache-clean command remain required for update downloads.
- `apply-template-update` owns the knowledge-specific ownership table; `library/` records and
  figure packages are instance-owned.
- A template update can include a new view or tool, but never silently rewrites a record.

## Revisit when

- the template needs migrations that cannot be represented as a manual merge;
- releases require signed provenance or another distribution channel.
