from __future__ import annotations

import base64
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tests.library_support import PNG_1X1, SVG_1X1, VERIFY_NOTE, chapter_body, set_body
from tests.support import run_ws


def _new(workspace: Path, title: str = "图示测试章") -> str:
    result = run_ws(
        workspace,
        "library",
        "new",
        "--title",
        title,
        "--summary",
        "一张图的测试章节。",
        "--topic",
        "figures",
    )
    assert result.ok, result.stderr
    return result.stdout.strip()


def _verify(workspace: Path, record_id: str) -> None:
    result = run_ws(workspace, "library", "verify", record_id, "--note", VERIFY_NOTE)
    assert result.ok, result.stdout + result.stderr


def _builder(workspace: Path, record_id: str) -> Path:
    """Replace the fixture generator with one that writes the sample pair without dependencies."""
    script = workspace / "vault" / "figures" / record_id / "figures.py"
    png_b64 = base64.b64encode(PNG_1X1).decode("ascii")
    script.write_text(
        "\n".join(
            [
                "from pathlib import Path",
                "import base64",
                "HERE = Path(__file__).resolve().parent",
                f"(HERE / 'sample.png').write_bytes(base64.b64decode('{png_b64}'))",
                "(HERE / 'sample.svg').write_text(",
                "    '<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"1\" height=\"1\"><rect width=\"1\" height=\"1\"/></svg>\\n',",
                "    encoding='utf-8',",
                ")",
                "",
            ]
        ),
        encoding="utf-8",
    )
    return script


def test_figures_build_check_and_reference_contract(workspace):
    record_id = _new(workspace)
    set_body(workspace, record_id, chapter_body())
    _builder(workspace, record_id)
    built = run_ws(workspace, "figures", "build", record_id)
    assert built.ok, built.stdout + built.stderr
    assert built.stdout == f"figures: built {record_id}\nfigures build: 1 package(s) ok\n"
    assert built.stderr == ""
    assert (workspace / "vault" / "figures" / record_id / "sample.png").is_file()
    assert run_ws(workspace, "figures", "check").ok
    listed = run_ws(workspace, "figures", "list")
    assert listed.ok and record_id in listed.stdout and "sample" in listed.stdout

    # A missing vector export is a FIG-3 problem.
    svg = workspace / "vault" / "figures" / record_id / "sample.svg"
    saved = svg.read_bytes()
    svg.unlink()
    checked = run_ws(workspace, "figures", "check")
    assert checked.returncode == 1
    assert "FIG-3" in checked.stdout
    svg.write_bytes(saved)
    assert run_ws(workspace, "figures", "check").ok


def test_verify_refuses_a_broken_figure_package(workspace):
    record_id = _new(workspace)
    set_body(workspace, record_id, chapter_body())
    _builder(workspace, record_id)
    built = run_ws(workspace, "figures", "build", record_id)
    assert built.ok, built.stdout + built.stderr
    assert run_ws(workspace, "figures", "check").ok

    svg = workspace / "vault" / "figures" / record_id / "sample.svg"
    saved = svg.read_bytes()
    svg.unlink()
    refused = run_ws(workspace, "library", "verify", record_id, "--note", VERIFY_NOTE)
    assert refused.returncode == 1, refused.stdout + refused.stderr
    assert "FIG-3" in refused.stdout
    assert "figure problem(s); state unchanged" in refused.stdout
    listed = run_ws(workspace, "library", "list")
    assert f"{record_id}  drafted" in listed.stdout
    assert not (workspace / "vault" / "library" / "journal" / "events.tsv").exists()

    svg.write_bytes(saved)
    _verify(workspace, record_id)
    assert f"{record_id}  verified" in run_ws(workspace, "library", "list").stdout


def test_figures_check_orphan_and_unreferenced(workspace):
    record_id = _new(workspace)
    set_body(workspace, record_id, chapter_body())
    check = run_ws(workspace, "figures", "check")
    assert check.ok, check.stdout

    # Orphan package for a valid-looking but absent entry.
    orphan = workspace / "vault" / "figures" / "KNW20990101T000000Z0000"
    orphan.mkdir(parents=True)
    (orphan / "figures.py").write_text('"""orphan"""\n', encoding="utf-8")
    checked = run_ws(workspace, "figures", "check")
    assert checked.returncode == 1
    assert "FIG-2" in checked.stdout
    orphan_dir = orphan
    import shutil

    shutil.rmtree(orphan_dir)

    # Remove the image use from the chapter: the package PNG is now unreferenced.
    body = chapter_body()
    body = re.sub(r"!\[[^\]]*\]\([^)]*\)\n\n\*[^\n]*\*\n\n", "", body)
    set_body(workspace, record_id, body)
    checked = run_ws(workspace, "figures", "check")
    assert checked.returncode == 1
    assert "FIG-4" in checked.stdout


def test_figures_check_static_svg_and_new_requires_entry(workspace):
    record_id = _new(workspace)
    set_body(workspace, record_id, chapter_body())
    svg = workspace / "vault" / "figures" / record_id / "sample.svg"
    svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"><image href="x.png"/></svg>\n',
        encoding="utf-8",
    )
    checked = run_ws(workspace, "figures", "check")
    assert checked.returncode == 1
    assert "FIG-5" in checked.stdout

    missing = run_ws(workspace, "figures", "new", "KNW20990101T000000Z0000")
    assert missing.returncode == 2


@pytest.mark.parametrize(
    "svg_body",
    [
        '<svg xmlns="http://www.w3.org/2000/svg"><image href="x.png"/></svg>\n',
        '<svg xmlns="http://www.w3.org/2000/svg"><foreignObject><img src="x.png"/></foreignObject></svg>\n',
        '<svg xmlns="http://www.w3.org/2000/svg"><style>rect{background:url(data:image/png;base64,AAAA)}</style></svg>\n',
    ],
)
def test_svg_raster_embeddings_are_rejected(workspace, svg_body):
    record_id = _new(workspace)
    set_body(workspace, record_id, chapter_body())
    svg = workspace / "vault" / "figures" / record_id / "sample.svg"
    svg.write_text(svg_body, encoding="utf-8")
    checked = run_ws(workspace, "figures", "check")
    assert checked.returncode == 1
    assert "FIG-5" in checked.stdout


@pytest.mark.parametrize(
    "change",
    [
        lambda body: body.replace("sample.png", "figures.py"),
        lambda body: body.replace("sample.png", "sample.svg"),
        lambda body: body.replace("../../figures/__ID__/sample.png", "https://example.test/outside.png"),
        lambda body: body.replace(
            "![一张说明函数调用的示意图](../../figures/__ID__/sample.png)",
            "<!-- ![一张说明函数调用的示意图](../../figures/__ID__/sample.png) -->",
        ),
        lambda body: body.replace(
            "![一张说明函数调用的示意图](../../figures/__ID__/sample.png)",
            "    ![一张说明函数调用的示意图](../../figures/__ID__/sample.png)",
        ),
        lambda body: body.replace(
            "![一张说明函数调用的示意图](../../figures/__ID__/sample.png)",
            "\\![一张说明函数调用的示意图](../../figures/__ID__/sample.png)",
        ),
        lambda body: body.replace(
            "![一张说明函数调用的示意图](../../figures/__ID__/sample.png)",
            "![一张说明函数调用的示意图][fig]",
        ).replace("### 2.2 一个调用", "[fig]: ../../figures/__ID__/sample.png\n\n### 2.2 一个调用"),
        lambda body: body.replace(
            "![一张说明函数调用的示意图](../../figures/__ID__/sample.png)",
            '<img src="../../figures/__ID__/sample.png" alt="一张说明函数调用的示意图">',
        ),
    ],
)
def test_non_rendered_or_foreign_images_cannot_satisfy_the_floor(workspace, change):
    record_id = _new(workspace)
    body = change(chapter_body())
    set_body(workspace, record_id, body)
    checked = run_ws(workspace, "figures", "check")
    assert checked.returncode == 1, checked.stdout
    verified = run_ws(workspace, "library", "verify", record_id, "--note", VERIFY_NOTE)
    assert verified.returncode == 1, verified.stdout
    assert "at least 1 generated figure" in verified.stdout


def test_frontmatter_image_does_not_reference_a_figure(workspace):
    record_id = _new(workspace)
    set_body(workspace, record_id, chapter_body())
    package = workspace / "vault" / "figures" / record_id
    (package / "second.png").write_bytes(PNG_1X1)
    (package / "second.svg").write_text(SVG_1X1, encoding="utf-8")
    entry = workspace / "vault" / "library" / "entries" / f"{record_id}.md"
    text = entry.read_text(encoding="utf-8")
    image = f"![第二张图](../../figures/{record_id}/second.png)"
    text = text.replace("summary: 一张图的测试章节。", f'summary: "摘要 {image}"')
    entry.write_text(text, encoding="utf-8")
    checked = run_ws(workspace, "figures", "check")
    assert checked.returncode == 1
    assert "FIG-4" in checked.stdout


def test_figures_new_scaffolds_live_entry(workspace):
    record_id = _new(workspace)
    created = run_ws(workspace, "figures", "new", record_id)
    assert created.ok, created.stdout + created.stderr
    assert created.stdout == f"figures: created vault/figures/{record_id}/figures.py\n"
    assert created.stderr == ""
    script = workspace / "vault" / "figures" / record_id / "figures.py"
    assert script.is_file()
    assert "figure_style" in script.read_text(encoding="utf-8")
    assert run_ws(workspace, "figures", "check").ok


def test_template_generator_builds_when_matplotlib_and_cjk_font_are_available(workspace):
    pytest.importorskip("matplotlib")
    spec = importlib.util.spec_from_file_location("test_figure_style_integration", ROOT / "tools" / "figures" / "figure_style.py")
    assert spec is not None and spec.loader is not None
    style = importlib.util.module_from_spec(spec)
    sys.modules["test_figure_style_integration"] = style
    spec.loader.exec_module(style)

    if not style.CJK_AVAILABLE:
        pytest.skip("the scaffold's Chinese labels need a CJK font")
    record_id = _new(workspace)
    created = run_ws(workspace, "figures", "new", record_id)
    assert created.ok, created.stderr
    built = run_ws(workspace, "figures", "build", record_id)
    assert built.ok, built.stdout + built.stderr
    package = workspace / "vault" / "figures" / record_id
    assert (package / "figure-name.png").is_file()
    assert (package / "figure-name.svg").is_file()


def test_figures_build_reports_missing_generator_on_stderr(workspace):
    record_id = _new(workspace)
    empty = run_ws(workspace, "figures", "build")
    assert empty.returncode == 0
    assert empty.stdout == "figures: no packages\n"
    assert empty.stderr == ""

    package = workspace / "vault" / "figures" / record_id
    package.mkdir(parents=True)
    failed = run_ws(workspace, "figures", "build")
    assert failed.returncode == 1
    assert failed.stdout == "figures build: 1 package(s) failed\n"
    assert failed.stderr == f"figures build: {record_id} (figures.py is missing)\n"


@pytest.mark.parametrize(
    ("script_body", "exit_code", "detail"),
    [
        (
            "import sys\nprint('generator detail: bad input', file=sys.stderr)\nraise SystemExit(3)\n",
            3,
            "generator detail: bad input\n",
        ),
        ("print('stdout detail only')\nraise SystemExit(2)\n", 2, "stdout detail only\n"),
        ("raise SystemExit(7)\n", 7, ""),
    ],
)
def test_figures_build_failure_event_and_raw_detail(workspace, script_body, exit_code, detail):
    record_id = _new(workspace)
    package = workspace / "vault" / "figures" / record_id
    package.mkdir(parents=True)
    (package / "figures.py").write_text(script_body, encoding="utf-8")

    failed = run_ws(workspace, "figures", "build", record_id)
    assert failed.returncode == 1
    assert failed.stdout == "figures build: 1 package(s) failed\n"
    assert failed.stderr == f"figures build: {record_id} (build failed, exit {exit_code})\n{detail}"


def test_figures_build_timeout_event_line(workspace, monkeypatch):
    record_id = _new(workspace)
    package = workspace / "vault" / "figures" / record_id
    package.mkdir(parents=True)
    (package / "figures.py").write_text("print('never runs')\n", encoding="utf-8")
    assert run_ws(workspace, "figures", "list").ok  # the kernel loads the figures tool module
    figures_module = sys.modules["ws_tool_figures"]
    seen: dict[str, object] = {}

    def fake_run(args, **kwargs):
        seen["timeout"] = kwargs.get("timeout")
        raise subprocess.TimeoutExpired(cmd=args, timeout=kwargs.get("timeout", 0))

    monkeypatch.setattr(figures_module.subprocess, "run", fake_run)
    timed_out = run_ws(workspace, "figures", "build", record_id)
    assert seen["timeout"] == 300
    assert timed_out.returncode == 1
    assert timed_out.stdout == "figures build: 1 package(s) failed\n"
    assert timed_out.stderr == f"figures build: {record_id} (build timed out after 300s)\n"


def test_library_requires_at_least_one_figure(workspace):
    record_id = _new(workspace)
    # set_body creates the fixture package, but this body has no image reference.
    body = re.sub(r"!\[[^\]]*\]\([^)]*\)\n\n\*[^\n]*\*\n\n", "", chapter_body())
    set_body(workspace, record_id, body)
    verified = run_ws(workspace, "library", "verify", record_id, "--note", VERIFY_NOTE)
    assert verified.returncode == 1
    assert "at least 1 generated figure" in verified.stdout
    assert run_ws(workspace, "library", "index").ok
    assert run_ws(workspace, "library", "check").returncode == 0


def test_floor_requires_a_generated_figure_not_just_any_local_image(workspace):
    record_id = _new(workspace)
    body = chapter_body().replace("../../figures/__ID__/sample.png", "../../docs/README.md")
    set_body(workspace, record_id, body)
    import shutil

    shutil.rmtree(workspace / "vault" / "figures" / record_id)
    checked = run_ws(workspace, "figures", "check")
    assert checked.returncode == 1
    assert "FIG-4" in checked.stdout
    verified = run_ws(workspace, "library", "verify", record_id, "--note", VERIFY_NOTE)
    assert verified.returncode == 1
    assert "at least 1 generated figure" in verified.stdout


def test_figure_package_changes_invalidate_verified_chapter(workspace):
    record_id = _new(workspace)
    set_body(workspace, record_id, chapter_body())
    _verify(workspace, record_id)
    assert run_ws(workspace, "library", "touch", record_id).ok
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 0
    assert "changed since verified" not in checked.stdout

    # A generator/source change is part of the chapter material digest.
    script = workspace / "vault" / "figures" / record_id / "figures.py"
    script.write_text(script.read_text(encoding="utf-8") + "\n# changed after verification\n", encoding="utf-8")
    assert run_ws(workspace, "library", "index").ok
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 0
    assert "changed since verified" in checked.stdout
    assert "VIEW-2" not in checked.stdout

    _verify(workspace, record_id)
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 0
    assert "changed since verified" not in checked.stdout

    # Retired material mismatch is a problem, not just a note.
    assert run_ws(workspace, "library", "retire", record_id, "--reason", "obsolete").ok
    script.write_text(script.read_text(encoding="utf-8") + "\n# changed after retirement\n", encoding="utf-8")
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 1
    assert "JRN-3" in checked.stdout
