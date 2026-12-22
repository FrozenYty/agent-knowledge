from __future__ import annotations

import importlib.util
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


figure_drawio = _load("test_figure_drawio", ROOT / "tools" / "figures" / "figure_drawio.py")
drawio = figure_drawio


def test_style_tokens_and_render_are_semantic_and_vector(tmp_path):
    pytest.importorskip("matplotlib")
    style = _load("test_figure_style", ROOT / "tools" / "figures" / "figure_style.py")

    assert style.ROLES["data"] == "#0072B2"
    assert style.ROLES["warning"] == "#D55E00"
    assert style.CJK_AVAILABLE == (style.FONT_SANS != "DejaVu Sans")
    style.apply()
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=style.FIGSIZE["single"])
    ax.plot([0, 1], [0, 1], color=style.ROLES["data"], marker=style.MARKERS["data"])
    ax.set_title("demo")
    style.save(fig, tmp_path / "demo")
    png = tmp_path / "demo.png"
    svg = tmp_path / "demo.svg"
    assert png.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    root = ET.parse(svg).getroot()
    assert root.tag.endswith("svg")
    assert not any(node.tag.endswith("image") for node in root.iter())
    assert "data:image" not in svg.read_text(encoding="utf-8")


def test_drawio_lookup_order_config_env_path(tmp_path, monkeypatch):
    fake = tmp_path / "drawio.exe"
    fake.write_text("stub", encoding="utf-8")
    monkeypatch.setenv("DRAWIO_EXE", str(fake))

    found = drawio.lookup("")
    assert found["source"] == "DRAWIO_EXE"
    assert found["available"] is True
    assert found["executable"] == str(fake)

    monkeypatch.setattr(drawio, "ROOT", tmp_path)
    (tmp_path / "config.toml").write_text(
        '[tools.figures]\ndrawio = "' + str(fake).replace("\\", "\\\\") + '"\n',
        encoding="utf-8",
    )
    found = drawio.lookup()
    assert found["source"] == "config"
    assert found["executable"] == str(fake)

    monkeypatch.delenv("DRAWIO_EXE", raising=False)
    monkeypatch.setattr(drawio.shutil, "which", lambda name: None)
    assert drawio.lookup("")["available"] is False
    assert figure_drawio is drawio


def test_drawio_xml_failure_does_not_publish_new_outputs(tmp_path, monkeypatch):
    source = tmp_path / "diagram.drawio"
    source.write_text("<mxfile>old</mxfile>", encoding="utf-8")
    stem = tmp_path / "diagram"
    (tmp_path / "diagram.png").write_bytes(b"old-png")
    (tmp_path / "diagram.svg").write_text("old-svg", encoding="utf-8")
    monkeypatch.setattr(drawio, "executable", lambda: "fake-drawio")

    def fake_run(exe, args, layout, source_path, output):
        if args is drawio.XML_ARGS:
            raise RuntimeError("xml export failed")
        output.write_bytes(b"new-png" if args is drawio.PNG_ARGS else b"new-svg")

    monkeypatch.setattr(drawio, "_run", fake_run)
    with pytest.raises(RuntimeError, match="xml export failed"):
        drawio.export(source, stem, layout="horizontalFlow")
    assert (tmp_path / "diagram.png").read_bytes() == b"old-png"
    assert (tmp_path / "diagram.svg").read_text(encoding="utf-8") == "old-svg"
    assert source.read_text(encoding="utf-8") == "<mxfile>old</mxfile>"
