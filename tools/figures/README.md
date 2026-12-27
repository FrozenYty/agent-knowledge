# figures — generated figure packages for knowledge chapters

`figures` owns the `vault/figures/` asset area: one package per live knowledge entry, containing
reproducible generators, PNG reading artifacts and vector/editable sources. The method for
designing and visually reviewing figures lives in the
[`figure-workflow`](../../.agents/skills/figure-workflow/SKILL.md) skill; this page is the machine
contract and command reference. The `library` tool still owns chapter text, `verified` state and
the catalog; `figures` creates no editorial lifecycle and no second catalog.

## Shape

```text
tools/figures/
├── tool.toml
├── figures.py          commands, static checks and build
├── figure_style.py     matplotlib semantic style, CJK-safe save
├── figure_drawio.py    draw.io CLI export and layout helper
├── figure_template.py  scaffold copied by `figures new`
└── README.md

vault/figures/
└── <KNW…>/
    ├── figures.py      one generator entrypoint for this chapter's figures
    ├── <stem>.png      reader-embedded artifact
    ├── <stem>.svg      vector export
    └── <stem>.drawio   optional semantic source for draw.io-backed figures
```

- A package is flat: one directory per live entry, one `figures.py`, no topic folders, no
  subdirectories. `<stem>` is lowercase-hyphenated and semantic (`address-translation`,
  `example1-trace`); figure numbers live in captions, not filenames.
- `vault/figures/` is instance-owned. The tool code is template-owned. A package with only `figures.py`
  is an unfinished scaffold; its chapter still fails the chapter figure floor until a figure is
  built and referenced.
- Readers need only a Markdown renderer and the PNG. SVG, `.drawio`, generator and style modules
  are development/reproducibility artifacts.

## Commands

```text
python tools/tools.py figures new <KNW…>      # scaffold vault/figures/<ID>/figures.py for a live entry
python tools/tools.py figures build [<KNW…>]  # run one generator (or every package) from the repo root
python tools/tools.py figures list            # packages and their PNG stems
python tools/tools.py figures check           # static checks; no matplotlib/draw.io needed
```

- `new` requires a live `vault/library/entries/<ID>.md`, refuses an existing package and copies
  `figure_template.py` to `vault/figures/<ID>/figures.py`. It does not build a placeholder figure.
- `build` runs `python -B vault/figures/<ID>/figures.py` with the repository root as cwd. It needs local
  matplotlib/numpy for plots and the draw.io CLI for `.drawio` sources; the check command never
  needs either. A build does not modify chapter text or `library` state. Each failed package is one
  stderr event line: `figures build: <ID> (figures.py is missing)`, `figures build: <ID> (build
  timed out after 300s)` or `figures build: <ID> (build failed, exit <rc>)`, followed by the
  generator's raw stderr (or stdout when stderr is empty) when there is any. `figures: built <ID>`
  and the final `figures build: N package(s) ok|failed` summary are stdout; any failed package makes
  the summary exit 1. The scaffold derives the repository root as `HERE.parents[2]` from
  `vault/figures/<ID>/figures.py`; keep that setup so `tools.figures` imports resolve.
- `list` is a read convenience; it is not a second index.
- `check` is read-only and static. It runs inside the aggregate `check`; engine failures belong to
  `build`, not to `check`.

CLI messages follow the [tool output contract](../../docs/reference/output-contract.md).

`figures new` creates the scaffold; it does not create a valid content figure. The `figure-workflow`
skill defines the claim, data assertions, style and visual review required before a figure is
referenced in a chapter. `figures` never awards a quality verdict.

## Package contract

Allowed files in a package are `figures.py`, `*.png`, `*.svg` and optional `*.drawio`. Every
figure stem has both `<stem>.png` and `<stem>.svg`; a `<stem>.drawio` also has matching PNG and
SVG exports. PNGs are non-empty and carry the PNG signature; SVGs are parseable vector SVG with
no embedded raster `<image>`. Figure stems are lowercase-hyphenated.

A chapter embeds a package figure with a relative Markdown image:

```markdown
![描述可见元素的 alt 文本](../../figures/<KNW…>/<stem>.png)

*图 N：一句话 claim；说明图为什么在这里。*
```

The image must resolve to the entry's **own** package at `vault/figures/<ID>/` (the chapter's
`../../figures/<ID>/...` link does this from `vault/library/entries/`). Every PNG in the package
must be referenced by its chapter. Alt text is non-empty and describes visible elements; the
italic caption on the next non-empty line states the figure's role/claim. `library` readiness
checks the alt/caption/link presence; `figures check` checks package ownership, pairs and
references.

### Figure floor and verification binding

`tools/library/chapter.toml` declares `[figures] minimum = 1`: a chapter must contain at least one
inline Markdown image target `../../figures/<ID>/<stem>.png` in its own package, pointing at an
existing PNG file. Tables, external images, reference-style or HTML images, and arbitrary local
images do not replace the figure floor. Drafts report missing figures as notes; `library verify`
refuses a chapter below the floor.

`library verify` records a **chapter material digest**: body digest plus every file in the entry's
`vault/figures/<ID>/` package (sorted relative path + bytes; generator and sources included). A chapter
with no figure package or an empty package keeps the v0.2 body-only digest. Any figure export,
generator or source change therefore makes a verified chapter `changed since verified` after
`library index` refreshes the catalog, until a new `verify`; retired material mismatch is a journal
problem. Before `library verify` records a verify event, it asks this tool for the target's static
record check (`check_record`), so a broken package cannot become `verified`. `library touch` changes
only body/frontmatter, not the figure package. Because package bytes are hashed, `.gitattributes`
marks `vault/figures/** -text` so checkout does not normalize their line endings; keep that rule.

## Engines and style

`figure_style.py` is the shared matplotlib style module: semantic Okabe-Ito role colours, ink text,
tints, type/line/marker hierarchy, CJK font selection, 7.4-inch maximum width, 240 dpi PNG and
editable SVG with `svg.fonttype=none`. Generators call `style.apply()`, optionally
`style.require_cjk()`, and `style.save(fig, HERE / "<stem>")`.

`figure_drawio.py` exports draw.io sources with the desktop CLI:

- `export(source, "<stem>", layout="horizontalFlow")` runs the declared ELK layout for PNG/SVG and
  writes the laid-out XML back to the `.drawio` source;
- `export(source, "<stem>", layout=None)` exports authored coordinates without invoking a layout
  engine — use it when the geometry itself carries the message;
- PNG and SVG are staged in a temporary directory; the canonical XML export is staged before
  either output is published, so a failed XML export leaves the previous outputs and source
  untouched. A successful export publishes the PNG/SVG pair and then writes back the canonical
  source;
- executable lookup order is `[tools.figures].drawio` in the instance `config.toml` →
  `DRAWIO_EXE` → `drawio` / `draw.io` on `PATH`. No machine path is hardcoded in template code.

Matplotlib is the default for data plots, formula-driven geometry and simple annotated schematics;
draw.io + ELK is for layered structural diagrams; hand-positioned draw.io (or formula-driven
matplotlib) is for geometry-critical diagrams. Matplotlib applies the shared semantic style through
`figure_style.py`. Draw.io sources must author the same role palette, ink text, type hierarchy and
CJK family explicitly; `figure_drawio.py` only runs layout and exports. The `figure-workflow` skill
owns the detailed choice guide, data assertions, labels, alt/caption guidance and the visual review
checklist; a green `figures check` never substitutes for opening the PNG and reviewing it.

## Check rules

| Rule | Checks |
|---|---|
| `FIG-1` | `vault/figures/` shape: packages are directories; no stray root files |
| `FIG-2` | package directory names are valid KNW IDs with live entries; no orphan package |
| `FIG-3` | flat package; allowed files; `figures.py`; PNG/SVG pairs; `.drawio` exports; non-empty artifacts; PNG signature; lowercase-hyphenated stems |
| `FIG-4` | chapter images are inline Markdown `<stem>.png` targets in the entry's own package; external URLs, reference-style/HTML image syntax, missing/non-PNG/nested targets fail; every package PNG is referenced |
| `FIG-5` | SVG parses as `<svg>` and contains no embedded raster `<image>` |

`python tools/tools.py check` runs `figures.check(ctx)` plus the other tools, docs, links, caches
and skill-package checks. Missing figures in a draft are notes in `library check`, not a
`figures check` failure; verified chapters must satisfy both.

## Lifecycle

`figures` declares no `startup_order` or `finish_order` and owns no phase step. `new` and `build`
mutate and are task-triggered; `list` is a read convenience; `figures check` runs inside
aggregate `check` at Startup 30 and Finish 10. See the
[Start and finish lifecycle](../../docs/reference/lifecycle.md).

## Dependencies and configuration

- Reading and `figures check`: standard library only.
- `figures build`: matplotlib (and numpy, its dependency) for matplotlib generators; draw.io
  desktop CLI only if a package actually uses a `.drawio` source. These are local development
  dependencies, not reader or check dependencies.
- Optional instance setting, never a template constant:

```toml
[tools.figures]
drawio = "D:/path/to/drawio.exe"
```

If it is absent, `DRAWIO_EXE` or a `drawio`/`draw.io` command on `PATH` is tried. A missing CLI
fails only the build of a draw.io-backed figure with a clear error.

## What is not here

- No editorial lifecycle, no `verified` state of a figure, no catalog and no evidence packets; the
  chapter's `library verify` is the only quality gate, and the figure package is bound to it.
- No screenshot/canvas import and no second asset area; non-generated evidence/attachments remain a
  later concern.
- No automatic aesthetic judgment: `figures check` verifies the reproducible artifact contract;
  visual quality is judged by the author opening the PNG and by independent review.
- No automatic merge or deletion; figure files and sources are instance-owned and kept by git.
