# 0011 — figures are generated dual-engine chapter assets

- **Status:** Accepted
- **Date:** 2026-12-23
- **Supersedes:** —
- **Superseded by:** —

## Context

v0.2 treated a knowledge entry as a complete textbook chapter and checked its skeleton, links, image
alt text and caption, but it left figures to a later stage: there was no figure tool, package layout
or generation contract. A chapter's argument often needs an image — a data plot, a layered diagram, a
construction — and a screenshot or hand-edited canvas cannot be rebuilt, diffed or reviewed. The
figure has to be chapter material, produced from a source the repository can regenerate, while the
reader still needs only an ordinary Markdown image.

The earlier knowledge corpus showed why one engine is not enough: matplotlib gives exact data
coordinates and formula-driven geometry, draw.io gives a semantic graph and ELK layout for block
diagrams, pipelines and state machines, and neither should own a figure whose message is its
geometry. A new area also needs one owner: gallery folders or a separate figure catalog would
duplicate the library's authority.

## Decision

**One tool, one area.** `figures` is a required tool and owns `figures/`, a separate asset area beside
`library/`. A package is `figures/<KNW…>/`: one flat directory per live knowledge entry, with no topic
folder, subdirectory or package for a non-entry. The package name is the entry's immutable ID.

**Package contract.** `figures/<KNW…>/` may contain only `figures.py`, `<stem>.png`, `<stem>.svg` and
optional `<stem>.drawio`. `figures.py` is the single generator entrypoint. Every figure stem is
lowercase-hyphenated and semantic — figure numbers live in captions, not filenames — and every stem
has a PNG and an SVG; a `.drawio` source has matching PNG and SVG exports. The PNG is the
reader-embedded artifact, the SVG is the vector export, and the generator and `.drawio` source are
reproducibility and editing artifacts. Packages are instance-owned; `tools/figures/` is
template-owned. `figures new <KNW…>` scaffolds `figures.py` for a live entry and nothing else; it
never creates a placeholder figure.

**Dual engine, one visual system.** The figure's job chooses the engine:

- **matplotlib** for data plots, formula-driven geometry and simple annotated schematics.
  `tools/figures/figure_style.py` supplies the shared semantic style: Okabe-Ito role colours,
  neutral ink text, tints, a type/line/marker hierarchy, CJK font selection, a 7.4-inch normal
  maximum width, 240 dpi PNG and editable SVG.
- **draw.io + ELK** for layered structural figures: block diagrams, pipelines, state machines and
  architecture. `tools/figures/figure_drawio.py` runs the declared layout for the PNG/SVG exports and
  writes the laid-out XML back to the `.drawio` source.
- **draw.io with `layout=None`** for geometry-critical figures, or matplotlib when formulas generate
  the geometry. Authored coordinates are exported as written and no layout engine runs.

Both engines use the same semantic roles. Matplotlib applies them through `figure_style.py`; draw.io
sources author them explicitly and `figure_drawio.py` only runs layout and exports. The helpers are
two small shared modules, not a plugin framework; a third engine would need its own design. When
two engines are plausible, build both and compare the opened PNGs.

**Commands and the build seam.** `figures new <KNW…>`, `figures build [<KNW…>]`, `figures list` and
`figures check`. `build` runs the generator from the repository root and writes the PNG/SVG outputs.
It needs local matplotlib/numpy, and the draw.io desktop CLI only for packages that use `.drawio`.
`check` is static and read-only, runs inside the aggregate `check`, and never needs an engine. The
draw.io CLI is located through `[tools.figures].drawio` in the instance `config.toml`, then
`DRAWIO_EXE`, then `drawio` or `draw.io` on `PATH`; template code contains no machine path, and a
missing CLI fails only the affected build.

**Chapter binding.** A chapter embeds a figure with a relative Markdown image pointing into its own
`figures/<ID>/` package, non-empty alt text describing the visible elements, and an italic caption on
the next non-empty line stating the claim and why the figure is there. Every PNG in a package is
referenced by its chapter; a reference outside the entry's own package is a check failure.
`figures check` proves the package contract, pairs, references and vector integrity (`FIG-1`…
`FIG-5`); `library` readiness proves the image has alt and caption and that the chapter meets its
figure floor. Neither judges the figure. The `figure-workflow` skill owns design, style, engine
choice, data assertions and visual review; the `figures` owner README holds the machine contract.

**What the tool is not.** `figures` creates no editorial lifecycle, no `verified` state, no figure
catalog, no evidence packets and no second knowledge area. A figure is chapter material, bound to the
chapter's `library verify` by the chapter material digest ([ADR 0012](0012-verified-chapters-bind-their-figure-package.md));
there is no figure approval queue. Non-generated evidence, screenshots and attachments remain a later
concern and are not accepted as figures.

## Rationale

A chapter figure carries a claim, not decoration. Reproducibility is what separates it from a
screenshot: a generator plus source can be diffed, rebuilt, reviewed and made to agree with the worked
example. Keeping PNG, SVG, generator and optional `.drawio` in one package makes that artifact
self-contained, while the PNG keeps reading free of dependencies.

Two engines are justified by different jobs. Matplotlib is already a local Python dependency, is the
natural home for numerical plots, and gives exact control of data coordinates and formula-driven
geometry. draw.io provides a real graph model, ELK layout and clean diagram typography for layered
structures where hand-positioning every box and arrow does not generalise. The geometry-critical
class exists because a layout engine must never silently move a perpendicular, construction or force
direction: authored coordinates in draw.io, or formula-driven matplotlib, keep the message intact. A
shared role palette and type hierarchy makes both engines read as one system; sameness of engine would
be the wrong goal.

One package per entry keeps the stable ID as the path key, keeps all material for a chapter together,
and makes stale packages detectable (`FIG-2`). Keeping `figures` out of `library/` respects the class
split of [ADR 0008](0008-library-holds-entries-catalog-and-journal.md) and the one catalog of
[ADR 0003](0003-library-owns-its-generated-catalog.md): figures are not knowledge records with
editorial states, and a separate figure index would be a second discovery surface. Binding the
package through the chapter digest gives the quality gate one object without adding a lifecycle. A
local draw.io dependency is acceptable because the reader and `check` need neither; locating the CLI
in instance config, then environment, then `PATH` keeps the template portable.

Rejected alternatives: Mermaid, Graphviz or TikZ as a source-only figure (weaker data plotting, a
second styling model, or a reader dependency); screenshot or canvas exports (not reproducible or
diffable); storing packages inside `library/` (two classes of record under one owner and one catalog);
a figure editorial lifecycle or catalog (a second verification truth and queue); automatic aesthetic
scoring (`check` can prove artifacts, not meaning); one engine for everything (fits neither plots nor
layered graphs well); hard-coded draw.io install paths (machine coupling).

## Consequences

- `tools/figures/` is a required tool with `tool.toml`, `figures.py`, `figure_style.py`,
  `figure_drawio.py`, `figure_template.py` and its owner README. The canonical tool order becomes
  `host`, `check`, `figures`, `library`, `tmp`, `update`.
- `figures/` is a separate instance-owned asset area; template updates never overwrite packages.
  `figures new` creates a package only for a live entry; `build` writes outputs; `figures check`
  runs in the aggregate gate without engines.
- Every generated figure is a PNG/SVG pair rebuilt from `figures.py` and optional `.drawio`; readers
  need only the PNG. `figures build` is a local development step, not an offline check.
- The chapter form gains the figure floor and verification binds the package; those consequences are
  recorded in ADR 0012. Figure design, style and visual review are method assets in the
  `figure-workflow` skill; docs explain the design instead of copying the checklist.
- `[tools.figures]` is an optional instance setting for the draw.io CLI; no template file carries a
  machine path.
- Connections remain a later stage; attachments and exemplars are not introduced by this decision.

## Revisit when

- a figure needs an engine or figure class outside the two engines and three classes;
- non-generated images or attachments become load-bearing for chapters and need their own area and
  contract;
- the flat one-package-per-entry layout or the PNG/SVG/generator/source set stops fitting the
  figures;
- draw.io lookup, style roles or build dependencies need a different ownership or configuration
  surface;
- reliable automated checks for figure meaning or accessibility can replace part of the visual
  review.
