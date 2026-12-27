# Make or revise a chapter figure

This is the command walkthrough for designing, building, embedding and visually reviewing a
generated figure for a live knowledge chapter. The method lives in the
[figure-workflow skill](../../.agents/skills/figure-workflow/SKILL.md) and its
[figure design](../../.agents/skills/figure-workflow/references/figure.md),
[style](../../.agents/skills/figure-workflow/references/style.md),
[engines](../../.agents/skills/figure-workflow/references/engines.md) and
[review](../../.agents/skills/figure-workflow/references/review.md) references; the machine
contract is [tools/figures/README.md](../../tools/figures/README.md). This page does not repeat
their checklists. Chapter text, placement, captions and alt text are owned through the
[text-workflow skill](../../.agents/skills/text-workflow/SKILL.md); the editorial contract is
[tools/library/README.md](../../tools/library/README.md).

## Before you start

- Read [AGENTS.md](../../AGENTS.md), [tools/figures/README.md](../../tools/figures/README.md) and
  the `figure-workflow` `SKILL.md` with its four references. Read the
  [chapter form](../../.agents/skills/text-workflow/references/chapter.md) and
  [review briefs](../../.agents/skills/text-workflow/references/review.md) for where a figure
  belongs, who owns its caption and alt text, and which review fields carry the evidence.
- Run `python tools/tools.py check` and note any pre-existing problem. Run
  `python tools/tools.py spec`; if `figures` or `library` is not listed, stop and do not create
  the area by hand.
- Confirm the entry is live. A new chapter starts with
  [write or revise a knowledge entry](write-a-knowledge-file.md), which allocates the `KNW` ID
  with `library new`. A figure package attaches only to a live entry; read the generated catalog
  or run `python tools/tools.py library list`.
- Confirm the figure's claim, role, placement, caption and alt text with the chapter author before
  drawing. Every chapter needs at least one generated figure (`[figures] minimum = 1`); beyond
  that floor a figure exists only because a claim needs it. If the claim needs "and", split it or
  return to the chapter author.
- Check local build dependencies: matplotlib/numpy for matplotlib figures; the draw.io desktop CLI
  only if the package exports `.drawio` sources. Readers and `figures check` need neither. The
  draw.io lookup order is `[tools.figures].drawio` in the instance `config.toml`, then
  `DRAWIO_EXE`, then `drawio` or `draw.io` on `PATH`. Put a local path only in the instance config
  and merge that file by hand; never commit a machine path in a generator, package or template.
- Inspect the existing packages with `python tools/tools.py figures list`.

## Plan the claim and engine

1. State the figure's one-sentence claim and one role (setup, process, comparison, plot or
   result). Read `figure.md` for the one-claim rule, the five roles, caption and alt rules and
   placement. A figure that only decorates its paragraph is not a figure yet.
2. Choose the engine by the figure's job:

   | Figure's job | Engine | Source and outputs |
   |---|---|---|
   | Data plot, formula-driven geometry, simple annotated schematic | matplotlib | `figures.py` using `tools/figures/figure_style.py`; PNG and editable SVG |
   | Layered structure: block diagram, pipeline, state machine, architecture | draw.io + ELK | semantic `<stem>.drawio` plus a small `figures.py` wrapper using `figure_drawio.py` |
   | Geometry-critical: mechanism, construction, force or velocity layout | draw.io with `layout=None`, or formula-driven matplotlib | authored coordinates exported as written, or exact formula geometry |

   If two engines are plausible, build both and compare the opened PNGs. The detailed choice guide
   is in `figure.md` and the mechanics are in `engines.md`.
3. Choose a lowercase-hyphenated semantic stem (`address-translation`, not `figure-1`), the alt
   text and the caption. Figure numbers live in captions, not filenames; alt describes the visible
   elements and the italic caption's first sentence states the claim.

## Create the package

1. Scaffold the generator for the live entry:

   ```text
   python tools/tools.py figures new <KNW…>
   ```

   It creates `vault/figures/<KNW…>/figures.py` from `tools/figures/figure_template.py` and nothing
   else; it refuses an existing package and never builds a placeholder figure. Edit the copied
   `vault/figures/<ID>/figures.py`, never the tool's template.

2. Keep the package flat and limited to the allowed files:

   ```text
   vault/figures/<KNW…>/
   ├── figures.py
   ├── <stem>.png
   ├── <stem>.svg
   └── <stem>.drawio     optional, matching the same <stem>
   ```

   Every stem needs both PNG and SVG; a `.drawio` source needs matching PNG and SVG exports. The
   PNG is the artifact the chapter embeds; the SVG, generator and source are the editable and
   reproducible record. No subdirectories, stray files, screenshots or hand-edited outputs.

3. Build the figure from its source of truth. For matplotlib, import
   `from tools.figures.figure_style import style`, call `style.apply()`, call
   `style.require_cjk()` before Chinese labels, use semantic `style.ROLES` tokens rather than
   ad-hoc hues, and save with `style.save(fig, HERE / "<stem>")` so the PNG is 240 dpi and the SVG
   is editable. Keep the scaffold's path setup (`ROOT = HERE.parents[2]` from
   `vault/figures/<ID>/figures.py`, inserted into `sys.path`) so `tools.figures` imports resolve
   when the generator runs from the repository root. For draw.io, author a semantic `<stem>.drawio` graph and call
   `drawio.export(source, HERE / "<stem>", layout=...)`: a declared ELK preset such as
   `"horizontalFlow"` for layered structure writes the laid-out XML back to the source; `layout=None`
   for a geometry-critical figure preserves authored coordinates and runs no layout engine. The
   complete import forms, data assertions and layout rules are in `engines.md`.
4. Derive every plotted or encoded value from the chapter's own inputs and cited sources, and
   assert the point, interval, count or label relation that carries the claim. Do not fabricate
   data or copy a number the prose does not support. Never hand-edit a PNG or SVG; fix the
   generator or source and rebuild.

## Build the figures

1. Regenerate from the repository root:

   ```text
   python tools/tools.py figures build [<KNW…>]
   ```

   With an ID it builds that package; without one it builds every package. Each generator runs as
   `python -B vault/figures/<ID>/figures.py` with the repository root as its working directory. Build
   failures and timeouts are reported per package and the command exits 1. A build writes the
   figure outputs; it does not edit chapter text or library state.
2. If a draw.io build fails because the CLI is missing, set `[tools.figures].drawio` in
   `config.toml`, `DRAWIO_EXE`, or put `drawio` on `PATH`. Matplotlib packages still build without
   it. `figures build` is a local development step and is not part of `python tools/tools.py check`.
3. Run the static check:

   ```text
   python tools/tools.py figures check
   ```

   It is read-only and needs no engine. It validates the package shape, allowed files, generator,
   PNG/SVG pairs, `.drawio` exports, PNG signature, vector SVG with no embedded raster, path
   ownership and references (`FIG-1`…`FIG-5`). The aggregate `python tools/tools.py check` runs the
   same rules. A green check proves the artifact contract, not the figure's quality.
4. Open every built PNG at document size. A regenerated image is environment-sensitive: a
   different matplotlib, font set or draw.io layout can change pixels without changing the
   message. Treat a changed PNG as evidence to review, not as an improvement, and rebuild from the
   generator rather than editing the output.

## Embed and review the figure

1. In the chapter, embed the PNG as a relative Markdown image whose target is
   `../../figures/<KNW…>/<stem>.png` — inside the entry's own package, never another entry's and
   never an absolute path. Give the image non-empty alt text that describes the visible elements;
   on the next non-empty line put an italic caption whose first sentence states the claim; any
   following sentence may explain why the figure belongs there or how to read it. The exact form and the caption/alt rules are
   in `figure.md` and `tools/figures/README.md`. Place the figure immediately after the sentence
   that needs it, inside the same section; do not collect figures into a gallery at the end.
2. Every PNG in the package must be referenced from its chapter, and every chapter image must
   stay inside its own package. `figures check` and `library` readiness both reject an image
   outside that package (`FIG-4` and the chapter finding); `library` readiness also owns the
   alt/caption and figure-floor rules, and `library check` reports them.
3. If the figure changed, rebuild with `figures build`. If chapter text or metadata changed, run
   `python tools/tools.py library touch <ID>`; if only figure files changed, run
   `python tools/tools.py library index` so the catalog is current. Then run
   `python tools/tools.py figures check`, `python tools/tools.py library check` and
   the finish view (`python tools/tools.py finish`; its order-10 `check` is the aggregate
   gate).
4. Do the author's open-PNG review before handing the figure on. Walk the checklist in
   `figure-workflow/references/review.md`: one message; claim, caption and alt agree; data,
   numbers, units and labels agree with the prose; no clipping, overlapping text or tiny type;
   contrast and a second channel besides colour; direct labels; correct style roles; flow
   direction and aspect ratio; draw.io source matches the PNG or `layout=None` coordinates are
   unchanged. Fix defects in the generator or source, rebuild, and reopen the new PNG. This
   author check is preparation, not an independent pass.
5. Independent review uses the same chapter passes. The fresh-context **verifier** recomputes
   figure data from the prompt and sources, opens every PNG and checks it against the caption,
   alt and worked example. The separate **cold reader** says what each figure shows, why it is
   there and how it supports the neighbouring claim. The figure briefs and findings form are in
   `figure-workflow/references/review.md`; they are part of the `text-workflow` verifier and
   cold-reader passes, not a third pass, approval state or queue. Record the figure evidence and
   any unopened PNG or unchecked value in the chapter's `library verify --note`; a green
   `figures check` never substitutes for opening the PNG.

## Verify and keep the figure bound

1. Before verifying, confirm that at least one generated figure is built and referenced,
   `figures check` and `library check` report no problems, and the required reviews cover the
   figure package. Then record the gate:

   ```text
   python tools/tools.py library verify <ID> --note "scope=...; verification=...; cold=...; findings=...; not_checked=...; evidence=..."
   ```

   `library verify` runs strict readiness — including `[figures] minimum = 1` — and records a
   **chapter material digest**: the canonical body digest plus every file in `vault/figures/<ID>/`
   sorted by relative path and read as bytes. The generator, PNG, SVG and `.drawio` source are all
   bound. A chapter with no figure package or an empty package keeps the v0.2 body-only digest.
2. After verification, changing any file in `vault/figures/<ID>/` makes the chapter
   `changed since verified`. Run `figures build` after a generator or source change, run
   `library index` to refresh the catalog, and expect `library check` to report the drift as a
   note while the aggregate check stays green. Rebuild, repeat the affected figure review, and
   run `library verify` again (allowed directly from `verified` as a self-transition, or after
   `library revise`). `library touch` changes only `updated_at`; it does not cover figure files.
3. A v0.2 verified entry with no figure package keeps its body-only digest, but the v0.3 floor
   reports its missing figure and `library verify` refuses until it has at least one generated
   figure. Add the figure, build and review it, then verify under the new chapter material digest.
4. `library retire` records the same chapter material digest. Changing a retired chapter's body
   or figure package afterwards is a `JRN-3` problem, not a note. `library restore` returns the
   entry to `drafted`; verification is not restored.

## Gate reminders

- `figures` exit codes: 0 success; 1 check or build failure; 2 usage errors such as an unknown or
  non-live entry, a missing package, or a package that already exists for `figures new`.
  `library` exit codes are 0 success; 1 readiness/check failure or a `list`/`search` read/parse
  failure (findings and summary on stdout); 2 usage, I/O or unknown ID; 3 a transition the
  current state refuses.
- `figures check` is static, read-only and part of the aggregate `check`. `figures build` may be
  unavailable without local engines; it is never a reason to hand-edit an output or commit a
  placeholder.
- A draft's missing figure is a `library check` note; the same gap in a verified entry is a
  problem. Never edit generated catalog pages or the journal; run the owning command.
- `verified` means the chapter material at the recorded digest passed the quality gate; it is not
  truth and not owner acceptance. See [the quality model](../explanation/quality-model.md) and
  [ADR 0012](../decisions/0012-verified-chapters-bind-their-figure-package.md).
