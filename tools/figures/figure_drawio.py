"""Export a draw.io source through the desktop CLI.

The source is a semantic graph. Its coordinates are a cache of the last ELK layout: every export runs the layout,
writes PNG and SVG, and then writes the laid-out XML back to the source. That keeps the file readable when it is
opened in the draw.io editor while the next export still re-runs the layout.

A chapter generator at ``vault/figures/<KNW>/figures.py`` uses this helper for layered structural diagrams, and with
``layout=None`` for hand-positioned geometry-critical diagrams. The reader still needs only the PNG; the
``.drawio`` source and the CLI are development artifacts. The machine contract is ``tools/figures/README.md`` and
the figure method is the ``figure-workflow`` skill.

The executable is a local tool setting, not a repository path: ``[tools.figures].drawio`` in the
workspace's ``config.toml``, then ``DRAWIO_EXE``, then ``drawio`` / ``draw.io`` on ``PATH``. The
workspace root is passed explicitly (``ctx.root`` from the tool, ``root=ROOT`` from a generator) or
derived from the source's ancestor ``config.toml``; the helper has no module-level workspace path and
no platform-specific install-path fallback.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

sys.dont_write_bytecode = True

PNG_ARGS = ("-x", "-f", "png", "-s", "2", "-b", "20", "--embed-diagram")
# The CLI embeds fonts by default. For these CJK labels that turns every HTML label into a base64 raster fallback;
# without the embedded fonts the SVG keeps live <text> fallbacks next to the live foreignObject labels.
SVG_ARGS = ("-x", "-f", "svg", "-b", "20", "--embed-diagram", "--embed-svg-fonts", "false")
XML_ARGS = ("-x", "-f", "xml")


def _configured(root: Path) -> str:
    """Return ``[tools.figures].drawio`` from ``root``'s config, or an empty string."""
    try:
        with (Path(root) / "config.toml").open("rb") as handle:
            config = tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError):
        return ""
    tools = config.get("tools")
    figures = tools.get("figures") if isinstance(tools, dict) else None
    value = figures.get("drawio") if isinstance(figures, dict) else None
    return value.strip() if isinstance(value, str) else ""


def _resolve(candidate: str) -> str | None:
    """A configured value is either an executable path or a command on PATH."""
    value = candidate.strip()
    if not value:
        return None
    path = Path(value).expanduser()
    if path.is_file():
        return str(path)
    return shutil.which(value)


def lookup(setting: str | None = None, root: Path | None = None) -> dict[str, object]:
    """The one lookup order: the configured setting, then DRAWIO_EXE, then PATH.

    ``setting`` defaults to ``[tools.figures].drawio`` from ``root``'s config.toml; callers with a
    workspace root pass it explicitly. Pass an explicit ``setting`` to override it, or an empty string
    to skip configuration and try the environment and PATH only. Without a root no configuration can
    be read, so only the environment and PATH are tried.
    """
    if setting is not None:
        configured = setting
    elif root is not None:
        configured = _configured(root)
    else:
        configured = ""
    for source, candidate in (
        ("config", configured.strip()),
        ("DRAWIO_EXE", os.environ.get("DRAWIO_EXE", "").strip()),
    ):
        if not candidate:
            continue
        resolved = _resolve(candidate)
        if resolved:
            return {"source": source, "executable": resolved, "available": True}
    found = shutil.which("drawio") or shutil.which("draw.io")
    if found:
        return {"source": "PATH", "executable": found, "available": True}
    return {"source": "missing", "executable": None, "available": False}


def executable(root: Path | None = None) -> str:
    found = lookup(root=root)
    if found["available"]:
        return str(found["executable"])
    raise RuntimeError(
        "draw.io CLI not found; set [tools.figures].drawio in config.toml, DRAWIO_EXE, "
        "or put drawio on PATH"
    )


def _source_root(source: Path) -> Path | None:
    """Return the workspace root that owns a chapter generator's source, if there is one.

    A generator's source is ``vault/figures/<KNW>/<stem>.drawio`` below the workspace root; the nearest
    ancestor with a ``config.toml`` is that root. A source outside a workspace has no root, so no
    configuration is consulted for it.
    """
    for candidate in source.resolve().parents:
        if (candidate / "config.toml").is_file():
            return candidate
    return None


def _run(exe: str, args: tuple[str, ...], layout: str | None, source: Path, output: Path) -> None:
    command = [exe, *args]
    if layout is not None:
        command += ["--layout", layout]
    command += ["-o", str(output), str(source)]
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            timeout=180,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"draw.io export timed out after 180 seconds: {source}") from exc
    if completed.returncode != 0:
        raw = completed.stderr or completed.stdout or b""
        detail = raw.decode("utf-8", errors="replace").strip() if isinstance(raw, bytes) else str(raw).strip()
        raise RuntimeError(f"draw.io export failed ({completed.returncode}): {detail}")
    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError(f"draw.io export produced no file: {output}")


def export(
    source: Path,
    stem: Path,
    layout: str | None = "horizontalFlow",
    root: Path | None = None,
) -> None:
    """Export ``source`` to ``stem.png`` and ``stem.svg``.

    With a ``layout`` name (or JSON-encoded layout array string) the ELK preset is applied before every export and
    is then written back to ``source`` as a canonical, readable ``.drawio`` file. With ``layout=None`` the authored
    coordinates are kept: the source is a hand-positioned diagram whose geometry carries the message, and no layout
    engine runs. ``root`` is the workspace root used for the configured draw.io lookup; when omitted,
    the nearest ancestor of ``source`` with a ``config.toml`` supplies it.
    """
    source = Path(source)
    stem = Path(stem)
    if not source.is_file():
        raise FileNotFoundError(f"missing draw.io source: {source}")
    workspace = Path(root) if root is not None else _source_root(source)
    exe = executable(workspace) if workspace is not None else executable()
    stem.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=stem.parent, prefix=".drawio-export-") as temporary:
        temporary_dir = Path(temporary)
        png = temporary_dir / "figure.png"
        svg = temporary_dir / "figure.svg"
        # Use the same layout for both formats so PNG and SVG agree.
        _run(exe, PNG_ARGS, layout, source, png)
        _run(exe, SVG_ARGS, layout, source, svg)
        canonical: Path | None = None
        if layout is not None:
            # Stage the canonical source before publishing any output, so a failed XML export cannot leave new
            # PNG/SVG bytes beside an old .drawio source.
            canonical = temporary_dir / "source.drawio"
            _run(exe, XML_ARGS, layout, source, canonical)
        png.replace(stem.with_suffix(".png"))
        svg.replace(stem.with_suffix(".svg"))
        if canonical is not None:
            # The source becomes the laid-out source, so opening it in draw.io shows the same arrangement as the
            # export. A hand-positioned source (layout=None) is already canonical and is left untouched.
            canonical.replace(source)


# The helper is one flat module; this alias keeps the documented
# ``from tools.figures.figure_drawio import drawio`` import equal to the module itself.
drawio = sys.modules[__name__]
