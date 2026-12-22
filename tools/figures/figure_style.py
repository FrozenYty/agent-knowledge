"""agent-knowledge figure style: one palette, one type scale, one language rule.

Import from a chapter's ``figures.py`` (the scaffold copied by ``figures new`` shows the full form)::

    from tools.figures.figure_style import style
    style.apply()

The module is deliberately small: semantic colour roles, a type/line hierarchy, a CJK-aware sans font, and one
PNG/SVG save helper. The same semantic roles are the shared visual system for draw.io-backed figures, exported
through ``tools.figures.figure_drawio``. The machine contract is ``tools/figures/README.md`` and the figure method
is the ``figure-workflow`` skill; read them before choosing colours by hand.

The font is selected at import time from ``Microsoft YaHei``, ``Noto Sans SC``, ``SimHei`` and ``DejaVu Sans``.
The first three carry Chinese; ``DejaVu Sans`` is the portable fallback but cannot render Chinese labels. A figure
that uses Chinese must check ``CJK_AVAILABLE`` (or call ``require_cjk()``); committed PNGs already carry their
glyphs, so reading never needs the font.
"""

from __future__ import annotations

import sys

sys.dont_write_bytecode = True

from pathlib import Path  # noqa: E402

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

# Okabe-Ito: distinguishable under the common colour-vision deficiencies. The names are roles first, hues second.
COLORS = {
    "blue": "#0072B2",
    "orange": "#E69F00",
    "green": "#009E73",
    "red": "#D55E00",
    "purple": "#CC79A7",
    "sky": "#56B4E9",
    "yellow": "#F0E442",
    "black": "#000000",
    "gray": "#7F7F7F",
    "light": "#D9D9D9",
}

# Neutral ink and surface roles: near-black text, dark secondary ink, a clear border, a quiet grid and paper.
INK = "#0B1220"
MUTED = "#1F2937"
BORDER = "#6B7280"
GRID = "#D1D5DB"
SURFACE = "#FFFFFF"

# Semantic roles: a figure picks a role, not a hue name, when the mark means something.
ROLES = {
    "data": COLORS["blue"],
    "compare": COLORS["orange"],
    "state": COLORS["green"],
    "warning": COLORS["red"],
    "accent": COLORS["purple"],
    "secondary": COLORS["sky"],
    "reference": MUTED,
    "neutral": BORDER,
    "highlight": COLORS["orange"],
}

# Order for a categorical series with no stronger semantic assignment. Stop at five series; after that, split the
# figure or use small multiples rather than adding colours.
CATEGORICAL = (
    COLORS["blue"],
    COLORS["orange"],
    COLORS["green"],
    COLORS["purple"],
    COLORS["sky"],
)

# Tints for filled regions; use with the matching role colour for the outline.
TINTS = {
    "data": "#EAF4FB",
    "compare": "#FDF2E3",
    "state": "#E8F5F0",
    "warning": "#FBEAE6",
    "accent": "#F9EAF2",
    "secondary": "#EAF7FC",
    "neutral": "#F3F4F6",
    "highlight": "#FDF2E3",
}

# Text is ink, not colour. Colour belongs to marks; a coloured label is hard to read and is not accessible.
TEXT_COLORS = {
    "title": INK,
    "label": INK,
    "tick": MUTED,
    "legend": INK,
    "annotation": MUTED,
    "small": MUTED,
}

TYPE = {
    "title": 10.5,
    "label": 9.5,
    "tick": 8.5,
    "legend": 8.5,
    "annotation": 8.5,
    "small": 7.5,
}

LINES = {
    "axis": 0.8,
    "data": 1.8,
    "guide": 0.9,
    "emphasis": 2.4,
    "arrow": 1.0,
}

MARKERS = {
    "data": "o",
    "compare": "s",
    "state": "^",
    "warning": "X",
    "accent": "D",
}

FIGSIZE = {
    "single": (6.4, 3.8),
    "wide": (7.4, 4.2),
    "square": (5.8, 5.4),
}

MAX_WIDTH = 7.4
DPI = 240
PAD = 0.02

# Font fallback is a first-installed choice, not a per-glyph stack: matplotlib 3.10 does not fall back for missing
# glyphs in a family list. Keep the selected family in the generated file's metadata and regenerate on a machine
# with the same or a metrically similar CJK font when exact bytes matter.
_FONT_CANDIDATES = ("Microsoft YaHei", "Noto Sans SC", "SimHei")


def _installed_fonts() -> set[str]:
    return {entry.name for entry in font_manager.fontManager.ttflist}


def _pick_sans() -> str:
    installed = _installed_fonts()
    for name in _FONT_CANDIDATES:
        if name in installed:
            return name
    return "DejaVu Sans"


FONT_SANS = _pick_sans()
FONT_MONO = "DejaVu Sans Mono"
CJK_AVAILABLE = FONT_SANS != "DejaVu Sans"


def require_cjk() -> None:
    """Fail early when a generator uses Chinese labels and no CJK font is installed."""
    if not CJK_AVAILABLE:
        raise RuntimeError(
            "Chinese figure labels need one of: " + ", ".join(_FONT_CANDIDATES) + "; install one and rerun."
        )


def apply() -> None:
    """Set the shared figure style for a new figure."""
    plt.rcParams.update(
        {
            "font.family": FONT_SANS,
            "font.size": TYPE["label"],
            "font.weight": "normal",
            "axes.titlesize": TYPE["title"],
            "axes.titleweight": "normal",
            "axes.titlelocation": "left",
            "axes.labelsize": TYPE["label"],
            "xtick.labelsize": TYPE["tick"],
            "ytick.labelsize": TYPE["tick"],
            "legend.fontsize": TYPE["legend"],
            "legend.frameon": False,
            "axes.edgecolor": BORDER,
            "axes.linewidth": LINES["axis"],
            "axes.labelcolor": TEXT_COLORS["label"],
            "axes.titlecolor": TEXT_COLORS["title"],
            "xtick.color": TEXT_COLORS["tick"],
            "ytick.color": TEXT_COLORS["tick"],
            "xtick.major.size": 3.0,
            "ytick.major.size": 3.0,
            "xtick.major.width": 0.7,
            "ytick.major.width": 0.7,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": False,
            "grid.color": GRID,
            "grid.linewidth": 0.6,
            "grid.alpha": 0.7,
            "axes.axisbelow": True,
            "lines.linewidth": LINES["data"],
            "lines.markersize": 5.0,
            "lines.solid_capstyle": "round",
            "figure.facecolor": SURFACE,
            "savefig.facecolor": SURFACE,
            "figure.constrained_layout.use": True,
            "savefig.pad_inches": PAD,
            "axes.unicode_minus": False,
            "svg.fonttype": "none",
        }
    )


def save(fig, stem: Path, max_width: float | None = MAX_WIDTH) -> None:
    """Write ``stem.png`` and ``stem.svg``, then close the figure.

    A wide canvas is reduced in physical width before rendering, not resampled afterwards. That keeps the type at
    its point size while making it larger relative to the document width. A dense schematic may pass a larger
    ``max_width`` when 7.4 inches would force labels into each other.
    """
    stem = Path(stem)
    width, height = fig.get_size_inches()
    if max_width is not None and width > max_width:
        fig.set_size_inches(max_width, height * max_width / width)
    fig.savefig(stem.with_suffix(".png"), dpi=DPI, bbox_inches="tight", pad_inches=PAD)
    fig.savefig(stem.with_suffix(".svg"), format="svg", bbox_inches="tight", pad_inches=PAD)
    plt.close(fig)


# The style lives in one flat helper module; this alias keeps the documented
# ``from tools.figures.figure_style import style`` import equal to the old package-submodule form.
style = sys.modules[__name__]
