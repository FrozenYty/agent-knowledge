# 0013 — text and figure workflows are separate skills

- **Status:** Accepted
- **Date:** 2026-12-23
- **Supersedes:** —
- **Superseded by:** —

## Context

v0.2 had one chapter method skill, `knowledge-lifecycle`: it held the chapter form, the quality bar,
the verifier and cold-reader briefs, and the workflow that ends in `library verify --note`. v0.3 adds
generated figures with their own design rules, engine choice, visual style, build mechanics and
visual review. Those methods are substantial and not chapter prose: they name the matplotlib and
draw.io helpers, the shared style tokens, build failures and the open-PNG checklist.

Keeping one umbrella skill and adding all figure material to it would bury two different sets of
references in one package and blur who may edit what. The chapter author owns the claim, placement,
caption and alt text; the figure method owns the generator, geometry, style and visual review. At the
same time the chapter must keep one quality gate: a separate figure approval, review queue or figure
journal event would fragment verification. [ADR 0010](0010-chapters-follow-a-textbook-form-and-a-quality-gate.md)
names the v0.2 `knowledge-lifecycle` skill; that accepted record stays historical, and the current
names need a decision.

## Decision

**Two chapter method skills, no umbrella.** `.agents/skills/` holds two chapter skills:

- `text-workflow` — the renamed `knowledge-lifecycle`. It owns chapter text and form
  (`references/chapter.md`), the quality bar (`references/quality.md`), the verifier and cold-reader
  briefs, scopes and note format (`references/review.md`), and the editorial workflow: draft, review,
  `library verify`, `revise`, `retire`, `restore`. The chapter author owns the figure's need, claim,
  placement, caption and alt text as chapter text.
- `figure-workflow` — the figure method. It owns figure design (one claim, five roles), engine and
  layout choice, generation and build mechanics, shared visual style, the author's open-PNG check,
  and the figure-specific briefs, checklist and evidence for the verifier and cold reader
  (`references/figure.md`, `style.md`, `engines.md`, `review.md`). It works in `figures/<ID>/` and
  does not write chapter prose, captions or alt text.

The names are `text-workflow` and `figure-workflow`. The umbrella name `knowledge-lifecycle` and the
proposed `figure-authoring` name are removed; `figure-authoring` is not a skill.

**Ownership seam.** The chapter is the unit. The `text-workflow` author is the only writer of chapter
text; the `figure-workflow` worker builds and reviews the image and reports caption, alt or placement
mismatches back to that author. The figure review is part of the same verifier and cold-reader
passes defined in `text-workflow/references/review.md`, using the figure briefs in
`figure-workflow/references/review.md`; it is not a third pass, a second approval state or a queue.
All evidence goes into the chapter's one `library verify --note`. `library verify` remains the only
quality gate.

**Tool and skill boundary.** `figures` owns packages, builds and static checks; `library` owns
entries, journal, catalog and `verify`; the two chapter skills own method and judgement. The generic
`state-transition-matrix` and `subagent-workflow` skills remain separate generic methods, not chapter
workflows.

## Rationale

The two methods have different objects, references and failure modes. Text work debates closure,
correctness, sources and editorial state; figure work debates the claim, the visual form, data
assertions, engine and layout, clipping, type size, contrast and whether the image agrees with the
caption. Splitting keeps each skill's references short and loadable for its own task, and lets the
visual system and engine guidance evolve without churning the chapter rubric.

The seam is a writing-ownership rule, not a workflow hierarchy. Captions and alt text are chapter
text read by the reader; the image must match them. Giving the figure worker the caption would split
authorship of one paragraph and invite disagreement between two writers. Returning the mismatch to
the chapter author keeps one writer for the text and one writer for the generator.

Splitting the methods does not split the record. A chapter's verified claim covers its prose and its
figure package as one teaching object (ADR 0012), so figure review must feed the same verifier and
cold-reader passes and the same note. A figure-only skill with its own state, report or approval
would create a second truth and a second bottleneck, repeating the mistake ADR 0009 rejected for
owner acceptance. The generic skills stay generic; a chapter workflow should not absorb
state-transition or delegation method.

Rejected alternatives: one umbrella skill carrying both text and figure references (too broad, and
it blurs caption ownership); keeping `knowledge-lifecycle` as the only name (it describes the
editorial lifecycle, not figure design, and would hide the figure method); `figure-authoring` as a
separate approval workflow (implies a second gate); a third figure-review pass or figure journal
event (duplicates the existing gate); letting `figure-workflow` edit captions and alt (two writers
for one paragraph, and the figure method cannot decide chapter meaning).

## Consequences

- `.agents/skills/` has four skills: `text-workflow`, `figure-workflow`, `state-transition-matrix`
  and `subagent-workflow`. The v0.2 `knowledge-lifecycle` directory is removed; its references moved
  to `text-workflow/references/` unchanged in role, and figure references are new under
  `figure-workflow/references/`.
- Current docs, README and AGENTS name `text-workflow` for chapter writing/review/lifecycle and
  `figure-workflow` for figure design/style/engines/visual review. ADR 0010's mention of
  `knowledge-lifecycle` is historical; its body is not rewritten. The rename is recorded here.
- `library verify --note` keeps the same five required fields and optional `evidence`; the figure
  review is recorded in `verification`, `cold`, `findings`, `not_checked` and `evidence`, with no new
  state, event, command, journal row or catalog page.
- `chapter.md` and `tools/library/chapter.toml` remain the two halves of the chapter form, and the
  parity test still compares them. The figure machine contract is `tools/figures/README.md`; the
  quality and review briefs stay in the skills, not in docs.
- A local instance that referred to `knowledge-lifecycle` in its own notes or docs should update
  those references to `text-workflow`; the template-update how-to covers the rename.
- A new asset class (for example attachments) would need its own design, not a third reference set
  folded into either chapter skill.

## Revisit when

- figure work grows enough to need more than one skill, or text work splits into separate drafting
  and review skills;
- an umbrella skill becomes justified by evidence about loading cost or overlapping method;
- a new asset class arrives with its own method and ownership;
- figure review needs a separate record, pass or state (a new ADR first);
- the caption/alt ownership seam proves impractical for real chapters.
