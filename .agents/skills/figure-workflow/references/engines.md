# Figure engines and build

Every chapter has one generator, `vault/figures/<KNW…>/figures.py`, created from the scaffold by `figures new`. It builds the chapter's figures with one of two engines: matplotlib for data plots, formula-driven geometry, and simple annotated schematics; draw.io for layered structure (with ELK layout) or geometry-critical work (hand-positioned, with `layout=None`). The choice guide is in `figure.md`; this reference is the mechanics.

The machine contract, package shape, configuration, and check rules are in `tools/figures/README.md`. Read it before editing a package. Import the shared style and draw.io helper from the tool:

```python
from tools.figures.figure_style import style
from tools.figures.figure_drawio import drawio
```

## Package and scaffold

Run these commands from the repository root through the workspace kernel:

```text
python tools/tools.py figures new <KNW…>        # scaffold vault/figures/<ID>/figures.py for a live entry
python tools/tools.py figures build [<KNW…>]    # rebuild one package, or all packages
python tools/tools.py figures check              # static checks only
python tools/tools.py figures list               # packages and their PNG stems
```

- `figures new <KNW…>` requires a live `vault/library/entries/<ID>.md`; it refuses an existing package and copies `tools/figures/figure_template.py` to `vault/figures/<ID>/figures.py` and creates nothing else. Edit the copy, not the template. The scaffold is an unfinished placeholder, not a content figure.
- One generator per chapter. The package is flat and contains only `figures.py`, `*.png`, `*.svg`, and optional `*.drawio`; no subdirectories. Allowed stems are lowercase-hyphenated and semantic (`address-translation`, `example1-trace`); figure numbers belong in captions, not filenames.
- Every stem has a matching PNG/SVG pair. A `.drawio` source also has its matching exported PNG/SVG pair. Readers need only the PNG; SVG, generator and `.drawio` are development/reproducibility artifacts.
- `figures build` runs `python -B vault/figures/<ID>/figures.py` with the repository root as cwd, for one named package or all packages. A build failure or timeout is reported for that package and makes the command exit non-zero. It needs local matplotlib/numpy for matplotlib figures and the draw.io CLI only for packages that export `.drawio` sources. These are local development dependencies, not reader or check dependencies.
- `figures list` is a read convenience; it prints each package and its PNG stems. It is not a second index or a state record.
- `figures check` is read-only and static. It checks area/package shape, live entries, the generator, PNG/SVG pairs and `.drawio` exports, PNG signatures, parseable vector SVG with no embedded raster `<image>`, `../../figures/<ID>/<stem>.png` references in the chapter, and that every package PNG is referenced by its chapter. It needs no engine and never builds. A package with only `figures.py` is tolerated structurally until built, but the chapter figure floor catches missing visuals.

Do not hand-create another package shape or a second generator. Do not add scripts, notes, caches, or subdirectories to the package. If a stem is retired, remove its stale outputs or references so the package and chapter stay in sync; `figures check` flags unreferenced PNGs and stray files.

## matplotlib

Keep the scaffold's path setup (`ROOT = HERE.parents[2]`, inserted into `sys.path`) so the `tools.figures` imports resolve when the generator is run from the repository root. The scaffold's `main()` is the entrypoint.

```python
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from tools.figures.figure_style import style

HERE = Path(__file__).resolve().parent

style.apply()
style.require_cjk()  # only when labels contain Chinese


def main() -> None:
    fig, ax = plt.subplots(figsize=style.FIGSIZE["single"], constrained_layout=True)
    ax.plot(x, y, color=style.ROLES["data"],
            linewidth=style.LINES["data"], marker=style.MARKERS["data"],
            markersize=5)
    ax.set_xlabel("quantity / unit")
    ax.set_ylabel("quantity / unit")
    style.save(fig, HERE / "example-stem")


if __name__ == "__main__":
    main()
```

`style.save(fig, HERE / "<stem>")` writes both `<stem>.png` (240 dpi) and `<stem>.svg`, normalizes width to 7.4 inches by default, and closes the figure. A dense schematic may pass a larger `max_width` or `None` when the default would collide labels, and the generator should explain why. Follow `style.md` for roles, type, lines, markers, direct labels, and the CJK rule; never hard-code a local palette or a literal font size.

Use `style.FIGSIZE["single"]` / `"wide"` / `"square"` as the starting size, and `style.ROLES`, `style.TINTS`, `style.LINES`, `style.MARKERS`, and `style.TYPE` rather than lookalike literals. Every label must match the chapter's terms, symbols, and units.

## Data assertions

The generator is where the figure's data becomes executable. Derive values from the chapter's worked example or stated inputs, then assert the load-bearing relation before drawing. If the text changes, the assertion or generator must change too; `figures build` must fail rather than draw a figure that disagrees with the prose.

```python
# x, y and expected are the chapter's own values, not numbers chosen to fit a picture.
x = [0.0, 1.0, 2.0]
y = [0.0, 1.5, 2.4]
# The asserted claim is the last segment's slope: (2.4 - 1.5) / (2.0 - 1.0) = 0.9.
slope = (y[-1] - y[-2]) / (x[-1] - x[-2])
assert round(slope, 6) == 0.9, "plotted segment slope contradicts the worked example"
```

Assert the point, interval, ordering, invariant, count, or label mapping that carries the claim. For a schematic, assert the relationships or counts that the prose relies on. An assertion failure produces a non-zero generator exit and a failed `figures build`; `figures check` is static and cannot catch a wrong number.

## draw.io

For a layered structural diagram, author a semantic `<stem>.drawio` source beside `figures.py` and make the generator a thin wrapper:

```python
from pathlib import Path

from tools.figures.figure_drawio import drawio

HERE = Path(__file__).resolve().parent


def main() -> None:
    drawio.export(
        HERE / "address-translation.drawio",
        HERE / "address-translation",
        layout="horizontalFlow",
    )


if __name__ == "__main__":
    main()
```

`source` is the path to the `.drawio` file; `stem` is the output prefix (`HERE / "<stem>"`), so the helper writes `<stem>.png` and `<stem>.svg`. Never call the draw.io desktop CLI directly or export through the editor; use the helper and `figures build`.

### Layout presets and canonical writeback

- `layout` is a draw.io/ELK layout preset name such as `"horizontalFlow"` (left-to-right layers) or `"verticalFlow"` (top-to-bottom), or a JSON-encoded layout array string (the helper types `layout` as `str | None` and passes it directly to the CLI). It is an argument in the wrapper, not a coordinate baked into the source. The helper passes it to the CLI for both PNG and SVG, then exports the laid-out XML and writes it back to the `.drawio` source. The source becomes the canonical last layout: opening it in the editor shows the same arrangement as the committed PNG/SVG, and the next build runs the declared layout again.
- Author the source as a semantic graph: nodes, edges, labels, and style roles. Coordinates may start at zero; do not hand-fix final positions to make a layered graph look right, and do not freeze a copied coordinate dump. Choose a preset that makes the flow readable. If a layout preset produces a long strip, tall tower, or crossing-heavy graph, change the layout or keep a readable hand-positioned schematic and record the choice; ELK is a tool, not a rule.
- For a geometry-critical figure — a mechanism, construction, force or velocity layout, or anything where the geometry itself is the message — pass `layout=None`:

```python
drawio.export(
    HERE / "instantaneous-center-ladder.drawio",
    HERE / "instantaneous-center-ladder",
    layout=None,
)
```

  `layout=None` exports the authored coordinates without invoking a layout engine and leaves the `.drawio` source untouched. Author the points, edges, text cells, and right-angle/construction marks explicitly and semantically; no layout engine may silently move the construction. Matplotlib driven by formulas is an alternative for geometry-critical figures when it gives better control; compare the opened PNGs.
- Do not run ELK on a `layout=None` figure, and do not present a hand-positioned figure as an automatically laid-out one.

The `.drawio` file must remain editable semantic source, not a screenshot, canvas dump, or embedded raster. The SVG checker rejects an embedded raster `<image>`; the reader still needs only the PNG.

### draw.io executable lookup

The helper locates the desktop CLI through one local setting, never a hard-coded machine path:

```text
[tools.figures].drawio in config.toml    preferred local value
DRAWIO_EXE                               environment override
drawio / draw.io                         command on PATH
```

The helper tries the configured value, then the environment variable, then PATH; a value that does not resolve to a file or command is skipped and the next source is tried. There is no platform-specific install-path fallback in template code. A missing CLI fails only the build of a draw.io-backed figure, with a clear error; matplotlib figures still build, and `figures check` still runs. Keep machine-specific paths and environment overrides local, out of the package, skill, and template code.

## Build, check, and what they cannot prove

Run `figures build [<KNW…>]` after changing a generator, data, label, layout, or source; open the resulting PNG, then run `figures check`. `figures check` is the static contract gate: it can tell you a file is missing, a pair is incomplete, an SVG embeds a raster, a path leaves its own package, or a PNG is unreferenced. It cannot judge whether the claim is true, the numbers match the text, the labels collide, the type is too small, the colours fail contrast, or the figure teaches anything. Those are the author's open-PNG review and the verifier/cold-reader work in `review.md`. A green `figures check` is a floor, never a quality verdict.

The chapter's `library verify` computes the chapter material digest from the canonical body and every file in `vault/figures/<ID>/`; any rebuilt PNG/SVG, changed generator, or changed `.drawio` source invalidates the old verification. After rebuilding, repeat the figure review and verify again; `library touch` does not change the package or repair drift.
