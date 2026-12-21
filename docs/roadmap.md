# Roadmap

This is a template in use, not a finished product. The roadmap names what exists, what is next,
and what remains intentionally open.

## Current — v0.2.1

- v0.2.1 adds the adapted generic basic skill `subagent-workflow` for lead/worker delegation,
  disjoint scopes, exact acceptance and integration; it is template-owned and creates no tool,
  area, task or state record.

v0.2.0 built the chapter-quality release:

- the library area split into `library/entries/`, `library/catalog/` and `library/journal/`, one
  owner, keeping the name `library` ([ADR 0008](decisions/0008-library-holds-entries-catalog-and-journal.md));
- the `knowledge-entry` lifecycle: `drafted`, `verified`, `retired`; events `verify`, `revise`,
  `retire` and `restore`; an append-only journal and canonical body digest; `verify` as a
  self-transition; drift as `changed since verified`; no owner acceptance or review queue
  ([ADR 0009](decisions/0009-knowledge-entries-have-a-verified-lifecycle.md));
- chapters: the textbook spine, the chapter form, the quality bar and the verifier plus
  cold-reader reviews; `chapter.toml` as the machine skeleton; pass/fail with no score
  ([ADR 0010](decisions/0010-chapters-follow-a-textbook-form-and-a-quality-gate.md));
- template-owned skills: `knowledge-lifecycle` with `chapter.md`, `quality.md` and `review.md`,
  the generic `state-transition-matrix` skill, and the generic `subagent-workflow` skill;
- state-aware catalog views: state-grouped contents and index; topic pages and terms only for
  verified entries; generated freshness unchanged;
- the `library` tool's `protocol.toml`, `stm.md` and `chapter.toml` contracts; kernel support
  for one protocol file; protocol, matrix and chapter-readiness checks; problems and notes
  separated;
- docs, ADRs, README and AGENTS updated for the v0.2 vocabulary and migration path.

v0.1.0 established the kernel, `host`, `check`, `tmp`, `update`, the time-ordered `KNW` IDs,
frontmatter, generated catalog and tests.

## Next — figures and connections

The next stage adds the two layers that were deliberately left out of v0.2:

- `figures`, owning `figures/<KNW…>/` for a knowledge entry: one `figures.py` entrypoint per
  package, generated PNG/SVG outputs and editable sources beside it, shared style and drawio
  helpers in `tools/figures/`, commands for new/build/check, and a check rule tying each package
  to an entry. The chapter form's figure conventions (alt text, caption, placement, numerals
  consistent with the body) are the starting point; the complete image contract belongs to the
  figures tool. Figure packages remain instance-owned and are unaffected by the library layout
  change.
- connections: prerequisites, next links and routes between chapters, with the catalog and check
  rules they need. They are a separate stage and are not designed yet.

The chapter form and quality bar will be exercised by pilot chapters of different kinds (proof,
system, method); any structural change updates `chapter.md` and `chapter.toml` together in one
release.

## Later, only when a real need arrives

- a per-entry evidence directory under `library/journal/evidence/` or revision identifiers, if
  notes stop being enough (a new ADR and schema first);
- curated exemplars as a generated `library/catalog/exemplars.md` with an explicit selection
  mechanism, if the skill needs examples beyond the chapter form (not in v0.2; no `sample.md` or
  `exemplars.md` resource);
- successor relations on retire (v0.2 records a reason code only);
- richer search or view queries once the library is large enough to need them;
- template sync automation beyond `update`'s report-and-download snapshot contract;
- a second chapter form or subject-specific review briefs, if one form proves insufficient.

## Deliberately not planned

- a generic state engine, task/handoff/succession protocols or a session registry — `library`
  owns one fixed protocol;
- owner acceptance, a `submitted` state or a review queue; `verified` is a recorded quality gate,
  not approval;
- scores, levels, finding quotas or a scoring rubric;
- revision packets, a mutable ledger or revision tokens;
- a delete or purge command — withdraw with `retire`, keep history, return with `restore`;
- a second knowledge store, a separate catalog tool, a bibliography database or a manual corpus
  index;
- optional tools for their own sake;
- a chapter template or rubric duplicated in docs;
- Obsidian-only syntax in stored entries.
