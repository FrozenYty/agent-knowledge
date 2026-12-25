---
name: research-workflow
description: "Build the evidence base for a knowledge chapter — frame the question and chapter brief, gather authoritative sources, map claims to locators, expose conflicts and limits, and hand a traceable evidence map to chapter authoring."
---

# Research workflow

This is the method for turning the owner's question into evidence for a knowledge chapter. It
produces a research brief, a source ledger and an evidence map, then hands them to `text-workflow`,
which owns drafting, review and editorial state. It does not write chapter prose, build figures or
record verification; it owns no area, command, record or state. Create one disposable scratch
entry under `tmp/scratch/`; its `NOTE.md` carries only the required note fields, while the brief,
source ledger and evidence map are working files in the same entry directory. They are disposable
material, never a new library store.

## When to use

- The owner asks a question that should become a new knowledge chapter or a revised part of one.
- A chapter needs evidence before its scope, objectives or load-bearing claims can be fixed.
- A verified or drafted chapter needs a source refreshed, a disputed claim checked, or new evidence
  added after a review finding.
- You need to separate what a public source actually supports from what the chapter currently says
  or from what you remember about the topic.

## When not to use

- The question can be answered from the local library alone: use `search-workflow` and report its
  gaps; do not present external findings as library evidence.
- You are drafting, reviewing, revising, verifying or retiring a chapter: use `text-workflow` and
  `figure-workflow` for their parts. This skill supplies evidence; it does not decide the editorial
  result.
- A one-off question needs a direct answer and will not feed a chapter. Answer it directly, state
  the source and any uncertainty, and do not create research scaffolding for its own sake.
- You are looking for a source that confirms an answer already chosen. Research is a search for what
  holds, including what does not; start from the question, not from the desired conclusion.
- You would replace independent verification with your own research note. The verifier still opens
  the sources, checks their locators and re-derives the chapter's claims; the cold reader tests
  whether the declared entry alone teaches, not source correctness. A research note is never
  verification proof.

## Before you start

- Run `python tools/tools.py spec`; if the library tools are absent, stop and report the missing
  capability instead of inventing a store or hand-editing library state.
- For a revision, read the current entry and the catalog through the owning commands; use
  `search-workflow` to see what the local library already says. Local chapters and external sources
  are different evidence and stay labelled as such.
- Confirm the session can search and open external sources. If it cannot, record the access gap;
  never reconstruct a citation, quote, number or locator from memory.
- Read the chapter form and quality bar through `text-workflow` before fixing the research brief:
  the brief serves the declared reader, objectives, scope and non-coverage, not an unbounded topic
  survey.
- Create one disposable scratch entry with all four required flags, for example:
  `python tools/tools.py tmp scratch new --title "Research: example chapter" --what "Research brief, source ledger and evidence map for an example chapter" --why "Evidence base for drafting and review; disposable scratch" --discard-when "The chapter is verified or the research is abandoned"`.
  Its `NOTE.md` contains only the H1 and the `**What:**`, `**Why:**` and `**Discard when:**` fields
  in that order, with no `##` sections. Put the brief and the source ledger/evidence map in
  additional files in that entry directory (for example `BRIEF.md`, `SOURCES.md` and
  `EVIDENCE.md`); additional files in a scratch entry are allowed. Do not put `##` sections in
  `NOTE.md`, and do not add a record, field, journal event, catalog page or persistent evidence
  directory.
- Read `references/evidence.md` for the source hierarchy, scratch layout, source-ledger and
  evidence-map fields and coverage checks.

## Method

1. **Frame the research brief.** State the owner's question in one sentence, then list the chapter
   reader, learning objectives and scope/non-coverage the chapter must serve. Turn the question into
   a small set of research questions: definitions and mechanisms, evidence for each load-bearing
   claim, worked-example or figure data, and the strongest limits, alternatives or disagreements.
   Mark which claims are load-bearing (the chapter would be wrong without support) and which are
   context, illustration or a constructed teaching example. State what would be sufficient and what
   is outside the scope; this is the stop rule. Keep the brief short enough to use.
2. **Search broadly, then follow the evidence.** Begin with the concepts, canonical names and likely
   source types; search in the relevant literatures and languages as needed. Use surveys and
   textbooks to orient, then follow their references, errata and correction history to the primary
   work. Search for criticism, replications, conflicting results and edge cases as deliberately as
   for support. Record useful candidates and why they are promising; an unexamined search result is
   not evidence.
3. **Open the source and check its claim.** Read the full text beyond the abstract or summary. Check
   the definitions, assumptions, methods, sample or conditions, units, version and date. Capture
   the exact passage, section, theorem, table, page or paragraph that supports the claim, and say in
   your own words what that passage does and does not establish. Prefer the original report,
   standard, specification or official versioned documentation for load-bearing claims; use a
   survey or textbook for synthesis and context, and trace contested points to the underlying
   work. If a source cannot be opened, record that; it is not checked evidence.
4. **Build the evidence map.** In the evidence file map each load-bearing claim or objective to:
   the exact claim it supports, the source, a usable locator, a quotation or precise paraphrase,
   its strength and qualifiers, and limits, conflicts or gaps. Distinguish what the source says,
   what you infer from it, and any example or number you constructed for teaching. A source on a
   reading list that supports no named claim is not evidence for this chapter. Keep a coverage view:
   every objective and load-bearing claim has a row or an explicit gap.
5. **Stress-test the evidence.** Look for a source that would change the claim, not only one that
   agrees. Check whether the source applies to the chapter's objects, setting, units and time; check
   that a result has not been stated more strongly than the study, conditions or consensus allow.
   Look for newer work or a changed standard when the claim is time-sensitive. If sources disagree,
   map the disagreement and the reason; do not average it away or quote only one side. Mark any
   claim that must be narrowed, qualified or removed from scope.
6. **Hand off to chapter authoring.** Give the author the brief, evidence map, strongest counter-case
   and unresolved gaps. Say which claims are ready for §2, which limits belong in §5, which questions
   need a different scope, and which examples or figure data have checked inputs. Do not draft the
   chapter's prose here and do not record verification. The author decides the teaching shape;
   `text-workflow` remains accountable for the chapter and its sources.
7. **Return for a review finding.** When the verifier or the author identifies an unsupported,
   mismatched or stale source, reopen only the affected research questions. Re-read the source,
   search for a better one if needed, update the map and say what changed. Hand the revised
   evidence to the author for the content change; the required review and verification are
   repeated through the normal chapter workflow. Your earlier research is not a substitute for
   that independent check. The cold reader tests closure from the declared entry; leave claim and
   source correctness with the verifier.
8. **Close with visible limits.** Record what was not checked, the version or date for
   time-sensitive sources, unresolved disagreements and scope gaps. Stop when every objective and
   load-bearing claim is covered or explicitly excluded; do not keep browsing to avoid a decision.
   Leave the library, journal, catalog and figure packages untouched.

## Done when

- A short research brief names the question, reader, objectives, scope and stop rule.
- Every load-bearing claim and learning objective has a traceable source, locator and note of what
  it supports, or an explicit gap that narrows the chapter or is recorded as not checked.
- Each cited source was opened and its actual support checked; definitions, conditions, units,
  versions and dates are recorded where they matter, and unsupported recall was not used.
- Primary or authoritative sources carry the load-bearing claims, with secondary syntheses used for
  orientation or context; no fabricated, unread or merely decorative citations remain.
- Counter-evidence, disagreement, assumptions and qualifiers are visible in the map and handed to
  the author instead of being smoothed away.
- The author has the evidence map and gaps, knows which claims are ready, and owns the chapter;
  research notes remain disposable scratch, and no library or editorial state changed.

## Failure modes

- Memory, a fluent explanation or a single search hit was treated as evidence; no source was opened.
- The search stopped at the first agreeing source, with no counter-case, replication or newer work
  check.
- A blog, answer site, abstract, encyclopedia entry or a paper's title was used for a load-bearing
  claim where a primary report, standard or full text was needed.
- A citation exists but supports a weaker, different or narrower claim than the chapter states; a
  chain of secondary citations was laundered without opening the underlying source.
- A locator, quotation, page, theorem number or citation was fabricated or guessed from memory.
- Stable theory was sourced from an outdated summary, or current documentation was cited without its
  version or date; retractions and errata were ignored.
- The evidence map is only a reading list, with no objective or claim linkage and no coverage check.
- The author narrowed the chapter silently to fit the sources, or hid a conflict by quoting only one
  side; a gap was filled with confident prose.
- Research continued without a stop rule, or was stopped because the first satisfying answer
  appeared to settle the question.
- The research note was treated as a verification proof, the verifier skipped opening sources, or
  the researcher edited the chapter or recorded an editorial event.
- `NOTE.md` has sections or misses a required field, or a new record, evidence directory or other
  durable store was created for research that the library does not own.

## Example

An owner asks for a chapter on whether a technique improves a result in every setting. The brief
separates the definition, the headline claim, the conditions and the measurement from a constructed
teaching example. The researcher finds an original evaluation, a later replication and two
critiques; the primary papers show the effect only under one stated assumption, while a popular
summary drops that condition. The evidence map records the exact passages and locators, marks the
popular summary as a lead rather than load-bearing support, and hands the author a qualified claim:
the chapter explains the effect and its boundary instead of asserting a universal rule. The author
writes and cites the primary sources inline; the verifier still opens them independently.

## Resources

| Resource | Use when |
|---|---|
| `references/evidence.md` | Choosing sources, recording verified evidence, mapping claims to objectives and checking coverage before writing. |
