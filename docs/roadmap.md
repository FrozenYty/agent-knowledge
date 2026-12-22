# Roadmap

This is a template in use, not a finished product. The roadmap names what exists, what is next,
and what remains intentionally open.

## Current — v0.3.0

v0.3.0 is the figures release:

- the required `figures` tool owns `figures/`: one flat package per live entry
  (`figures/<KNW…>/`) with one `figures.py` generator, PNG/SVG pairs and optional `.drawio`
  sources; commands `new`, `build`, `list` and `check`; `figures check` is static and part of the
  aggregate gate, while `figures build` needs local matplotlib/numpy and, only for `.drawio`, the
  draw.io CLI ([ADR 0011](decisions/0011-figures-are-generated-dual-engine-chapter-assets.md));
- a dual engine with one shared semantic style: matplotlib for data plots, formula-driven geometry
  and simple annotated schematics; draw.io + ELK for layered structural diagrams; draw.io with
  `layout=None` or formula-driven matplotlib for geometry-critical figures. Shared helpers live in
  `tools/figures/figure_style.py` and `figure_drawio.py`; the draw.io CLI is found through
  `[tools.figures].drawio`, then `DRAWIO_EXE`, then `PATH`, with no machine path in template code;
- a chapter figure floor: `tools/library/chapter.toml` declares `[figures] minimum = 1`; drafts
  report a missing figure as a note, verified entries as a problem, and `library verify` refuses
  below the floor; the chapter embeds its own package PNG with alt text and an italic caption, and
  every package PNG must be referenced ([ADR 0012](decisions/0012-verified-chapters-bind-their-figure-package.md));
- verification binds the figure package: `library verify` and `library retire` record a chapter
  material digest over the canonical body plus every file in `figures/<ID>/` (generator, outputs
  and sources); figure changes make a verified chapter `changed since verified` until it is
  re-verified, and retired material mismatch is a `JRN-3` problem; a chapter with no package keeps
  the body-only digest, but the v0.3 floor requires a figure before a new verify;
- the chapter method splits into two skills: `text-workflow` (renamed from v0.2
  `knowledge-lifecycle`; chapter text, form, quality bar, review briefs and editorial lifecycle)
  and `figure-workflow` (figure design, style, engines and visual review). They share one
  verification gate and one `library verify --note`; there is no umbrella skill or figure approval
  state ([ADR 0013](decisions/0013-text-and-figure-workflows-are-separate-skills.md));
- docs, ADRs 0011–0013, README, AGENTS, the docs router, roles, concepts and the quality model are
  updated, including a figure how-to and the v0.2 to v0.3 migration path.

v0.2.1 added the adapted generic basic skill `subagent-workflow` for lead/worker delegation,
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

## Next — connections

Connections are the next stage: prerequisites, next links and routes between chapters, with the
catalog and check rules they need. They are not designed yet and are not a v0.3 feature. The
chapter form, quality bar and figure method will be exercised by pilot chapters of different kinds
(proof, system, method); any structural change updates `chapter.md` and `chapter.toml` together in
one release.

## Later, only when a real need arrives

- non-generated attachments and screenshots under an area and contract of their own, if chapters
  need source scans, datasets or evidence that cannot be regenerated as a figure;
- a per-entry evidence directory under `library/journal/evidence/` or revision identifiers, if
  notes stop being enough (a new ADR and schema first);
- curated exemplars as a generated `library/catalog/exemplars.md` with an explicit selection
  mechanism, if the skill needs examples beyond the chapter form (not in v0.3; no `sample.md` or
  `exemplars.md` resource);
- a third figure engine or figure class, or finer per-figure provenance, if the two-engine contract
  stops fitting real chapters;
- successor relations on retire (v0.3 records a reason code only);
- richer search or view queries once the library is large enough to need them;
- template sync automation beyond `update`'s report-and-download snapshot contract;
- a second chapter form or subject-specific review briefs, if one form proves insufficient.

## Deliberately not planned

- a generic state engine, task/handoff/succession protocols or a session registry — `library`
  owns one fixed protocol;
- owner acceptance, a `submitted` state or a review queue; `verified` is a recorded quality gate,
  not approval;
- a figure editorial lifecycle, figure approval queue or figure catalog — a figure is chapter
  material bound to the chapter's verification;
- scores, levels, finding quotas or a scoring rubric;
- revision packets, a mutable ledger or revision tokens;
- a delete or purge command — withdraw with `retire`, keep history, return with `restore`;
- a second knowledge store, a separate catalog tool, a bibliography database or a manual corpus
  index;
- optional tools for their own sake;
- a chapter template or rubric duplicated in docs;
- Obsidian-only syntax in stored entries.
