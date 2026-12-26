"""Scaffold for one chapter's figure generator: one figure = one claim.

``figures new <KNW>`` creates ``vault/figures/<KNW>/figures.py`` from this file; edit that copy, not
this scaffold. Run the generator from the repository root::

    python -B vault/figures/<KNW>/figures.py

or run the file directly. Keep one figure = one claim, use the chapter's own numbers and assert the derived value.
Labels follow the chapter's language: Chinese explanation plus English technical terms, symbols and code
identifiers. The machine contract is ``tools/figures/README.md`` and the design and visual-review method is the
``figure-workflow`` skill.

The matplotlib data example below is a placeholder to replace, not chapter content. For a layered structural
diagram, or for a geometry-critical diagram whose geometry carries the message, use the draw.io engine through
``tools.figures.figure_drawio`` (see the commented example below); the reader still needs only the PNG.
"""

from __future__ import annotations

import sys

sys.dont_write_bytecode = True
from pathlib import Path  # noqa: E402

HERE = Path(__file__).resolve().parent
# vault/figures/<KNW>/figures.py -> repository root
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from tools.figures.figure_style import style  # noqa: E402

style.apply()
style.require_cjk()  # remove only if every label is non-Chinese


def main() -> None:
    # TODO(example): replace this placeholder with the chapter's single claim, its own data and a derived assertion.
    x = [0.0, 1.0, 2.0]
    y = [0.0, 1.5, 2.4]
    slope = (y[2] - y[1]) / (x[2] - x[1])
    assert round(slope, 6) == 0.9, "placeholder assertion: the example data and its derived claim disagree"

    # EXAMPLE ONLY: replace the title, labels and data with the chapter's own claim.
    fig, ax = plt.subplots(figsize=style.FIGSIZE["single"], constrained_layout=True)
    ax.plot(
        x,
        y,
        color=style.ROLES["data"],
        linewidth=style.LINES["data"],
        marker=style.MARKERS["data"],
        markersize=5,
        label="示例数据",
    )
    ax.set_xlabel("x / 单位")
    ax.set_ylabel("y / 单位")
    ax.set_title("一句话说明图的结论")
    ax.legend(frameon=False)
    # TODO(example): replace "figure-name" with the figure's semantic lowercase-hyphenated stem.
    style.save(fig, HERE / "figure-name")


# Structural diagram instead of a data plot? Use the draw.io engine through its helper: write the graph in
# ``<stem>.drawio`` beside this file, then replace the matplotlib body with
#     from tools.figures.figure_drawio import drawio
#     drawio.export(HERE / "<stem>.drawio", HERE / "<stem>", layout="horizontalFlow", root=ROOT)
# and pass layout=None instead when the source is hand-positioned and its geometry is the message. The reader
# needs only the PNG; the .drawio source and the draw.io CLI are development artifacts.

if __name__ == "__main__":
    main()
