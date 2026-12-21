# 0010 — chapters follow a textbook form and a quality gate

- **Status:** Accepted
- **Date:** 2026-12-20
- **Supersedes:** —
- **Superseded by:** —

## Context

v0.1 entries were short concept explanations with no required shape. v0.2 treats the body of
each knowledge entry as one complete textbook chapter that a reader can learn from without
leaving it. A mechanical check can enforce the skeleton, opener, numbering and local links, but
it cannot judge whether a reader actually learns, whether an answer is correct, or whether a
source supports its claim. The chapter form, the quality bar and the way they are reviewed need
homes; so does the boundary between what the tool checks and what reviewers judge.

## Decision

**One reading form.** The body of every knowledge entry is one chapter organized on a textbook
spine: three fixed bold opening labels (why learn, learning goals, pre-reading self-test),
followed by numbered H2 sections 0 through 10, where 0–9 are required and 10 is optional. Section
names, content expectations and the exact markers are the chapter form. There are no quotas for
H3 count, figures, checkpoints or length.

**Where form and bar live.** `.agents/skills/knowledge-lifecycle/references/` holds:

- `chapter.md` — the copyable chapter form;
- `quality.md` — the quality bar: what closure means and the pass/fail quality dimensions;
- `review.md` — the verifier and cold-reader briefs, review scopes and the note format.

They are template-owned method assets. The docs describe the system design and do not duplicate
the template or rubric; there is no `sample.md` or `exemplars.md` in v0.2.

**Machine contract.** `tools/library/chapter.toml` is the machine-readable skeleton: opener
labels, required H2 order, markers for checkpoints, exercises and answers, and forbidden
placeholders. `library check` and `library verify` use it. It does not judge content quality,
does not require a fixed number of anything beyond the skeleton, and is not a frontmatter schema.
Consistency between `chapter.md` and `chapter.toml` is checked by a pytest fixture, not by
`library check` reading `.agents/` at runtime. The two change together in one release.

**Two reviewers, then a recorded gate.**

- After the author passes mechanical readiness and fixes structural gaps, a fresh-context
  **verifier** recomputes worked examples, all numbered answers, numeric checkpoints and figure
  data from the prompt and sources without trusting the author's answers, opens load-bearing
  sources and checks their locators, and reports findings with evidence plus what was not
  checked.
- A fresh-context **cold reader** uses only the entry knowledge declared at the opening, attempts
  checkpoints and exercises before reading answers, and reports blockers: undefined terms,
  missing prerequisites, unexplained figures or objectives not covered. The reader does not
  rewrite; the author remains the only writer.
- The author fixes findings and rechecks the changed parts. `library verify <ID> --note "..."`
  then records a pass for the current canonical body digest as a journal `verify` event.

**Scope.** New and substantive work needs both reviewers. Targeted work rechecks at least the
examples, answers, figures and sources it touches, with a cold read when reader understanding
changed. Editorial check-only work records `cold=not_applicable`. The tool requires a non-empty
note and the presence of the five review fields; honest scope is the skill's and reviewer's
responsibility.

**No score.** The quality bar is pass/fail with findings, not a numeric score, levels or finding
quotas. `verified` is a quality-gate result for the body at the recorded digest: not a truth
certificate and not owner acceptance. The protocol and journal are [ADR 0009](0009-knowledge-entries-have-a-verified-lifecycle.md);
the area layout is [ADR 0008](0008-library-holds-entries-catalog-and-journal.md).

## Rationale

A chapter is a unit a reader can finish: it declares whom it is for, what they must already
know, what they will be able to do, and then closes every term, step, example, answer and source
needed to get there. That closure, not a word count or a figure quota, is what makes a standalone
lesson. A textbook spine gives authors and reviewers a shared contract without fixing the
content's shape; examples and definitions still follow the subject rather than a formula.

Mechanical readiness and quality are different claims. The skeleton check can fail; it is a
floor. Independent recomputation catches wrong answers and broken numbers that a fluent
explanation hides; a cold reader catches missing prerequisites and unexplained terms that the
author can no longer see. The two roles fail in different ways, which is why a single reviewer
does not replace them. Fresh context is not statistical independence — recomputing from the
prompt, consulting sources and rendering figures are what make the check independent.

The template and rubric live with the skill rather than in docs because authors and reviewers
load them when acting; duplicating them in docs would create a second copy that drifts. The
machine skeleton must live in the tool because `check` cannot depend on `.agents/`, and a parity
test keeps the two representations honest. A score would collapse findings into one number and
invite optimizing the number; pass/fail with explicit `not_checked` says what was and was not
established. An owner acceptance step would add approval beside evidence and make the owner the
bottleneck; the owner still reads and can ask for revision or retirement.

## Consequences

- Entries are chapters; the chapter form and quality bar are loaded from the
  `knowledge-lifecycle` skill. `docs/explanation/quality-model.md` explains the design without
  copying the rubric.
- Drafted entries report chapter-readiness gaps as notes; verified entries report the same gaps
  as problems; `library verify` runs strict readiness and refuses to record a pass when it fails.
- `library verify --note` carries `scope`, `verification`, `cold`, `findings`, `not_checked` and
  optional `evidence`; the tool checks that the note is non-empty and names those five fields,
  not whether their values are honest.
- `chapter.toml` and `chapter.md` are template-owned and must change together; a fixture
  compares their opener labels and required H2 lists.
- Figure alt/caption and local links are checked mechanically when applicable; the figure
  package contract arrives with the future `figures` tool, and there is no figure quota.
- No score, no levels, no exemplar resource and no template copy in docs. If curated examples are
  wanted later, they become a generated catalog page with their own selection rule, not a skill
  resource added in v0.2.

## Revisit when

- pilot chapters of different kinds (proof, system, method) show that the spine or the quality
  bar excludes a legitimate chapter form; template and `chapter.toml` change together;
- a second chapter form or subject-specific review brief is needed;
- the two-reviewer split or scope classes prove too heavy for routine edits;
- evidence shows that automated semantic checks or scoring are needed (not planned);
- the figures tool defines an image contract that the chapter skeleton must reference.
