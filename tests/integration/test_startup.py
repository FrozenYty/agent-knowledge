from __future__ import annotations

import json
import re

from tests.support import run_ws

KN_STARTUP = (
    "startup — run these steps in ascending order\n"
    "\n"
    "  30  python tools/tools.py check\n"
    "      Run every check.\n"
    "      owner: tools/check/README.md#start\n"
    "\n"
    "  40  python tools/tools.py spec\n"
    "      Show enabled commands for this instance.\n"
    "      owner: tools/README.md#start\n"
    "\n"
    "  50  python tools/tools.py update notice\n"
    "      Print a cached notice when a newer template release is available.\n"
    "      owner: tools/update/README.md#start\n"
)


def _replace(path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{old!r} not in {path}"
    path.write_text(text.replace(old, new, 1), encoding="utf-8", newline="\n")


def _rows(stdout: str) -> list[tuple[int, str]]:
    return [
        (int(match.group(1)), match.group(2))
        for line in stdout.splitlines()
        if (match := re.match(r"^\s*(\d+)\s+python tools/tools\.py (.+)$", line))
    ]


def test_startup_view_is_the_explicit_ascending_checklist(workspace):
    result = run_ws(workspace, "startup", session=None)
    assert result.ok, result.stderr
    assert result.stderr == ""
    assert result.stdout == KN_STARTUP
    extra = run_ws(workspace, "startup", "unexpected", session=None)
    assert extra.returncode == 2
    assert extra.stdout == ""
    assert extra.stderr == "knowledge: startup: takes no arguments\n"


def test_startup_order_comes_from_explicit_values_not_tool_order(workspace):
    _replace(
        workspace / "tools" / "check" / "tool.toml",
        "startup_order = 30",
        "startup_order = 35",
    )
    _replace(
        workspace / "tools" / "update" / "tool.toml",
        "startup_order = 50",
        "startup_order = 25",
    )
    result = run_ws(workspace, "startup", session=None)
    assert result.ok, result.stderr
    assert _rows(result.stdout) == [
        (25, "update notice"),
        (35, "check"),
        (40, "spec"),
    ]


def test_startup_contract_is_absent_from_spec(workspace):
    spec = json.loads(run_ws(workspace, "spec", session=None).stdout)
    assert "startup" not in spec
    for tool in spec["tools"]:
        for command in tool["commands"]:
            assert "startup_order" not in command
    help_result = run_ws(workspace, "--help", session=None)
    assert help_result.ok, help_result.stderr
    commands = help_result.stdout.split("Commands:", 1)[1]
    names = [line.split()[0] for line in commands.splitlines() if line.strip()]
    assert names == ["host", "check", "figures", "library", "tmp", "update"]


def test_invalid_startup_order_declarations_fail_fast(workspace):
    manifest = workspace / "tools" / "check" / "tool.toml"
    for old, new, fragment in (
        ("startup_order = 30", "startup_order = 0", "startup_order must be a positive integer"),
        ("startup_order = 30", "startup_order = true", "startup_order must be a positive integer"),
        ("startup_order = 30", "startup_order = -1", "startup_order must be a positive integer"),
        ("startup_order = 30", "startup_order = 40", "already used by kernel spec"),
        ("startup_order = 30", "startup_order = 50", "startup_order 50 is already used by"),
    ):
        original = manifest.read_text(encoding="utf-8")
        manifest.write_text(original.replace(old, new, 1), encoding="utf-8", newline="\n")
        result = run_ws(workspace, "startup", session=None)
        manifest.write_text(original, encoding="utf-8", newline="\n")
        assert result.returncode == 2, (old, new)
        assert result.stdout == ""
        assert fragment in result.stderr


def test_startup_command_requires_no_session(workspace):
    manifest = workspace / "tools" / "update" / "tool.toml"
    original = manifest.read_text(encoding="utf-8")
    _replace(
        manifest,
        "startup_order = 50",
        "requires_session = true\nstartup_order = 50",
    )
    result = run_ws(workspace, "startup", session=None)
    manifest.write_text(original, encoding="utf-8", newline="\n")
    assert result.returncode == 2
    assert "must not require a session" in result.stderr


def test_startup_command_rejects_required_params(workspace):
    directory = workspace / "tools" / "requires-param"
    directory.mkdir()
    directory.joinpath("tool.toml").write_text(
        "\n".join(
            [
                "schema = 1",
                'name = "requires-param"',
                'summary = "Temporary startup with a required param."',
                'entry = "requires_param.py"',
                'protocol = "none"',
                "",
                "[[commands]]",
                'path = ["go"]',
                'summary = "Go."',
                "mutates = false",
                "startup_order = 99",
                "[[commands.params]]",
                'name = "target"',
                'kind = "value"',
                "required = true",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    directory.joinpath("requires_param.py").write_text(
        "def go(ctx, argv):\n    return 0\n\nHANDLERS = {('go',): go}\n",
        encoding="utf-8",
    )
    directory.joinpath("README.md").write_text(
        "# requires-param\n\n## Start\n\nRun go.\n", encoding="utf-8"
    )
    result = run_ws(workspace, "startup", session=None)
    assert result.returncode == 2
    assert "must not have required params" in result.stderr


def test_agents_start_requires_the_startup_view(workspace):
    agents = workspace / "AGENTS.md"
    text = agents.read_text(encoding="utf-8")
    assert "python tools/tools.py startup" in text
    agents.write_text(
        text.replace("python tools/tools.py startup", "python tools/tools.py spec"),
        encoding="utf-8",
        newline="\n",
    )
    result = run_ws(workspace, "check", session=None)
    assert result.returncode == 1
    assert "ROUTE-4" in result.stdout
    assert "python tools/tools.py startup" in result.stdout


def test_agents_start_requires_the_ascending_order(workspace):
    agents = workspace / "AGENTS.md"
    text = agents.read_text(encoding="utf-8")
    assert "ascending order" in text
    agents.write_text(
        text.replace("ascending order", "listed order", 1),
        encoding="utf-8",
        newline="\n",
    )
    result = run_ws(workspace, "check", session=None)
    assert result.returncode == 1
    assert "ROUTE-4" in result.stdout
    assert "ascending order" in result.stdout


def test_startup_tool_requires_owner_start_section(workspace):
    readme = workspace / "tools" / "check" / "README.md"
    text = readme.read_text(encoding="utf-8")
    assert "## Start" in text
    readme.write_text(text.replace("## Start", "## Start notes", 1), encoding="utf-8")
    result = run_ws(workspace, "check", session=None)
    assert result.returncode == 1
    assert "tools/check/README.md: STARTUP-2" in result.stdout


def test_protocol_manifest_startup_order_is_reported(workspace):
    protocol = workspace / "tools" / "library" / "protocol.toml"
    text = protocol.read_text(encoding="utf-8")
    assert '[[commands]]\nname = "verify"' in text
    protocol.write_text(
        text.replace('[[commands]]\nname = "verify"', '[[commands]]\nname = "verify"\nstartup_order = 60', 1),
        encoding="utf-8",
        newline="\n",
    )
    result = run_ws(workspace, "check", session=None)
    assert result.returncode == 1
    assert "STARTUP-1" in result.stdout
    assert "only allowed on tool.toml commands" in result.stdout


def test_duplicate_static_command_paths_are_rejected(workspace):
    manifest = workspace / "tools" / "check" / "tool.toml"
    text = manifest.read_text(encoding="utf-8")
    manifest.write_text(
        text
        + "\n[[commands]]\n"
        + "path = []\n"
        + 'summary = "Duplicate check."\n'
        + "mutates = false\n",
        encoding="utf-8",
        newline="\n",
    )
    result = run_ws(workspace, "startup", session=None)
    assert result.returncode == 2
    assert "duplicate command (root)" in result.stderr


def test_kernel_startup_owner_requires_a_start_section(workspace):
    readme = workspace / "tools" / "README.md"
    text = readme.read_text(encoding="utf-8")
    assert "## Start" in text
    readme.write_text(text.replace("## Start", "## Start notes", 1), encoding="utf-8")
    result = run_ws(workspace, "check", session=None)
    assert result.returncode == 1
    assert "tools/README.md: STARTUP-2" in result.stdout
