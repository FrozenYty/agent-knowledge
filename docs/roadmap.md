# Roadmap

This is a template in use, not a finished product. The roadmap names what exists, what is next,
and what remains intentionally open.

## Current — v0.1.0

- root template policy, version, release configuration and CI;
- `host`, `check`, `tmp` and self-release `update`;
- `library`: time-ordered `KNW` IDs, concept records, generated catalog views
  (`index`, `contents`, `topics`, `terms`), freshness check;
- ID/time helpers, Markdown frontmatter subset, unit and integration tests.

## Next — figures

The next required tool is `figures`, owning `figures/<KNW…>/` per knowledge record:

- one `figures.py` entrypoint per record package;
- generated PNG/SVG outputs and editable `.drawio` sources beside it;
- shared style and drawio helpers in `tools/figures/`, not in the data area;
- `figures` commands for new/build/check, and a check rule tying every package to a record.

The figure contract is intentionally not designed here until the next step; it will follow the
same ownership and generated-artifact discipline as the library.

## Later, only when a real need arrives

- a second record type or a content schema migration (with a migration hint in `library check`);
- template sync/upgrade automation beyond `update`'s report-and-download snapshot contract;
- richer view queries or search once the library is large enough to need them.

## Deliberately not planned

- state protocols, tasks, handoffs, successions or a session registry;
- optional tools for their own sake;
- review, verification or acceptance status;
- a second knowledge store, separate bibliography database or manual corpus index;
- Obsidian-only syntax in stored records.
