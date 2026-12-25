# 0016 — research is a first-class method skill

- **Status:** Accepted
- **Date:** 2026-12-25
- **Supersedes:** —
- **Superseded by:** —

## Context

The knowledge workflow begins with the owner's question and ends with a verified chapter whose
load-bearing claims have public, authoritative sources with usable locators. The repository
already names external research as `research-workflow` in several current docs, and
`search-workflow` explicitly distinguishes local-library answers from external research. Yet the
shipped skills were only `text-workflow`, `figure-workflow`, `search-workflow`,
`state-transition-matrix` and `subagent-workflow`; the workspace's general `research-workflow`
was not part of the knowledge checkout. `text-workflow` started at drafting and left the
evidence-gathering method implicit, while only the later quality bar and verifier required source
closure.

The general research method in the workspace is useful, but its stop rule is decision-oriented.
Writing a chapter needs coverage tied to declared reader, objectives and scope, a source
selection and locator standard, a claim-to-evidence map, and explicit handling of conflicts,
limits and gaps. A bare copy of a general skill would not make that seam clear.

## Decision

- Add `.agents/skills/research-workflow/` as a sixth template-owned method skill, with a
  self-contained `SKILL.md` and `references/evidence.md`. It owns the research brief, source
  ledger, evidence map and source-quality checks for a new or substantively changed chapter.
- Adapt the method to chapter evidence rather than copying the workspace's general decision
  method unchanged. The brief is tied to the declared reader, objectives and scope/non-coverage;
  the evidence map links each load-bearing claim or objective to an opened source, a usable
  locator, exact support, qualifiers and limits; conflicts, counter-evidence and gaps stay
  visible. The stop rule is coverage of the chapter's claims and objectives, not a decision or
  the first satisfying hit.
- Keep research separate from local search, chapter authoring, figure work and verification.
  `search-workflow` remains the local-library question method; `text-workflow` owns the chapter
  form, review and editorial state; `figure-workflow` owns figures. The verifier still opens
  sources, checks locators and judges correctness independently; the cold reader tests whether
  the declared entry alone teaches from the declared reader's knowledge. A research note is
  never verification proof.
- Research owns no area, record, field, command, journal event, state, persisted evidence store or
  check. The brief, source ledger and evidence map live as files in one disposable `tmp/scratch`
  entry; the chapter's citations remain inline and the library's records are unchanged.
- Wire research into `text-workflow`: read `research-workflow` before a new or substantive
  change, build the evidence base before drafting, revisit affected evidence after review
  findings, and use the existing research for targeted or editorial changes with a stated reason
  if no new research is needed.
- Update the current skill lists and counts from five to six, the architecture and quality model,
  and the template documentation. Historical statements of "five" remain historical, as ADR 0014
  already records the v0.4 count.

The workspace's general `research-workflow` remains in the workspace for general research tasks;
the knowledge copy is a self-contained, intentionally adapted edition. The existing
`state-transition-matrix` and `subagent-workflow` copies follow the same pattern of each template
owning a self-contained method.

## Rationale

Research is upstream of a chapter: the quality bar's source closure cannot be met by adding
citations after drafting. Making the evidence method a first-class skill fills a concrete gap in
the knowledge workflow and makes the checkout self-contained for an agent session that starts
from a user question. It also gives the research output a usable handoff — the evidence map and
its gaps — without inventing a durable evidence record before the corpus shows that notes are
insufficient.

Keeping the method separate from `text-workflow` avoids burying a large source procedure inside
an already detailed chapter skill and preserves clear judgement boundaries. Keeping it separate
from `search-workflow` keeps external evidence distinct from library evidence. The verifier's
independent source check is still the gate evidence; research quality is judged by whether the
author has traceable, correctly read support, not by a new score or review state.

## Consequences

- `.agents/skills/` has six skills: `research-workflow`, `text-workflow`, `figure-workflow`,
  `search-workflow`, `state-transition-matrix` and `subagent-workflow`; all are template-owned.
- `text-workflow` has an explicit research step before drafting and a return path for source
  findings; its verifier brief states that research notes are not a substitute for opening
  sources. No library command, schema, journal event, digest, catalog view or check domain changes.
- Documentation counts and lists, the docs router, architecture/roles/concepts/tool-design,
  quality model and template migration notes name the research method; the skill package check
  validates the new package like any other skill.
- Research notes stay disposable scratch; if evidence becomes durable material later (for
  example an audited source store or per-entry evidence directory), that requires a new record
  design and ownership decision, not an implicit side effect of this skill.
- The workspace and knowledge copies can drift because each template is self-contained; that is
  accepted for portability. The knowledge copy is the one to adapt when its chapter research
  method changes.

## Revisit when

Revisit if the library adopts a different chapter form or multiple subject-specific research
briefs, if durable evidence or source-health records become necessary, or if a harness can share
skills across checkouts without breaking each template's self-contained package. Revisit the
method after real chapters show which evidence-map fields are used and which source checks fail.
