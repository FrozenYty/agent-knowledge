# Quality model

This page explains why v0.2 separates three questions: is the chapter mechanically ready, does it
pass the quality bar, and what does `verified` mean? It describes the mechanism, not the
template. The exact chapter form, the closure test and the reviewer briefs are method resources
in `.agents/skills/knowledge-lifecycle/references/`; the machine-readable skeleton is
`tools/library/chapter.toml`.

## Three layers

| Layer | Question | Mechanism | What a gap means |
|---|---|---|---|
| Mechanical readiness | Does the body have the required opening labels and numbered sections, matching checkpoint/exercise answers, no forbidden placeholder, valid local links? | `chapter.toml`, `library check`, `library verify` | Note for a drafted entry; problem for a verified entry; `verify` refuses |
| Quality bar | Can the declared reader reach the declared objectives from this chapter alone, correctly and with honest sources? | `quality.md` plus a verifier and a cold reader under `review.md` | Findings to fix before verifying; pass/fail judgement, no score |
| Editorial state | Did the body at this digest pass the gate? | `library verify <ID> --note "..."` appends a `verify` event with the body digest | State stays `drafted`; the gate has not been recorded |

The three layers answer different questions and none substitutes for another. A clean check does
not make a chapter correct; a kind review does not make its structure ready; neither changes
editorial state until `verify` records it.

## The check is a floor

`tools/library/chapter.toml` describes the skeleton the tool can prove: the three opening bold
labels, the ordered H2 spine (sections 0–9 required, 10 optional), the numbering relationship
between checkpoints and their answers and between exercises and their answers, forbidden
placeholder strings and local links/images. `library check` and `library verify` apply it.

The tool cannot prove that an explanation is true, that a reader follows it, that a prerequisite
is genuinely assumed rather than silently needed, that a source supports the claim next to it, or
that a figure means what the caption says. Those are quality judgments. A structurally perfect
chapter can still teach badly or contain a wrong answer, so the mechanical check is a floor, not
a quality certificate.

Mechanical readiness is still a useful gate: it removes failures that waste a reviewer's time.
For a `drafted` entry, readiness gaps are reported as notes; a draft is expected to be incomplete
and the aggregate `python tools/tools.py check` stays green. For a `verified` entry, the same gaps
are problems. `library verify` runs strict readiness and writes no event when it fails.

The machine skeleton and the human-facing chapter form are two representations of one contract.
A pytest fixture checks that `chapter.toml` and `chapter.md` agree on opener labels and required
H2 headings; that is why `library check` can stay independent of `.agents/`.

## The quality bar is pass/fail, not a score

The bar asks whether the chapter is *closed* for the reader, prerequisites and objectives it
declares at the opening: every required term, symbol, premise, step, example, answer and source
appears before it is needed, the exercises cover the objectives, and the chapter does not depend
on knowledge outside its declared scope. It also asks whether the content is correct,
well explained, and honest about its sources, boundaries and what it does not cover. The exact
closure checklist and quality dimensions live in `quality.md`; they are reviewed with judgment
rather than counted.

There is no score, no level and no finding quota. A number would collapse distinct findings into
one value, give false precision and invite optimizing the number rather than fixing the chapter.
A pass/fail judgement with located findings — and an explicit list of what was not checked —
keeps the evidence visible. Reviewers do not invent findings to fill a quota.

## Two reviewers, two different failures

The author knows what they meant and cannot read the chapter naively. Two fresh-context reviews
look for different failures, and the author remains the only writer:

- **Verifier.** Recomputes from the prompt and sources, without trusting the author's answers:
  every worked example, numbered answer, numeric checkpoint and figure datum; opens the
  load-bearing sources and checks their locators. Output: findings with location, severity,
  evidence and the smallest fix, plus what was not checked. This catches wrong arithmetic, broken
  derivations, unsupported or mislocated sources and inconsistent numbers.
- **Cold reader.** Reads with only the entry knowledge declared at the opening, attempts
  checkpoints and exercises before reading the answers, and reports blockers: undefined terms,
  hidden prerequisites, objectives not covered, unexplained figures or tables, places where the
  steps skip a reason. This catches failures of closure that the author can no longer see.

The reviewer briefs, the output format for findings and the scope classes (new, substantive,
targeted, editorial) live in `review.md`. New and substantive work needs both reviewers;
targeted work at least rechecks the examples, answers, figures and sources it touches, and adds a
cold read when reader understanding changed; editorial check-only work records
`cold=not_applicable`. The tool checks that the note is non-empty and contains the five review
fields; it cannot judge whether the declared scope is honest. That is a judgment for the reviewer
and the skill, not a fact the tool can prove.

Fresh context is not statistical independence. What makes the review independent is that the
verifier derives answers from the prompt and sources without reading the author's answer first,
and that the cold reader reads without the author's context. For important chapters, another
model family can add distance; recomputation, source checks and rendered figures are the
substantive checks.

## `library verify --note` records the gate

The note is one line with semicolon-separated fields:

```text
scope=...; verification=...; cold=...; findings=...; not_checked=...; evidence=...
```

`evidence` is optional and may point at a commit or scratch note. The tool requires the note to
be non-empty, requires the five review fields to be present, and requires the chapter to pass
strict readiness; it cannot judge whether the scope was honest or the review was good. On
success, `library verify` appends a `verify` event with the current canonical body digest,
updates editorial state to `verified`, and regenerates the catalog.

There is no owner `accept` command, no `submit` command and no review queue. The gate is recorded
by the session that ran the reviews. The owner reads the verified catalog; if the chapter should
change, the owner asks for a revision or uses `library revise <ID> --reason "..."`, or withdraws
it with `library retire <ID> --reason CODE --note "..."`.

## `verified` is not truth and not acceptance

`verified` means: the canonical body at the recorded digest passed the quality gate at the time
of the `verify` event. It is a bounded claim, not a truth certificate.

- **It is bound to a text.** The digest covers the body after frontmatter, with line endings
  normalized and trailing whitespace stripped. A frontmatter edit or `library touch` does not
  change the digest. Editing the body does: a verified entry whose body no longer matches its
  recorded digest is `changed since verified` until it is verified again. After the catalog is
  regenerated the catalog marks the drift and `library check` reports a note, not a failure.
- **It can expire.** Sources change, readers change and reviewers miss things; `not_checked`
  records what the review did not cover. A new verification is a new event, not a rewrite of
  history. Re-verifying the current body is allowed directly from `verified` (a self-transition),
  or `revise` can reopen the entry to `drafted` before editing.
- **It is not owner acceptance.** The owner is not a reviewer of record and does not approve
  entries; `submitted` and `accepted` states do not exist. A verified entry can still be revised
  or retired at any time.
- **It does not hide withdrawals.** A retired entry keeps its history and can be restored to
  `drafted`, but verification is not restored: it must pass the gate again.

The state vocabulary, events, journal schema and drift rules are owned by
[tools/library/README.md](../../tools/library/README.md); the decisions are
[ADR 0009](../decisions/0009-knowledge-entries-have-a-verified-lifecycle.md) and
[ADR 0010](../decisions/0010-chapters-follow-a-textbook-form-and-a-quality-gate.md).

## Where the pieces live

| Piece | Home | Role |
|---|---|---|
| Chapter form | [chapter.md](../../.agents/skills/knowledge-lifecycle/references/chapter.md) | The exact copyable reading shape, in the reader's language |
| Quality bar | [quality.md](../../.agents/skills/knowledge-lifecycle/references/quality.md) | Closure checklist and pass/fail dimensions |
| Review briefs | [review.md](../../.agents/skills/knowledge-lifecycle/references/review.md) | Verifier and cold-reader briefs, scopes, note format |
| Readiness skeleton | [chapter.toml](../../tools/library/chapter.toml) | Machine-checked structure and numbering |
| Lifecycle and journal | [tools/library/README.md](../../tools/library/README.md) | States, events, digest, drift, commands and checks |
| Method workflow | [SKILL.md](../../.agents/skills/knowledge-lifecycle/SKILL.md) | When and how to run the whole loop |
| Delegation method | [subagent-workflow](../../.agents/skills/subagent-workflow/SKILL.md) | Optional basic skill for running independent verifier/cold-reader workers with disjoint scopes and exact evidence |

These are not copies of one another. The docs page explains the design; the skill is what an
author or reviewer loads when acting; the tool enforces the mechanical floor. A change to the
chapter form changes `chapter.md` and `chapter.toml` together in one template release.
