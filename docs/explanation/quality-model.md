# Quality model

This page explains why the design separates four questions: is the chapter mechanically ready,
does the figure package meet its artifact contract, does the chapter — text and figures together —
pass the quality bar, and what does `verified` mean? It describes the mechanism, not the template.
The chapter form, quality bar and review briefs are method resources in
`.agents/skills/text-workflow/references/`; figure design, style, engines and visual review are in
`.agents/skills/figure-workflow/references/`. The machine-readable skeleton is
`tools/library/chapter.toml`, and the figure artifact contract is `tools/figures/README.md`. v0.4
adds a read-only discovery layer over these materials — `library search` and the
`search-workflow` method — which is not a fifth quality gate; see
[Search is discovery, not evidence](#search-is-discovery-not-evidence). v0.5 adds the
`research-workflow` evidence method upstream of the gate and moves the reader-facing material to
the `vault/` directory; neither changes the checks or what `verified` means.

## Four layers

| Layer | Question | Mechanism | What a gap means |
|---|---|---|---|
| Mechanical readiness | Does the body have the required opening labels and numbered sections, matched checkpoint/exercise answers, no forbidden placeholder, valid local links, and at least one generated figure? | `chapter.toml` (including `[figures] minimum = 1`), `library check`, `library verify` | Note for a drafted entry; problem for a verified entry; `verify` refuses |
| Figure artifact contract | Does `vault/figures/<ID>/` have only the allowed flat files, one generator, matching PNG/SVG pairs, valid vector exports, and only chapter-owned references? | `figures check` (`FIG-1`…`FIG-5`), static and read-only; `figures build` regenerates outputs; `library verify` asks `figures` for the same static record check | Problem in the aggregate check and in `figures check`; `library verify` refuses without a verify event |
| Quality bar | Can the declared reader reach the declared objectives from this chapter alone, correctly and with honest sources — and does each figure carry its claim, match the data and read clearly? | `text-workflow` quality bar and review briefs plus `figure-workflow` design/style/review briefs; verifier and cold reader | Findings to fix before verifying; pass/fail judgement, no score |
| Editorial state | Did the chapter material at this digest pass the gate? | `library verify <ID> --note "..."` appends a `verify` event with the chapter material digest | State stays `drafted`; the gate has not been recorded |

The layers answer different questions and none substitutes for another. A clean chapter check does
not make the text correct; a green `figures check` does not make a figure clear or its data true;
a kind review does not make a package complete; and neither changes editorial state until `verify`
records it.

## The checks are floors

`tools/library/chapter.toml` declares the skeleton the tool can prove: the three opening bold
labels, the ordered H2 spine (sections 0–9 required, 10 optional), the numbering relationship
between checkpoints and their answers and between exercises and their answers, forbidden
placeholder strings, and the `[figures] minimum = 1` figure floor. The fixed readiness checks in
`tools/library/library_chapter.py` add local-link validation, own-package `<stem>.png` image
targets, non-empty alt text and an italic caption. `library check` and `library verify` apply both;
`library verify` also asks the owning `figures` tool for its static record check before it can
record a verify event.

`figures check` proves the figure artifact contract: the flat package, allowed files, one
`figures.py`, a PNG and SVG for every stem, matching draw.io exports, non-empty PNG with its
signature, parseable vector SVG with no embedded raster, lowercase-hyphenated stems, valid KNW
directory names with live entries, and every package PNG referenced from its own chapter. It never
runs a generator or an engine. `figures build` is a local development step that needs matplotlib
or the draw.io CLI where those engines are used; it is not an offline check.

Neither tool can prove that an explanation is true, that a reader follows it, that a prerequisite
is genuinely assumed rather than silently needed, that a source supports the claim next to it, that
a figure's caption states its actual claim, that the plotted data matches the worked example, or
that a figure is legible at document size. Those are quality judgments. A structurally perfect
chapter with a contract-perfect package can still teach badly or contain a wrong answer, so the
mechanical checks are floors, not quality certificates.

Mechanical readiness is still a useful gate: it removes failures that waste a reviewer's time. For
a `drafted` entry, readiness gaps — a missing figure included — are reported as notes; a draft is
expected to be incomplete and the aggregate `python tools/tools.py check` stays green. For a
`verified` entry, the same gaps are problems. `library verify` runs strict readiness and writes no
event when it fails.

The machine skeleton and the human-facing chapter form are two representations of one contract. A
pytest fixture checks that `chapter.toml` and `chapter.md` agree on opener labels and required H2
headings; that is why `library check` can stay independent of `.agents/`.

## Search is discovery, not evidence

`library search` (v0.4) is a read-only discovery aid over existing entries, not another quality
layer. It ranks candidates and returns section, line, field, snippet and `why`; it never returns a
full body, makes an answer, verifies an entry or changes editorial state. The default `live` search
includes `drafted` entries and puts `verified` first on ties; `--state verified` narrows to verified
material for an authoritative answer, while `--state drafted` exposes an explicitly unverified
gap. The state comes from the unchanged journal fold only; search does not compute the chapter
material digest, so a `verified` hit may be `changed since verified` and must be checked against
the catalog or `library check` before it is presented as current verification. Search does not
strengthen the verified label.

A search hit is not coverage and a snippet is not the section. The
[search-workflow skill](../../.agents/skills/search-workflow/SKILL.md) defines the method that
turns candidates into an answer: read the full matched sections at the reported path and line,
cite `KNW… §` for every load-bearing claim, state verified/drafted/retired labels, preserve
conflicts and report gaps. Search adds no check rule, no STM and no state; the quality model and
`library verify` are unchanged. The decision is
[ADR 0014](../decisions/0014-search-is-a-read-only-library-command.md).

## Research is upstream of the gate

The quality bar requires every load-bearing claim to have a public, authoritative source with a
usable locator. The
[research-workflow skill](../../.agents/skills/research-workflow/SKILL.md) owns how that evidence
is found and recorded before drafting: a brief tied to the declared reader, objectives and scope;
opened sources; a source ledger and evidence map in scratch; and visible conflicts, limits and
gaps. It is not a check layer, a record type, an editorial state or a substitute for independent
review. A research note can be wrong; the verifier still opens the sources, checks their locators
and re-derives the chapter's claims and data, while the cold reader tests whether the declared
entry alone teaches. Missing research is a reason not to draft a load-bearing claim confidently,
not a pass or fail field in `library verify`. The decision is
[ADR 0016](../decisions/0016-research-is-a-first-class-method-skill.md).

## Figure material and its quality

### The figure floor

`[figures] minimum = 1` makes a generated figure part of every chapter. Readiness requires at
least one Markdown image whose relative target resolves inside the entry's own
`vault/figures/<ID>/` package, and both
`figures check` and readiness reject an image outside that package. Tables, prose, external URLs
and arbitrary local images never replace the floor. One is a floor, not a quota: whether the figure carries
its claim, whether more than one is needed, and where each sits are quality judgments, not counts.
A draft's missing figure is a note; a verified entry's is a problem; `library verify` refuses a
chapter below the floor.

### Two engines, one style

The figure's job chooses the engine:

| Figure's job | Engine | Why |
|---|---|---|
| Data plot, formula-driven geometry, simple annotated schematic | matplotlib through `tools/figures/figure_style.py` | Exact data coordinates, equation-driven geometry and a local Python dependency already present |
| Layered structure — block diagram, pipeline, state machine, architecture | draw.io + ELK through `tools/figures/figure_drawio.py` | A real graph model and automatic layout; hand-positioning every box and arrow does not generalise |
| Geometry-critical — mechanism, construction, force/velocity layout | draw.io with `layout=None`, or formula-driven matplotlib | The geometry is the message; a layout engine must never move a perpendicular or a construction |

Engine choice is a quality decision recorded by the `figure-workflow` skill, not a check rule:
`figures check` accepts either engine when the artifact contract holds. If two engines are
plausible, build both and compare the opened PNGs. Both engines follow one semantic visual system
— Okabe-Ito role colours, ink text, tints, a type/line/marker hierarchy and CJK-capable type — so
the corpus reads as one system rather than as a pile of defaults. Matplotlib implements the
system in `figure_style.py` (including the 7.4-inch normal width, 240 dpi PNG and editable SVG);
for draw.io the same roles, ink, type and CJK family are authoring rules in the `.drawio` source,
while `figure_drawio.py` only runs layout and exports. The method and tokens are in
`figure-workflow/references/style.md` and `engines.md`.

### What figure review adds

`figures check` cannot see meaning or readability. The figure quality review therefore sits inside
the chapter's existing review passes, not in a third pass, a second approval or a queue:

- **Author check (preparation).** The author opens every produced PNG at document size, walks the
  checklist in `figure-workflow/references/review.md`, and fixes the generator or source. This is
  not an independent pass.
- **Verifier.** Recomputes plotted and encoded values from the prompt or sources, checks units,
  scales and labels, opens every PNG, compares the figure with its caption, alt text and the
  worked example, and reports findings with evidence and what was not checked.
- **Cold reader.** Uses only the chapter and the knowledge it declares; says what each figure
  shows, why it is there, and how it supports the neighboring claim; reports figures that do not
  connect to the prose or are not explained.

The figure review uses the same findings form, scope classes and `library verify --note` fields as
the text reviews; its evidence goes into `verification`, `cold`, `findings`, `not_checked` and
`evidence`. There is no figure score, level or approval state.

## The quality bar is pass/fail, not a score

The bar asks whether the chapter is *closed* for the reader, prerequisites and objectives it
declares at the opening: every required term, symbol, premise, step, example, answer and source
appears before it is needed, the exercises cover the objectives, and the chapter does not depend
on knowledge outside its declared scope. It also asks whether the content is correct, well
explained, honest about its sources and boundaries, and whether its figures and tables do their
job. The eight closure items and seven quality dimensions live in `text-workflow/references/quality.md`;
figure-specific acceptance is in `figure-workflow/references/review.md`. They are reviewed with
judgment rather than counted.

There is no score, no level and no finding quota. A number would collapse distinct findings into
one value, give false precision and invite optimizing the number rather than fixing the chapter.
A pass/fail judgement with located findings — and an explicit list of what was not checked —
keeps the evidence visible. Reviewers do not invent findings to fill a quota.

## Two reviewers, two different failures

The author knows what they meant and cannot read the chapter naively. Two fresh-context reviews
look for different failures, and the author remains the only writer:

- **Verifier.** Recomputes from the prompt and sources, without trusting the author's answers:
  every worked example, numbered answer, numeric checkpoint and figure datum; opens every PNG;
  checks that units, scales and labels agree with the text; opens the load-bearing sources and
  checks their locators. Output: findings with location, severity, evidence and the smallest fix,
  plus what was not checked. This catches wrong arithmetic, broken derivations, unsupported or
  mislocated sources, inconsistent numbers and figures that do not match their data.
- **Cold reader.** Reads with only the entry knowledge declared at the opening, attempts
  checkpoints and exercises before reading the answers, and reports blockers: undefined terms,
  hidden prerequisites, objectives not covered, unexplained figures or tables, places where the
  steps skip a reason. This catches failures of closure that the author can no longer see.

The reviewer briefs, the output format for findings and the scope classes (new, substantive,
targeted, editorial) live in `text-workflow/references/review.md`; the figure-specific briefs and
checklist are in `figure-workflow/references/review.md`. New and substantive work needs both
reviewers and reviews every figure; targeted work at least rechecks the examples, answers, figures
and sources it touches, and adds a cold read when reader understanding changed; editorial
check-only work records `cold=not_applicable` and changes no figure meaning. The tool checks that
the note is non-empty and contains the five review fields; it cannot judge whether the declared
scope is honest. That is a judgment for the reviewer and the skills, not a fact the tool can prove.
The author's open-PNG check is preparation before any of this, not a substitute for it.

Fresh context is not statistical independence. What makes the review independent is that the
verifier derives answers from the prompt and sources without reading the author's answer first,
and that the cold reader reads without the author's context. For important chapters, another
model family can add distance; recomputation, source checks and opened figures are the
substantive checks.

## `library verify --note` records the gate

The note is one line with semicolon-separated fields:

```text
scope=...; verification=...; cold=...; findings=...; not_checked=...; evidence=...
```

`evidence` is optional and may point at a commit, scratch note or the figure review. The tool
requires the note to be non-empty, requires the five review fields to be present, and requires the
chapter to pass strict readiness including the figure floor and the owning figures tool's static
record check; it cannot judge whether the scope was honest or the review was good. On success,
`library verify` appends a `verify` event with the
current **chapter material digest**, updates editorial state to `verified`, and regenerates the
catalog. For a chapter with a figure package the digest covers the canonical body and every file
in `vault/figures/<ID>/`; for a chapter with no package or an empty package it is the body-only digest.

There is no owner `accept` command, no `submit` command and no review queue. The gate is recorded
by the session that ran the reviews. The owner reads the verified catalog; if the chapter should
change, the owner asks for a revision or uses `library revise <ID> --reason "..."`, or withdraws
it with `library retire <ID> --reason CODE --note "..."`.

## `verified` is not truth and not acceptance

`verified` means: the chapter material at the recorded digest passed the quality gate at the time
of the `verify` event. It is a bounded claim, not a truth certificate.

- **It is bound to material.** The chapter material digest covers the body after frontmatter (line
  endings normalized, trailing whitespace stripped) and every file in `vault/figures/<ID>/` — PNG, SVG,
  generator and `.drawio` source — sorted by relative path and read as bytes. A frontmatter edit or
  `library touch` does not change the digest; an edited body or any changed figure file does. A
  verified chapter whose material no longer matches is `changed since verified` until it is
  verified again: after the catalog is regenerated the catalog marks the drift and `library check`
  reports a note, not a failure. A retired chapter whose material no longer matches its recorded
  digest is a problem (`JRN-3`): retirement keeps a snapshot of the material.
  Because those package bytes are hashed, `.gitattributes` marks `vault/figures/** -text`: a
  checkout must preserve their line endings rather than normalize them. Do not remove that rule;
  changing a figure package means rebuilding it and re-verifying, not letting Git rewrite it.
- **It can expire.** Sources change, readers change and reviewers miss things; `not_checked`
  records what the review did not cover. A new verification is a new event, not a rewrite of
  history. Re-verifying the current material is allowed directly from `verified` (a
  self-transition), or `revise` can reopen the entry to `drafted` before editing. After a figure
  change, rebuild with `figures build`, rerun the affected figure review and verify again.
- **It is not owner acceptance.** The owner is not a reviewer of record and does not approve
  entries; `submitted` and `accepted` states do not exist. A verified entry can still be revised
  or retired at any time.
- **It does not hide withdrawals.** A retired entry keeps its history and can be restored to
  `drafted`, but verification is not restored: it must pass the gate again.
- **v0.2 compatibility.** A v0.2 verified entry with no figure package keeps its body-only digest
  and is not marked as drift for lacking one. The v0.3 figure floor still applies: it is reported
  as missing until the chapter gains a generated figure, and `library verify` refuses until one
  exists. A new `verify` then records a chapter material digest including the package.

The state vocabulary, events, journal schema, material digest and drift rules are owned by
[tools/library/README.md](../../tools/library/README.md); the decisions are
[ADR 0009](../decisions/0009-knowledge-entries-have-a-verified-lifecycle.md),
[ADR 0010](../decisions/0010-chapters-follow-a-textbook-form-and-a-quality-gate.md),
[ADR 0011](../decisions/0011-figures-are-generated-dual-engine-chapter-assets.md),
[ADR 0012](../decisions/0012-verified-chapters-bind-their-figure-package.md),
[ADR 0013](../decisions/0013-text-and-figure-workflows-are-separate-skills.md) and
[ADR 0014](../decisions/0014-search-is-a-read-only-library-command.md).

## Where the pieces live

| Piece | Home | Role |
|---|---|---|
| Chapter form | [chapter.md](../../.agents/skills/text-workflow/references/chapter.md) | The exact copyable reading shape, in the reader's language |
| Quality bar | [quality.md](../../.agents/skills/text-workflow/references/quality.md) | Closure checklist and pass/fail dimensions |
| Review briefs | [review.md](../../.agents/skills/text-workflow/references/review.md) | Verifier and cold-reader briefs, scopes, note format |
| Research method | [research-workflow SKILL.md](../../.agents/skills/research-workflow/SKILL.md) | When and how to frame the brief, open sources, map evidence and hand off gaps before drafting |
| Evidence reference | [evidence.md](../../.agents/skills/research-workflow/references/evidence.md) | Source hierarchy, evidence-map fields, coverage and conflict checks |
| Figure design | [figure.md](../../.agents/skills/figure-workflow/references/figure.md) | One claim, five roles, engine selection, caption/alt and placement rules |
| Figure style | [style.md](../../.agents/skills/figure-workflow/references/style.md) | Shared semantic roles, type, line and marker hierarchy, accessibility |
| Figure engines | [engines.md](../../.agents/skills/figure-workflow/references/engines.md) | Scaffold, matplotlib and draw.io mechanics, assertions, build and check |
| Figure review | [review.md](../../.agents/skills/figure-workflow/references/review.md) | Open-PNG check, verifier recomputation, cold-reader figure comprehension |
| Readiness skeleton | [chapter.toml](../../tools/library/chapter.toml) | Machine-checked structure, numbering and `[figures] minimum = 1` |
| Figure contract | [tools/figures/README.md](../../tools/figures/README.md) | Package, engines, commands, config lookup and `FIG-1`…`FIG-5` |
| Lifecycle and journal | [tools/library/README.md](../../tools/library/README.md) | States, events, chapter material digest, drift, commands and checks |
| Search contract | [tools/library/README.md](../../tools/library/README.md) | Read-only search command, fields, state filters, JSON shape and boundaries |
| Search method | [search-workflow SKILL.md](../../.agents/skills/search-workflow/SKILL.md) | When and how to turn `library search` candidates into a cited, state-aware answer and gaps |
| Text method | [text-workflow SKILL.md](../../.agents/skills/text-workflow/SKILL.md) | When and how to run chapter drafting, review and the editorial loop |
| Figure method | [figure-workflow SKILL.md](../../.agents/skills/figure-workflow/SKILL.md) | When and how to design, build and visually review figures |
| Delegation method | [subagent-workflow](../../.agents/skills/subagent-workflow/SKILL.md) | Optional basic skill for running independent verifier/cold-reader workers with disjoint scopes and exact evidence |

These are not copies of one another. The docs page explains the design; the skills are what an
author or reviewer loads when acting; the tools enforce the mechanical floors. A change to the
chapter form changes `chapter.md` and `chapter.toml` together in one template release; a change to
the figure contract changes the `figures` owner README, the style or drawio helper and the
`figure-workflow` references together.
