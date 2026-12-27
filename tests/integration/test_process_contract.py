"""The real process boundary for the knowledge workspace.

The rest of the behavior suite runs the kernel in-process; these tests keep the actual
entry, cwd independence, exit status and stdio honest.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from tests.support import run_ws

pytestmark = pytest.mark.process


def _read_only_snapshot(root: Path) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if relative.parts and relative.parts[0] == "tmp":
            continue
        files[relative.as_posix()] = path.read_bytes()
    return files


def test_real_entry_version_does_not_load_tools(workspace):
    broken = workspace / "tools" / "zzz-broken"
    broken.mkdir()
    (broken / "tool.toml").write_text("this is not valid toml = [\n", encoding="utf-8")

    result = run_ws(workspace, "--version", real_cli=True)

    assert result.ok, result.stderr
    version = (workspace / "VERSION").read_text(encoding="utf-8").strip()
    assert result.stdout.strip() == f"knowledge {version}"


def test_unknown_tool_and_command_print_the_root_prefix_once(workspace):
    tool = run_ws(workspace, "no-such-tool")
    assert tool.returncode == 2
    assert tool.stderr == (
        "knowledge: unknown tool 'no-such-tool'; try `python tools/tools.py --help`\n"
    )
    command = run_ws(workspace, "host", "bogus")
    assert command.returncode == 2
    assert command.stderr == "knowledge: host: unknown command 'bogus'\n"


def test_real_entry_runs_from_an_unrelated_working_directory(workspace, tmp_path):
    result = run_ws(workspace, "--help", real_cli=True, cwd=tmp_path)

    assert result.ok, result.stderr
    assert f"root:    {workspace.resolve()}" in result.stdout
    assert "host:" in result.stdout


def test_inprocess_and_real_cli_agree_on_read_only_success(workspace):
    for args in (
        ("--version",),
        ("spec",),
        ("startup",),
        ("finish",),
        ("--help",),
        ("library", "list"),
        ("figures", "list"),
        ("check",),
    ):
        in_process = run_ws(workspace, *args)
        real = run_ws(workspace, *args, real_cli=True)
        assert (in_process.returncode, in_process.stdout, in_process.stderr) == (
            real.returncode,
            real.stdout,
            real.stderr,
        ), f"in-process/real mismatch for {args!r}"


def test_inprocess_and_real_cli_agree_on_failures_without_writes(workspace):
    before = _read_only_snapshot(workspace)
    for args in (
        ("no-such-tool",),
        ("library", "new"),
        ("figures", "new", "KNW0000000000000000"),
    ):
        in_process = run_ws(workspace, *args)
        real = run_ws(workspace, *args, real_cli=True)
        assert in_process.returncode != 0
        assert (in_process.returncode, in_process.stdout, in_process.stderr) == (
            real.returncode,
            real.stdout,
            real.stderr,
        ), f"in-process/real failure mismatch for {args!r}"
    assert _read_only_snapshot(workspace) == before


def test_real_cli_process_exit_is_observable(workspace):
    completed = subprocess.run(
        [sys.executable, "-B", str(workspace / "tools" / "tools.py"), "--version"],
        cwd=str(workspace),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
    )

    assert completed.returncode == 0
    assert completed.stdout.strip().startswith("knowledge ")
    assert completed.stderr == ""
