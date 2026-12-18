# Tools, areas and roles

This page maps the workspace's tools to the areas they own and their owner documents. The role
column is a map, not a manual; each owner README owns the exact commands, fields and refusals.

## Tools

| Tool | Required? | Area | Role | Owner document |
|---|---|---|---|---|
| host | required (foundation) | — | Filesystem, clock and advisory-lock ports. | [tools/host/README.md](../../tools/host/README.md) |
| check | required (foundation) | — | Aggregate gate; docs, links, caches and tool-order contracts. | [tools/check/README.md](../../tools/check/README.md) |
| library | required | `library/` | Knowledge records and their generated catalog views. | [tools/library/README.md](../../tools/library/README.md) |
| tmp | required | `tmp/` | Disposable scratch entries and tool-owned caches. | [tools/tmp/README.md](../../tools/tmp/README.md) |
| update | required | — | Release status and snapshot downloads; never merges. | [tools/update/README.md](../../tools/update/README.md) |

## Ownership

- Each tool owns its area, commands and checks; it does not import another tool's internals.
- Every write has one owner and one deterministic location: durable records and views in the
  owning area, regenerable tool output under `tmp/cache/<tool>/`; the repository root is
  authored-only. Tool output is not a place to store durable work.
- Records are authored or changed through their owning tool's contract; generated views are
  read, never hand-edited. Use the owning command to regenerate them.
- A generated view is a convenience over authored records; when it disagrees with its owner
  command, run the command rather than editing the view.
- `library` owns both the records and their catalog views because a view has no authority apart
  from the records it projects. There is no independent `catalog` owner.
- `figures`, when added, will own `figures/`; its packages are instance-owned content and its
  shared tooling is template-owned.
- `tmp` is disposable and gitignored; nothing that must survive belongs in it.
- `update` owns no area and no record; its only write is the snapshots under
  `tmp/cache/update/`.

`figures` is planned as the next required tool; see [roadmap](../roadmap.md).
