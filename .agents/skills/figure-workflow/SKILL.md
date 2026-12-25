---
name: figure-workflow
description: "Design, generate, rebuild, or visually review a figure or diagram for a knowledge chapter — turn the chapter's agreed claim into an engine and visual form, produce PNG/SVG/source with the shared style, and run the figure quality review."
---

# Figure workflow

Figures in a knowledge chapter are generated arguments: each carries one claim that the prose would otherwise take a paragraph to state. This skill owns figure design, engine choice, generation, visual style, and visual review. The chapter author under `text-workflow` owns why a figure is needed, its claim, placement, caption, and alt text, and chapter acceptance. The `figures` tool owns packages, builds, and static checks. Packages live under the reader-facing vault at `vault/figures/<KNW…>/`; the chapter embeds `../../figures/<KNW…>/<stem>.png` from `vault/library/entries/`. This skill creates no editorial lifecycle, task, tool, or area state.

## When to use

- Designing a new figure or diagram for a chapter, or choosing its role and engine.
- Creating or rebuilding a figure package with `figures new` and `figures build`.
- Changing a figure's generator, data, labels, layout, `.drawio` source, or style.
- Checking figure packages with `figures check` and diagnosing build failures.
- Running the author's open-PNG check, or the verifier/cold-reader figure checks defined in `review.md`.

## When not to use

- Writing chapter prose, deciding placement, or editing captions and alt text: those belong to the `text-workflow` author. This skill reports mismatches and makes the figure carry the agreed claim.
- Managing editorial state — `library verify`, `revise`, `retire`, or `restore` — or judging chapter closure: use `library` and `text-workflow`. The chapter's `library verify --note` is the only review record; there is no figure approval state or third figure-review skill.
- A screenshot, a raw editor export, or a non-generated image: it is not a chapter figure under this contract. Do not wrap it in a figure package.
- Creating an area, task, hand-off, or state record: this skill owns none; work in `vault/figures/<ID>/` and return evidence to `text-workflow`.

## Before you start

- Read `tools/figures/README.md` for the package contract, commands, configuration, and FIG checks. Run `python tools/tools.py spec`; if `figures` is not listed, stop and do not hand-create its area. The Obsidian vault is the `vault/` directory; the repository root is the agent workbench.
- Read `figure.md` for one claim, the five roles, and engine selection; `style.md` for the shared visual system; `engines.md` for imports, scaffolds, assertions, draw.io layout and builds. Read `review.md` before any visual check or figure review.
- Read the chapter's `text-workflow` form and review brief for figure placement, caption and alt ownership, and the `library verify --note` fields. Confirm the chapter ID is live and read its existing figure package with `python tools/tools.py figures list` (or inspect the chapter).
- Confirm the chapter's agreed figure need, one-sentence claim, placement, caption, and alt text. Every chapter needs at least one generated figure that carries a claim (`tools/library/chapter.toml` `[figures] minimum = 1`); there is no fixed quota beyond that floor. If the claim is missing or unfocused, return to `text-workflow` before drawing.
- Check local build dependencies: matplotlib/numpy for matplotlib figures, and the draw.io CLI only if the package exports `.drawio` sources. These are local development dependencies; readers need only the PNG. Do not hard-code a machine path.

## Method

1. **Take the claim and role from the chapter.** Read the surrounding chapter prose, caption, and alt text. Restate the figure's single claim in one sentence the reader could repeat, then assign one role: setup, process, comparison, plot, or result. If the claim needs "and", or the figure repeats prose without adding evidence, return to `text-workflow` to decide whether to split the figure or drop it. Do not invent a different message to fit an engine.
2. **Choose the figure class and engine.** Use the selection table in `figure.md`: data plots and simple annotated schematics use matplotlib; layered structure uses draw.io + ELK; geometry-critical figures use draw.io with authored coordinates and `layout=None`, or matplotlib when formulas generate the geometry. Both engines are reached through the generator; there is no third engine. If two engines are plausible, build both and compare the opened PNGs.
3. **Scaffold or open the package.** After `text-workflow` has created the live entry, run `python tools/tools.py figures new <KNW…>` to create `vault/figures/<ID>/figures.py` from the tool scaffold and nothing else. Edit that copy, never `tools/figures/figure_template.py`. There is one generator per chapter; a flat package holds `figures.py`, `<stem>.png`, `<stem>.svg`, and optional `<stem>.drawio`, with lowercase-hyphenated semantic stems. Use `figures list` to inspect packages and stems.
4. **Build the generator and its source of truth.** Use the pinned imports `from tools.figures.figure_style import style` and `from tools.figures.figure_drawio import drawio`, and keep the scaffold's repository-root path setup. Derive every value from the chapter's own inputs and cite load-bearing external facts through the chapter's inline sources; add `assert` checks for the point, interval, invariant, count, or label relation that carries the claim. For matplotlib, use `style.save(fig, HERE / "<stem>")`. For draw.io, author semantic `<stem>.drawio` nodes, edges and roles and call `drawio.export(source, HERE / "<stem>", layout=...)` from the wrapper; the helper writes PNG/SVG and the canonical laid-out source back to `.drawio`, while `layout=None` preserves authored geometry. Never use screenshots, raw editor exports, embedded diagram runtimes, or hand-edited PNG/SVG; every figure must rebuild from its generator and source.
5. **Apply the shared visual system and check the figure-to-text seam.** For matplotlib, use `style.ROLES` and the tokens in `style.md`: ink text (never role-coloured text), tints, type scale, line and marker hierarchy, the CJK font rule (`style.require_cjk()` before Chinese labels), at most 7.4 inches normal width, 240 dpi PNG plus editable SVG. For draw.io, author the same role palette, ink text, type hierarchy and CJK-capable family explicitly in the source; the helper exports but does not inject styles, so keep the opened figure at a normal document width with readable type. Both engines require direct labels, colour plus a second channel, sufficient contrast, no chartjunk and accessibility. Check the rendered figure against the chapter caption and alt: the caption's first sentence states the claim; alt describes visible elements and never starts with the figure-number prefix. Caption and alt changes go to the `text-workflow` author; do not rewrite chapter text here.
6. **Build and run static checks.** From the repository root run `python tools/tools.py figures build [<KNW…>]` (the chapter's package, or all packages), then `python tools/tools.py figures check`. Fix build errors in the generator, data, or source, never in the outputs. `figures build` runs the generator(s) locally and needs matplotlib and, only for `.drawio`, the draw.io CLI; `figures check` is static and read-only, checking package shape, entries, generator, PNG/SVG pairs, draw.io exports, PNG/SVG integrity, path ownership, and every PNG referenced. A green check proves the artifact contract, not the figure's quality.
7. **Open the PNG and review it visually.** Open every produced PNG at document size and walk the checklist in `review.md` as the author: one message, claim/caption/alt, data/numbers/units/labels, clipping/overlap, type size, contrast and second channel, direct labels, placement, and source/reproducibility. For draw.io, confirm the canonical source shows the same arrangement as the PNG, or that `layout=None` geometry matches the authored coordinates. Fix defects in the generator/source, rebuild, and reopen the new PNG. This author check is preparation, not an independent pass.
8. **Run the figure quality review.** The fresh-context verifier recomputes data from stated inputs and opens every PNG; the separate cold reader says what each figure shows, why it is there, and how it supports the neighboring claim. Use the briefs, checklist, and findings form in `review.md`; these are parts of the `text-workflow` verifier and cold-reader passes, not a third pass. Report blocking versus non-blocking findings with evidence and minimal fix; there is no score. The author fixes blocking findings, rebuilds, reopens, and repeats the affected review.
9. **Close through `text-workflow` and the library.** Hand the built package and the figure review evidence to the `text-workflow` author, who accepts the chapter's need, claim, placement, caption, alt, and overall quality. The figure review basis goes into the chapter's `library verify --note` (`verification`, `cold`, `findings`, `not_checked`, `evidence`) as defined in `text-workflow/references/review.md`. `library verify` binds the figure package digest with the body digest: any change to a PNG, SVG, generator, or `.drawio` source requires a rebuild, fresh figure review, and a new verify. Do not write a separate figure state, journal event, task, or approval; do not run `library` commands as a figure workflow substitute.

## Done when

- The figure has one sentence-long claim and one role; its placement, caption, and alt text were accepted by the `text-workflow` author, and the caption's first sentence is the claim.
- Every chapter has at least one generated figure carrying a claim; beyond that floor, every figure exists because a claim needs it.
- The package is flat and complete: one `figures.py`, matching PNG/SVG pairs for every stem, and a matching `.drawio` source where draw.io is used; stems are lowercase-hyphenated, every PNG is referenced from its own chapter, and no unreferenced PNG or stray file remains.
- Each plotted or encoded value is derived from the chapter or its cited inputs and asserted in the generator; units, scales, labels, and the caption agree with the prose. No fabricated data or citation is present.
- The shared style is applied and the author has opened every PNG: no clipping, overlap, illegible type, misleading scale, colour-only distinction, chartjunk, or contrast failure remains. Alt describes visible elements and does not carry the figure-number prefix.
- `figures build [<KNW…>]` succeeds from the repository root and `figures check` reports zero problems. Build dependencies and the draw.io lookup are local; no hard-coded machine path exists in the package.
- The required verifier and cold-reader figure checks for the chapter scope are complete, no blocking figure finding remains open, and `not_checked` names any unopened PNG or unchecked value.
- The figure review evidence is recorded in the chapter's `library verify --note`, and the figure package digest is bound to the verified chapter material. No second figure-review state, task, or area was created.

## Failure modes

- The work starts from a pretty layout, engine, or palette before the claim is settled → stop and return to the chapter claim and role; style cannot create a message.
- The caption needs "and" to join two lessons, or the figure only decorates the paragraph → split, drop, or redesign the figure with the `text-workflow` author rather than packing two claims into one image.
- A plotted or encoded value differs from the worked example or source → fix the generator data or assertion and rebuild; never change only the picture or the prose silently. `figures check` cannot detect this.
- `figures check` is green and the figure is called done without opening the PNG → not done; static checks cannot judge readability, data truth, or message. Run the author visual check and the independent figure review.
- `figures build` fails because matplotlib or the draw.io CLI is missing → treat it as a local build dependency failure: install/configure it or select matplotlib where appropriate; do not hand-edit PNG/SVG, paste a screenshot, or commit an unbuilt placeholder. Check `tools/figures/README.md` and `engines.md`.
- The draw.io CLI is located by a hard-coded path or direct invocation → use the helper lookup (`[tools.figures].drawio`, then `DRAWIO_EXE`, then PATH) and `figures build`; machine paths stay local and out of the package.
- ELK produces a long strip, tall tower, or crossing-heavy layout, or moves a construction → change the layout choice or keep a readable hand-positioned source with `layout=None`; never let an automatic layout silently move geometry that carries the message.
- A hand-positioned `.drawio` is run through a layout preset, or a layered graph is frozen into hand coordinates → match the engine contract: `layout=None` for geometry-critical, a declared layout for layered structure. Record the reason when choosing the hand-positioned class.
- A PNG/SVG is edited by hand, or a screenshot/raw editor export is presented as the figure → regenerate from the semantic source; every PNG/SVG must rebuild from `figures.py` and optional `.drawio`.
- Caption or alt text disagrees with the opened figure, alt begins with the figure-number prefix, or the caption's first sentence is not the claim → report the mismatch; the `text-workflow` author fixes the chapter. Do not hide a caption only in the generator or source file.
- A Chinese label is rendered without `style.require_cjk()` or with a non-CJK fallback → fix the font rule and rebuild; tofu boxes or mixed fallback glyphs are not a visual pass.
- The figure is changed or rebuilt after verification and the chapter is still called verified → the figure package digest is bound to the chapter material digest; rebuild, repeat the affected figure review, and run `library verify --note` again. `library touch` does not affect figure files.
- A figure review is turned into a separate skill, queue, approval state, score, or task → no; use the verifier/cold-reader passes in `text-workflow/references/review.md` with the brief in `review.md`, and record evidence in `library verify --note`.

## Resources

| Resource | Use when |
|---|---|
| `references/figure.md` | Designing a figure: one-claim rule, five roles, engine selection, data/citation integrity, caption/alt rules, placement, and the figure checklist. |
| `references/style.md` | Applying the shared visual system: semantic roles, ink text, tints, type scale, CJK font rule, line/marker hierarchy, width/output, contrast, and accessibility. |
| `references/engines.md` | Working with `tools/figures`: scaffold and package layout, matplotlib and draw.io imports, data assertions, layout presets, `layout=None`, canonical writeback, config lookup, builds, and static checks. |
| `references/review.md` | Running the author's open-PNG check, verifier recomputation, or cold-reader figure comprehension; checking findings, evidence, and digest binding. |
