# Figure review

Figure review is the figure part of the chapter quality gate, not a third review pass, a second approval state, or a separate queue. The verifier and cold reader roles, the scope rules, the overall findings form, and the `library verify --note` format are defined in `text-workflow/references/review.md`. This file supplies the figure-specific briefs, checklist, severity guidance, and evidence that those reviews use. The author remains the only writer.

`figures check` is a static floor: it checks packages, outputs, source files, paths, and references. It cannot judge the claim, the data, legibility, or style. The author opens the PNG; the verifier recomputes the data and opens the PNG; the cold reader says what each figure shows and why. No score is produced.

## Who checks what

| Role | Figure responsibility |
|---|---|
| author | Builds the figure from its generator, opens every PNG, applies this checklist, fixes findings from the generator/source, and hands the built package and review evidence to the text-workflow gate. This is preparation, not an independent pass. |
| verifier | Recomputes every plotted or encoded value from the prompt and stated inputs, opens each PNG at a readable size, checks the figure contract and claim, and reports findings and `not_checked`. Does not rewrite. |
| cold reader | Reads with only the chapter and its declared entry knowledge; for each figure says what it shows, why it is there, and how it supports the neighboring claim. Reports stalls, ambiguity, and unreadable or unexplained figures. Does not rewrite. |

The chapter's review scope sets the depth. For `new` and `substantive` work, the verifier and cold reader review every figure. For `targeted` work, the verifier re-derives and opens every changed figure and checks the closure it affects; a cold read is required if reader understanding changes. `editorial` work does not change figure meaning and still runs the static checks. Use the full scope definitions in `text-workflow/references/review.md`.

## Author brief

Before requesting review:

1. Run `python tools/tools.py figures build [<KNW…>]` from the repository root and open the resulting PNG at its document size, not at a thumbnail.
2. Check the figure against its one-sentence claim, its role, the chapter caption, and the alt text. If the claim or caption is changing, agree the wording with the `text-workflow` author; do not edit chapter text in the figure review.
3. Walk the checklist below. Fix defects in `figures.py` or the `.drawio` source, rebuild, and open the new PNG. Never edit a PNG or SVG by hand.
4. Run `python tools/tools.py figures check` and confirm the static contract passes. Hand off the package, the opened PNGs, and any evidence notes to the chapter gate.

## Verifier brief

You are the verifier. Your question is whether the figure is true to its data and its claim and whether the artifact supports that claim, not whether it is pleasant.

1. Read the figure's claim from the chapter caption and the neighboring prose. State in one sentence what the figure is supposed to establish. If you cannot, report a blocking claim/placement finding.
2. Recompute the data from the prompt, stated inputs, and load-bearing sources before comparing with the figure. Check plotted values, intervals, ordering, counts, units, axis ranges, scales, labels, highlighted points, and the trend or relationship the caption asserts. For a schematic, check that the steps, arrows, labels, and grouping encode the mechanism the prose claims.
3. Open the PNG at full readable size. Check for clipping, overlapping text, unreadable type, missing units or labels, misleading scales or colour-only distinctions, and a figure that is not the one the caption describes. Check the SVG/source contract only as evidence of reproducibility; it is not a substitute for the opened PNG.
4. Check reproducibility: the generator and, where present, the `.drawio` source rebuild the PNG and SVG; the source is semantic and matches the exported result; no screenshot or raw editor dump is being presented as a generated figure. State what you did not open or recompute under `not_checked`.
5. Report findings in the form below. Do not rewrite the figure or the chapter; give the minimal fix. A verification pass means the required recomputations and PNG reviews were done, no blocking finding remains, and remaining gaps are in `not_checked`.

## Cold-reader brief

You are the cold reader described in `text-workflow/references/review.md`. Use only the chapter and the entry knowledge declared there; do not read the generator or the author's notes before forming your reading.

For each figure, after reading the surrounding prose:

1. Say in your own words what the figure shows, what it is for, and how it supports the neighboring claim or task. If you cannot state it without guessing, record a finding.
2. Compare the visible elements with the caption and alt text. Does the caption's first sentence tell you the claim? Does alt describe the visible objects, axes, labels, and relationships without simply repeating the caption? Is the figure placed where you needed it?
3. Record anything unlabeled, unexplained, unreadable, ambiguous, apparently cosmetic, or inconsistent with the prose. Note if you had to leave the declared entry to interpret it. Report gaps, not edits.

A cold-read pass for figures means every figure was read in context, each could be explained and connected to its claim, and remaining comprehension gaps are recorded. Leave factual correctness and source validity to the verifier.

## Figure checklist

Use this checklist in the author's open-PNG review and in the verifier/cold-reader figure checks.

- [ ] **One message.** The figure carries one claim a reader can state in one sentence; a caption needing "and" signals a split.
- [ ] **Claim, caption, alt.** The caption is in the chapter immediately after the image and is italic; its first sentence states the claim. Alt is non-empty, describes visible elements and relationships, does not begin with the figure-number prefix, and is not a copy of the caption. The figure, caption, alt, and prose agree.
- [ ] **Role and placement.** The figure has one of the five roles (setup, process, comparison, plot, result); it sits beside the prose that uses it in the same section; the prose explains how it supports the neighboring claim.
- [ ] **Data and numbers.** Plotted or encoded values match the chapter's derivation and cited inputs; the generator asserts the load-bearing relation; no stale number or invented data. Tables used with figures agree too.
- [ ] **Units, scales, labels.** Axes and marks name quantities and units; log scales and meaningful breaks are labelled; no misleading range; labels use the chapter's terms and symbols.
- [ ] **No clipping or overlap.** Every label, tick, arrow, legend, and mark is fully visible at document size; no text collides with another object or is cut off; arrows and flow directions are clear.
- [ ] **Type size.** Title/label/tick/legend/annotation sizes follow `style.md`; no core label is smaller than the type floor and no text is below the minimum at document width. Labels are readable at the PNG's displayed size.
- [ ] **Contrast and colour plus a second channel.** Essential marks and lines are distinguishable at 3:1 or better against white, or a lighter supporting role is reinforced with an ink outline, direct label and shape/line-style cue; no low-contrast role is the sole cue for an essential distinction. Text uses ink or reference, never a role-coloured fill; every colour distinction is reinforced by a marker, line style, position, or direct label; key content survives greyscale.
- [ ] **Direct labels.** Objects are labelled in place; a legend is only a fallback for many series and has no frame or colour-only key.
- [ ] **No chartjunk.** No default 3D, rainbow scale, heavy grid or frame, decorative fill, redundant title, or visual effect that obscures the message. The mechanism, rather than the software, is visible.
- [ ] **Source and reproducibility.** `figures build` succeeds; the package has `figures.py`, PNG/SVG pairs, and optional `.drawio` source; drawio used a declared layout or `layout=None` for authored geometry as appropriate; source writeback leaves a semantic source; no screenshot or raw diagram is used.
- [ ] **Package and references.** The package is flat, stems are lowercase-hyphenated, every PNG is referenced from its own chapter, and `figures check` passes. The chapter has at least one generated figure that carries a claim, with no fixed quota beyond that floor.
- [ ] **Digest.** Figure files, generator, and sources are part of the verified chapter material digest; any change is rebuilt, reviewed, and re-verified rather than hidden under an old verification.

## Findings form

Use the same small, stable block as `text-workflow/references/review.md`: local identifier, location, severity, evidence, and minimal fix. Figure findings are part of the chapter's finding list; do not invent a second review record or a score.

```text
- FF1 — blocking — vault/figures/<KNW…>/figures.py, stem <stem>, x-axis label: ...
  Evidence: recomputed from the stated inputs as ...; the opened PNG shows ...
  Minimal fix: ...
- FF2 — non-blocking — vault/figures/<KNW…>/<stem>.drawio, step 2 label: ...
  Evidence: opened PNG shows ...
  Minimal fix: ...
```

Fields:

- **Location:** the package and stem or source, plus the visible element or chapter location (`vault/figures/<KNW…>/figures.py`, stem `<stem>`, x-axis label; caption for `<stem>`; §2 prose). Use the chapter caption number only as a reader-facing locator, not as a filename. An identifier is local to the review.
- **Severity:** `blocking` means wrong data or claim, caption/alt mismatch, a missing figure floor, a clipped or unreadable key element, missing units, colour-only encoding that hides the message, a misleading scale, a non-generated/screenshot source, a failed build or `figures check`, or a package that cannot be reproduced. `non-blocking` means optional clarity, polish, or enrichment that does not block understanding or falsify the claim. Severity is a pass/fail boundary, not a score.
- **Evidence:** the recomputation from stated inputs, the opened PNG observation (what is clipped, overlapping, illegible, or inconsistent), the source/locator, the failed command output, or the cold reader's attempted explanation. "It looks bad" or "unclear" is not evidence.
- **Minimal fix:** the smallest generator, source, style, data, caption, or alt change that resolves the finding. For a caption/alt or chapter placement change, name the chapter text change and leave it to the `text-workflow` author; do not rewrite the chapter in the review.

No finding quota applies. Report every gap that affects the reader or the truth and no padding. Blocking findings must be fixed, the changed figure rebuilt and reopened, and the affected checks repeated. Non-blocking findings may remain if recorded.

## Evidence and closure

- `figures build` succeeds from the repository root, `figures check` passes, the author opened every PNG, and the required verifier/cold-reader figure checks were done. No blocking figure finding remains, and `not_checked` names any PNG that was not opened or value that could not be recomputed.
- Record the evidence in the chapter's `library verify --note` using the fields in `text-workflow/references/review.md`: put recomputation and opened-PNG results in `verification`, the cold reader's per-figure understanding in `cold`, figure findings/dispositions in `findings`, gaps in `not_checked`, and a pointer to the figure review (stems, recomputation notes, rendered PNGs, build/check result) in `evidence`. Do not write a separate figure journal event, status, or approval.
- `library verify` binds the figure package digest together with the canonical body digest. Any change to a PNG, SVG, generator, or `.drawio` source changes the material digest; a verified chapter then becomes `changed since verified` after `library index` refreshes the catalog, until a new `verify`. Rebuild, repeat the figure review for the change, and verify again. `library touch` does not change the figure package or repair this drift.
- A green static `figures check` without an opened PNG and visual review is not a pass. A figure that has not been rendered or reviewed belongs under `not_checked`, not in a verified chapter.
