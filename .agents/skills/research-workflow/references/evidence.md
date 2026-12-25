# Evidence for a knowledge chapter

Research produces a defensible evidence base for a chapter, not a longer bibliography. This
reference defines what counts as evidence, how to record it and how to check that the chapter's
claims are covered.

## Evidence roles

- **Load-bearing claim** — a definition, mechanism, result, comparison or limit that the chapter's
  explanation, worked example or answer depends on. It needs a public, authoritative source with a
  usable locator and a check that the source supports the claim as stated.
- **Context or orientation** — background that motivates the question or places an idea in a
  tradition. A good survey, monograph or textbook can support this.
- **Illustration or constructed example** — a teaching device, dataset or numerical example made for
  the chapter. Label it as constructed; its arithmetic must still be checked. Do not imply that a
  source reported a number you chose.
- **Lead** — a search result, abstract, conversation or popular account worth opening. A lead is
  not evidence until its underlying source is read and recorded.

## Choosing sources

Match the source to the claim rather than ranking source types mechanically. For load-bearing
claims, prefer the closest reliable witness to the fact:

| Source kind | Strong use | Check before relying on it |
|---|---|---|
| Primary research report, dataset, benchmark or technical report | A specific result, mechanism, measurement or method | Peer-review status; sample, conditions and assumptions; version, erratum or retraction; whether the result generalises |
| Standard, specification or official versioned documentation | Definitions, requirements, interfaces and current product behaviour | Version and date; default scope; whether the page is current; whether a later release changed it |
| Systematic review, handbook, authoritative textbook or monograph | Synthesis, established definitions, context and competing positions | Publication date; selection criteria; whether a contested point needs the underlying primary works |
| Expert commentary, thesis, lecture notes or well-sourced technical article | Interpretation, a useful explanation, locating primary work | Author's basis; whether it reports primary evidence or only repeats another summary |
| Blog, wiki, forum, Q&A, encyclopedia or vendor marketing | A lead, context or non-load-bearing illustration only | Never load-bearing support; trace the claim to its authoritative source |

These are defaults, not a hierarchy of prestige: a primary paper can be weak, a textbook can be the
best synthesis of a settled definition, and an official documentation page can be wrong or stale.
Read the source, state its limits and prefer corroboration where it matters.

A non-authoritative or unverified source cannot support any load-bearing claim; it may be a lead
to better evidence, context, or a clearly labelled non-load-bearing illustration. The chapter's
quality bar requires a public, authoritative source for every load-bearing claim.

For a time-sensitive claim, record the access date and the version or publication date. For a
stable theoretical claim, prefer the original statement and a current authoritative synthesis over
a recent popular retelling. When a source is retracted, superseded or corrected, record that and do
not build on the old statement.

## Reading and recording a source

1. Open the full text, not just the title or abstract. Read the definitions, assumptions, methods,
   results and limitations that bear on the claim.
2. Write the claim as one precise sentence, including conditions, units and population or setting.
3. Capture a locator that another reader can follow: DOI or stable URL plus a section, theorem,
   table, figure, page or paragraph. Check that the locator lands on the passage you read.
4. Quote sparingly and exactly, or paraphrase closely without strengthening the claim. Record what
   the source does **not** establish and any assumption that limits use.
5. Record access date, version and known errata; note when you could not open a source or only read a
   partial version.

If a source cannot be opened, it is unchecked. Do not cite it as support. If it is load-bearing and
no accessible source replaces it, the chapter must narrow its scope or record the gap.

## Scratch entry layout

Create one scratch entry for the research task with all four `tmp scratch new` flags. Its
`NOTE.md` is the entry note: an H1 followed by `**What:**`, `**Why:**` and `**Discard when:**` in
that order, with no `##` sections. Put the working material in additional files in the same
scratch entry directory; additional files are allowed. A simple layout is:

- `BRIEF.md` — the research brief: question, reader, objectives, scope, stop rule;
- `SOURCES.md` — the source ledger: full references, versions, access dates and read status;
- `EVIDENCE.md` — the evidence map: claim/objective rows, locators, support and limits.

The ledger and map may share one evidence file if that is easier to use. The scratch entry is
disposable and is never a library record; see `tools/tmp/README.md` for the exact scratch
contract. Do not add a persistent evidence directory or a new record type.

## Source ledger

Record every source that reaches the evidence map as a source key (`S1`, `S2`, ...) with:

- full reference: authors or organisation, year, title, venue if relevant, and stable DOI/URL;
- version, publication or access date, and the part inspected (full text, section, abstract only,
  or inaccessible);
- why it is relevant and its source role (primary evidence, synthesis, context or lead); and
- known erratum, retraction, revision or access limit.

The source ledger is the bibliographic record behind the keys; the evidence map records what each
opened source supports for this chapter.

## Evidence map

Keep one map per research task in the scratch entry's evidence file. Add rows only for claims and
objectives this chapter will use.

| Field | Content |
|---|---|
| Claim / objective | Stable local label and the exact claim or objective it serves |
| Source | Source key from the ledger and a short citation; full details in the ledger |
| Locator | Section, theorem, page, table, paragraph or dataset field that was opened |
| Support | What the passage says, in a precise paraphrase or short exact quotation |
| Role and strength | Primary evidence, synthesis, context or illustration; strong or partial support |
| Limits and qualifiers | Assumptions, setting, date, version, units and what the source does not settle |
| Status | supported, qualified, conflicting or gap |

A useful coverage view places every objective and load-bearing claim against at least one row.
Identify:

- claims with no row (a gap);
- rows whose source does not match the objective they were meant to serve;
- objectives that the sources cannot reach, which means narrowing the scope or changing the
  research question;
- contradictions or differing conditions between sources; and
- load-bearing claims that depend on a single weak or indirect source.

## Stress checks

- **Strongest alternative:** what would a critic or a different result say? Was it searched for?
- **Scope:** do the sample, model, theorem assumptions, hardware, jurisdiction or date transfer to
  the reader's case? Is the chapter overclaiming generality or causation?
- **Measurement:** are units, baselines, denominators and comparison conditions clear and
  consistent with the chapter's examples and figures?
- **Time:** is this a stable fact or a current-state claim? Check the appropriate date and version.
- **Citation chain:** did you read the primary work, or only a summary that cites it? Open the
  primary work for load-bearing claims when it exists; do not launder a citation you did not check.
- **Quotation:** does the exact wording mean what the paraphrase says? Does the source hedge where
  your paraphrase is confident?
- **Counter-case:** preserve disagreement and its reason. A conflict is a finding for the author and
  readers, not an inconvenience to hide.

## Handoff and gaps

Tell the chapter author:

- which claims are ready for the explanation and examples, and which sources must be cited inline;
- the conditions and limits that belong in §5 (limitations/next steps);
- any claim that must be narrowed, qualified or dropped from the declared scope;
- the checked inputs for worked examples, tables and figures;
- what remains unread, conflicting or not checked.

The author writes and cites; this skill does not draft prose, set editorial state or record a
verification. Research notes stay in scratch and can be discarded when the work is done. If a review
finding changes a source or claim, reopen the affected rows, re-read the sources and hand the
updated map back through the normal `text-workflow` review and verification path.
