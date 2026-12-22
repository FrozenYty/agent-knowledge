# Figure style

This is the visual system for generated chapter figures. For matplotlib it is implemented in `tools/figures/figure_style.py`. For draw.io the same semantic roles, ink, type hierarchy and CJK rule are an authoring requirement in the `.drawio` source: `figure_drawio.py` exports the source and does not inject styles. Use the style tokens or their documented role hex values instead of ad-hoc colours, fonts, or point sizes. The figure form and engine choice are in `figure.md` and `engines.md`; the visual review is in `review.md`.

## Principles

1. **One message per figure.** Style makes the message easier to see; it cannot create one.
2. **Colour carries a role, not decoration.** A reader who remembers the semantic roles can read the chapter's whole figure set.
3. **Hierarchy before ornament.** Ink text, dark ticks, clear rules, one data-line weight. No heavy frames, drop shadows, or rainbow scales.
4. **Text is ink.** Coloured text is hard to read and fails the contrast rule. Colour belongs to marks and fills, never labels.
5. **Colour plus a second channel.** Every colour distinction is also carried by a marker, line style, direct label, or position, so a greyscale print still reads.
6. **The figure speaks the chapter's language.** Explanatory labels follow the chapter's reader language (Chinese for Chinese chapter bodies); technical terms, symbols, units, and code identifiers stay English.

## Semantic palette

The base is the Okabe–Ito qualitative palette, chosen to remain distinguishable under common colour-vision deficiencies. The neutral inks are not from that palette; they carry text and structure. `style.ROLES` holds the semantic role colours; `style.INK`, `style.GRID`, `style.SURFACE`, and `style.TEXT_COLORS` hold the neutral structure and text tokens. Use role names, never raw hex.

| Role | Hex | Contrast on white | Use |
|---|---|---:|---|
| `data` | `#0072B2` | 5.19 | main data line, marker, key element |
| `compare` | `#E69F00` | 2.25 | second series or comparison; marker/area only |
| `state` | `#009E73` | 3.42 | "on", "reached", or "stable"; third categorical series |
| `warning` | `#D55E00` | 3.87 | failure, saturation, the wrong branch |
| `accent` | `#CC79A7` | 3.06 | one emphasis; fourth series |
| `secondary` | `#56B4E9` | 2.31 | light companion series; marker/area only |
| `reference` | `#1F2937` | 14.68 | reference line, secondary annotation, ticks |
| `neutral` | `#6B7280` | 4.83 | borders and inactive objects; never text |
| `highlight` | `#E69F00` | 2.25 | an optional emphasis role, sharing the orange hue; never text |
| `ink` | `#0B1220` | 18.72 | titles, labels, primary text |
| `grid` | `#D1D5DB` | 1.47 | grid when it must exist; usually off |

`ink` and `grid` are neutral tokens (`style.INK`, `style.GRID`), not keys in `style.ROLES`; `style.TEXT_COLORS` maps each text token to ink or reference. Contrast is against white. WCAG asks for at least 3:1 for graphical objects and 4.5:1 for normal text. `compare`, `highlight`, and `secondary` are below 3:1, and `accent`/`state`/`warning` are close to 3:1; use the darker `data` blue, ink/reference neutrals, or an ink outline/direct label for key marks and fine essential lines. The low-contrast roles are supporting series, areas, fills and secondary marks; pair them with an ink label and a second channel, and never rely on them alone. Use `ink` or `reference` for every label; a role colour never becomes text.

`style.TINTS` holds the matching light fills. Use a tint as the area and the role colour as its outline. Do not place text on a tint without checking contrast, and do not invent a tint outside the style module.

## Type scale

| Token | Size | Colour | Use |
|---|---:|---|---|
| `title` | 10.5 pt | ink | optional short label or one-line claim, left aligned |
| `label` | 9.5 pt | ink | axis titles and direct labels |
| `tick` | 8.5 pt | reference | tick labels |
| `legend` | 8.5 pt | ink | legend text when a legend is unavoidable |
| `annotation` | 8.5 pt | reference | short callouts and arrows |
| `small` | 7.5 pt | reference | only when space is genuinely tight; never a core label |

Keep labels and ticks at 8.5 pt or larger at document width. `small` is a last-resort 7.5 pt annotation size, not permission to shrink the figure's reading text; if labels collide, simplify the layout or enlarge the canvas instead. Do not go below 7.5 pt. A title inside the image stays a short label or the one-line claim, not a paragraph.

## CJK font rule

The body face is Microsoft YaHei, Noto Sans SC, or SimHei (CJK-capable), selected as one primary family when the style is applied. DejaVu Sans is only a final non-CJK fallback and cannot render Chinese labels. Do not supply a mixed fallback family list: matplotlib 3.10 does not fall back per glyph. Latin technical terms inside Chinese labels use the same face; code identifiers use `FONT_MONO` (DejaVu Sans Mono).

Call `style.apply()` before creating figures. When any label contains Chinese, call `style.require_cjk()` before rendering. If no CJK face is installed, `style.CJK_AVAILABLE` is false and `require_cjk()` raises instead of silently emitting tofu boxes. A draw.io source must not hard-code `fontFamily=DejaVu Sans` or another non-CJK family for Chinese labels; set a CJK-capable family (Microsoft YaHei, Noto Sans SC or SimHei) explicitly in the source and keep text in ink. `figure_drawio.py` does not rewrite fonts; check the opened PNG for missing-glyph boxes.

## Line and marker hierarchy

| Token | Value | Use |
|---|---:|---|
| `axis` | 0.8 pt | axes and ticks |
| `data` | 1.8 pt | main series |
| `guide` | 0.9 pt | reference lines and grids |
| `emphasis` | 2.4 pt | one highlighted series |
| `arrow` | 1.0 pt | annotation arrows |

Markers: circle for `data`, square for `compare`, triangle for `state`, `X` for `warning`, diamond for `accent` (the emphasis role). `highlight` shares `compare`'s orange and has no separate marker token; treat it as a role alias for emphasis by colour, not a new shape. Five categorical series is the ceiling; beyond that use small multiples or a different comparison rather than more hues. Line weight and marker shape are the second channel beside colour.

## Width, resolution, and outputs

- For matplotlib, `style.save(fig, HERE / "<stem>")` normalizes the figure to at most 7.4 inches of physical width before rendering, and saves a 240 dpi PNG plus an editable vector SVG. Point sizes stay fixed, so type remains legible when the PNG is displayed at document width. A dense schematic may pass a larger `max_width` or `None` only when the normal width would collide labels, and the generator should say why. Text in the SVG stays text (`svg.fonttype=none`), not outlines or a raster fallback.
- For draw.io, `figure_drawio.export(source, HERE / "<stem>", layout=...)` uses the CLI's export scale and border settings; it does not apply a 7.4-inch cap, 240 dpi or font family. Keep the opened figure at a normal document width, with 8.5 pt-equivalent or larger reading labels and a CJK-capable family for Chinese text, and record any deliberate deviation. `figures check` rejects an SVG containing a raster `<image>`, `<img>`, `<feImage>` or `data:image` payload.
- The reader needs only the PNG. PNG and SVG are generated build artifacts: do not edit them by hand, and do not hand-pick a palette or literal font size to get around the style.
- The visual system is shared; implementation differs. Matplotlib gets palette, type and CJK via `style.py`. Draw.io sources must carry the same role palette, ink text, type hierarchy and CJK rule explicitly, using the semantic role hex values above rather than one-off RGB values; the export helper only runs layout and the CLI.

If a genuinely new semantic role is needed, raise it with the tool owner and add it to the style module and this table together; do not introduce a local second palette.

## Direct labels and legends

Label the object where it is, in ink, instead of referring to a distant legend. Direct labels are the default; a legend is a fallback when many series cannot be labelled in place. When a legend is unavoidable, keep its frame off, use ink text, and pair every colour with a marker or line-style key. A colour-only legend fails the second-channel rule.

## Colour plus a second channel

Use a semantic role from `style.ROLES` and reinforce it with a marker shape, line style, direct label, or position. Never make colour the only carrier of a distinction. Test the figure in greyscale: the main contrast, wrong branch, or before/after must still be readable. Colour-vision deficiency is part of the design target, not an afterthought.

## Contrast and accessibility

- Keep the essential mark or line distinguishable at 3:1 or better against white, or reinforce a lighter role with an ink outline, direct label and shape/line-style channel; normal text needs 4.5:1. Use `ink` (18.72:1) or `reference` (14.68:1) for text.
- Treat `compare`, `highlight`, `secondary`, `accent`, `state` and `warning` as supporting roles close to or below the 3:1 graphical threshold; never use them for labels or as the sole cue for a fine essential line on white.
- Do not use red/green as the only distinction; use semantic roles plus a second channel.
- Keep direct labels in ink, even when they name a series whose mark is coloured. If two series overlap, offset labels or use small multiples rather than shrinking text.
- Alt text describes the visible elements for a reader who cannot see the PNG; the caption states the claim. Both are required chapter content.

## No chartjunk

Show the data or mechanism, not the software. Avoid default three-dimensional bars, rainbow colour maps, heavy grids, decorative fills, redundant titles, drop shadows, and boxed panels that add no structure. Keep only the grid or frame that helps a reader read a value. Name units on axes, label log scales, and use an axis break only when the break is part of the message. Prefer a clean layout that makes the claim visible over extra chrome.

## Minimal matplotlib pattern

The scaffold from `figures new` already sets up the repository path and the generator entrypoint. The style calls look like this:

```python
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from tools.figures.figure_style import style

HERE = Path(__file__).resolve().parent

style.apply()
style.require_cjk()  # only when the labels contain Chinese

fig, ax = plt.subplots(figsize=style.FIGSIZE["single"], constrained_layout=True)
ax.plot(x, y, color=style.ROLES["data"], marker=style.MARKERS["data"],
        linewidth=style.LINES["data"], markersize=5)
ax.set_xlabel("step count / step")
ax.set_ylabel("response / unit")
ax.set_title("One line that states the figure's claim")
style.save(fig, HERE / "stem")
```

The exact scaffold and helper signatures are in `tools/figures/README.md` and `tools/figures/figure_template.py`; use the scaffold rather than copying a different setup. `style.save()` writes the PNG and SVG pair and closes the figure. A green `figures check` only means the files are structurally valid; the visual review in `review.md` is still required.
