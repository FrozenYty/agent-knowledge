# Figure form and selection

A figure is a generated argument, not decoration. It exists to carry one claim that the prose would otherwise take a paragraph to state; the chapter's prose and caption interpret it. This reference defines that claim, the five roles, engine selection, data and caption rules, placement, and the finish checklist. The visual system is in `style.md`, engine mechanics in `engines.md`, and the review in `review.md`.

## One claim per figure

Write the claim as one sentence that the reader should be able to repeat after looking at the figure. If the sentence needs "and" to join two independent messages, split the figure or drop one message. A figure that only repeats a paragraph is redundant; a figure that carries two arguments is two figures.

The claim is the caption's first sentence. If the generator draws a title inside the image, keep it a short label or the one-line claim, not a second paragraph or a copy of the whole caption. The figure supplies the visible evidence; the prose says why that evidence matters.

## Five roles

Choose the role from the reader's job, not from the engine or the amount of space left on the page.

| Role | What it shows | Where it sits |
|---|---|---|
| setup | the geometry, system, or data before the algebra or procedure | at the start of a worked example or concept block |
| process | a path, trace, or state change over time | adjacent to the step it explains |
| comparison | before/after, wrong/right, or two settings on the same axes | in the concept block that states the distinction |
| plot | a function, distribution, or response with the claimed point marked | with the formula it interprets |
| result | the answer of an example drawn back onto its setup | at the end of the worked example |

Every chapter has at least one generated figure that carries a claim; there is no fixed quota beyond that floor. Add another figure only when it has its own claim and role. Tables supplement the prose and never substitute for the figure floor.

## Choose the engine

There are two engines, both reached through `figures.py`; there is no third engine or embedded diagram runtime. Choose by the figure's job:

| Figure job | Engine | Source in the package |
|---|---|---|
| data plot: curve, distribution, scatter, response, convergence | matplotlib | `figures.py` |
| simple annotated schematic: shapes, arrows, and labels placed directly | matplotlib | `figures.py` |
| layered structure: block diagram, pipeline, state machine, architecture | draw.io + ELK | `<stem>.drawio` plus the `figures.py` wrapper |
| geometry-critical: mechanism, construction, force or velocity layout | draw.io with authored coordinates and `layout=None`, or matplotlib when the geometry comes from formulas | `<stem>.drawio` plus the `figures.py` wrapper, or `figures.py` |

Matplotlib is the default for numerical figures, formula-driven geometry, and simple annotated schematics. Draw.io + ELK is for layered structure where a graph model and automatic layout do the work. A geometry-critical figure must not pass through a layout engine: use draw.io with `layout=None`, or matplotlib when formulas give the coordinates. If two engines are both plausible, build both versions and compare the opened PNGs; do not choose by familiarity.

The package holds one `figures.py`, the PNG/SVG pair for each stem, and an optional matching `.drawio` source. Engine details, presets, and the canonical-source writeback are in `engines.md`.

## Data and citation integrity

- **Use the chapter's numbers.** Every plotted or encoded value must be the value the chapter derives from its stated inputs or sources. Do not round differently, invent a prettier value, or let an old example survive after the text changes.
- **Assert the load-bearing relation.** The generator must check the derived point, interval, invariant, category count, or label mapping it encodes. A failing assertion makes `figures build` fail instead of drawing a figure that contradicts the prose. `figures check` is static and cannot detect a wrong value.
- **Name units and scales.** Label axes with quantities and units; label log scales and state any axis break that carries the message. Do not truncate or expand a range to exaggerate a difference. A schematic should make its direction, grouping, or causal order explicit.
- **Keep citations in the chapter.** A figure does not become a new source or a second citation registry. Any load-bearing external fact or dataset behind the figure is cited inline in the chapter with a usable locator, and the figure's labels and numbers must trace to that same input. Do not fabricate data, labels, or a source to make the picture complete.
- **Match the caption and prose.** The figure's trend, highlighted point, units, and labels must say what the neighboring claim says. If the text changes a value or interpretation, change the generator, rebuild, and reopen the PNG rather than editing the image.

## Caption, alt, and numbering

Caption and alt text live in the chapter and are decided by the `text-workflow` author. The figure must match both.

- **Caption.** Place one italic caption line on the next non-empty line after the image, in the form `*图 N：<claim>...*`, where N is the chapter-wide figure number in reading order. Its first sentence states the figure's claim; any following sentences may explain why it belongs there or how to read it. Use the chapter's language and punctuation consistently. Do not number by section or leave the caption as an unnumbered description.
- **Alt text.** Fill the image brackets with text that describes the visible elements and their relationships: objects, axes, labels, sequence, and trend. It is not the caption and not a duplicate interpretation. Alt text must be non-empty, must describe what a reader who cannot see the PNG would miss, and must not begin with `图 N：`. It must not rely on color alone.
- **Numbering.** Number figures continuously in chapter reading order starting at 1; figure numbers live in captions, not filenames. Renumber the affected captions and prose references after inserting or removing a figure. One image has one caption.
- **Ownership.** If the figure, caption, or alt text disagree, report the mismatch to the `text-workflow` author; the author edits the chapter. Do not place a replacement caption only in the generator or `.drawio` file.

Illustrative shape (replace the placeholders with the chapter's own figure; do not copy the angle-bracket placeholders into a finished chapter):

```markdown
![Alt text naming the visible objects, axes, labels, and their relationships](../../figures/<KNW…>/<stem>.png)

*图 N：...*
```

The alt text above is a schematic example of describing visible elements; it is not the caption and does not repeat the figure number. Write the actual caption in the chapter's language: its first sentence states the claim and the rest explains the figure's role.

## Placement

Put the image block immediately after the sentence or paragraph that needs it, inside the same section. Do not collect figures in a gallery at the end or place the only copy in a margin. In a worked example, put a setup figure at the start and a result figure at the end; put a process figure next to the step it explains.

The chapter must use the image's own package path, `../../figures/<KNW…>/<stem>.png`, and embed the PNG. The prose around the figure explains how to read it and how it supports the neighboring claim. A figure that the prose never uses is decoration and does not satisfy the floor; a figure dump that leaves the reader to infer the point fails placement.

Embed it as an inline Markdown image, `![alt](target)`. Reference-style images, raw HTML `<img>` tags, commented-out images, indented code-block images, external URLs, SVG or generator targets, and images outside the entry's own package are findings and do not count toward the floor. A caption on the next non-empty line must be one italic line (`*...*` or `_..._`); bold text, a bullet, or a code line is not a caption.

## Generated sources only

A chapter figure is generated from its package's `figures.py`, plus a semantic `<stem>.drawio` source where draw.io is used. The PNG is the reader artifact; the SVG and editable source are reproducibility artifacts. Readers need only a Markdown renderer and the PNG.

Screenshots, canvas imports, hand-painted PNGs, raw editor exports without a generator, and embedded Mermaid, Graphviz, PlantUML, or TikZ blocks are not figures under this contract. Do not hide them in a figure package or paste them into the chapter. Never edit a generated PNG or SVG by hand: change the generator or source, rebuild with `figures build`, and inspect the new PNG. A `.drawio` source must stay semantic nodes, edges, labels, and roles, not a flattened picture or a canvas dump.

## Figure checklist

- [ ] The figure carries one claim and one role; the caption's first sentence states that claim.
- [ ] The job matches the engine/source choice in the table; draw.io uses a declared layout or `layout=None` for geometry-critical work as appropriate.
- [ ] Every value and relationship comes from the chapter or its cited inputs; the generator asserts the load-bearing relation; units, scales, and labels are explicit and agree with the prose.
- [ ] The image block sits beside the prose that uses it, in its own package path, with the PNG embedded and an italic caption on the next non-empty line after the image.
- [ ] Caption and alt are distinct: the caption states the claim; alt describes visible elements and does not begin with the figure number; numbering is continuous.
- [ ] The visual system in `style.md` is applied: semantic roles, ink text, readable type, contrast, direct labels, and a second channel beside color.
- [ ] The package is flat and complete: `figures.py`, `<stem>.png`, `<stem>.svg`, and optional `<stem>.drawio`; stems are lowercase-hyphenated; every PNG is referenced by the chapter.
- [ ] `figures build` succeeds from the repository root, `figures check` passes, and the author has opened the PNG and completed the checks in `review.md`.
