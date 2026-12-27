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

KN_FINISH = (
    "finish — run these steps in ascending order\n"
    "\n"
    "  10  python tools/tools.py check\n"
    "      Run every check.\n"
    "      owner: tools/check/README.md#finish\n"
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
    assert "finish" not in spec
    for tool in spec["tools"]:
        for command in tool["commands"]:
            assert "startup_order" not in command
            assert "finish_order" not in command
    help_result = run_ws(workspace, "--help", session=None)
    assert help_result.ok, help_result.stderr
    commands = help_result.stdout.split("Commands:", 1)[1]
    names = [line.split()[0] for line in commands.splitlines() if line.strip()]
    assert names == ["host", "check", "figures", "library", "tmp", "update"]
    assert "startup" not in names
    assert "finish" not in names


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


def _add_finish_tool(workspace, name: str, *, mutates: bool = False, requires_session: bool = False):
    directory = workspace / "tools" / name
    directory.mkdir()
    directory.joinpath("tool.toml").write_text(
        "\n".join(
            [
                "schema = 1",
                f'name = "{name}"',
                f'summary = "Temporary {name} tool."',
                f'entry = "{name}.py"',
                'protocol = "none"',
                "",
                "[[commands]]",
                'path = ["go"]',
                'summary = "Go."',
                f"mutates = {'true' if mutates else 'false'}",
                f"requires_session = {'true' if requires_session else 'false'}",
                "finish_order = 99",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    directory.joinpath(f"{name}.py").write_text(
        "def go(ctx, argv):\n    return 0\n\nHANDLERS = {('go',): go}\n",
        encoding="utf-8",
    )
    directory.joinpath("README.md").write_text(
        f"# {name}\n\n## Finish\n\nRun go.\n", encoding="utf-8"
    )


def test_finish_view_is_the_explicit_ascending_checklist(workspace):
    result = run_ws(workspace, "finish", session=None)
    assert result.ok, result.stderr
    assert result.stderr == ""
    assert result.stdout == KN_FINISH
    extra = run_ws(workspace, "finish", "unexpected", session=None)
    assert extra.returncode == 2
    assert extra.stdout == ""
    assert extra.stderr == "knowledge: finish: takes no arguments\n"


def test_finish_order_comes_from_explicit_values_not_tool_order(workspace):
    _replace(
        workspace / "tools" / "check" / "tool.toml",
        "finish_order = 10",
        "finish_order = 35",
    )
    result = run_ws(workspace, "finish", session=None)
    assert result.ok, result.stderr
    assert _rows(result.stdout) == [(35, "check")]


def test_invalid_finish_order_declarations_fail_fast(workspace):
    manifest = workspace / "tools" / "check" / "tool.toml"
    original = manifest.read_text(encoding="utf-8")
    for old, new, fragment in (
        ("finish_order = 10", "finish_order = 0", "finish_order must be a positive integer"),
        ("finish_order = 10", "finish_order = true", "finish_order must be a positive integer"),
        ("finish_order = 10", "finish_order = -1", "finish_order must be a positive integer"),
    ):
        manifest.write_text(original.replace(old, new, 1), encoding="utf-8", newline="\n")
        result = run_ws(workspace, "finish", session=None)
        manifest.write_text(original, encoding="utf-8", newline="\n")
        assert result.returncode == 2, (old, new)
        assert result.stdout == ""
        assert fragment in result.stderr


def test_finish_command_rejects_required_params(workspace):
    _add_finish_tool(workspace, "finish-param")
    path = workspace / "tools" / "finish-param" / "tool.toml"
    _replace(
        path,
        "finish_order = 99\n",
        "finish_order = 99\n[[commands.params]]\n"
        'name = "target"\n'
        'kind = "value"\n'
        "required = true\n",
    )
    result = run_ws(workspace, "finish", session=None)
    assert result.returncode == 2
    assert "must not have required params" in result.stderr


def test_finish_command_must_not_require_a_session(workspace):
    _add_finish_tool(workspace, "finish-session", requires_session=True)
    result = run_ws(workspace, "finish", session=None)
    assert result.returncode == 2
    assert "finish_order command go must not require a session" in result.stderr


def test_finish_command_must_not_mutate(workspace):
    _replace(
        workspace / "tools" / "check" / "tool.toml",
        "mutates = false\nstartup_order = 30\nfinish_order = 10",
        "mutates = true\nstartup_order = 30\nfinish_order = 10",
    )
    result = run_ws(workspace, "finish", session=None)
    assert result.returncode == 2
    assert "finish_order command (root) must not mutate" in result.stderr


def test_finish_orders_are_unique_and_static(workspace):
    _add_finish_tool(workspace, "finish-duplicate")
    path = workspace / "tools" / "finish-duplicate" / "tool.toml"
    _replace(path, "finish_order = 99", "finish_order = 10")
    result = run_ws(workspace, "finish", session=None)
    assert result.returncode == 2
    assert "finish_order 10 is already used by" in result.stderr


def test_protocol_manifest_finish_order_is_reported(workspace):
    protocol = workspace / "tools" / "library" / "protocol.toml"
    text = protocol.read_text(encoding="utf-8")
    assert '[[commands]]\nname = "verify"' in text
    protocol.write_text(
        text.replace('[[commands]]\nname = "verify"', '[[commands]]\nname = "verify"\nfinish_order = 60', 1),
        encoding="utf-8",
        newline="\n",
    )
    result = run_ws(workspace, "check", session=None)
    assert result.returncode == 1
    assert "FINISH-1" in result.stdout
    assert "only allowed on tool.toml commands" in result.stdout


def test_finish_view_without_tool_steps_lists_no_steps(workspace):
    manifest = workspace / "tools" / "check" / "tool.toml"
    lines = [
        line
        for line in manifest.read_text(encoding="utf-8").splitlines()
        if not line.startswith("finish_order = ")
    ]
    manifest.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    result = run_ws(workspace, "finish", session=None)
    assert result.ok, result.stderr
    assert result.stdout == "finish — run these steps in ascending order\n"


def test_finish_tool_requires_owner_finish_section(workspace):
    readme = workspace / "tools" / "check" / "README.md"
    text = readme.read_text(encoding="utf-8")
    assert "## Finish" in text
    readme.write_text(text.replace("## Finish", "## Finish notes", 1), encoding="utf-8")
    result = run_ws(workspace, "check", session=None)
    assert result.returncode == 1
    assert "tools/check/README.md: FINISH-2" in result.stdout


def test_agents_finish_requires_the_finish_view(workspace):
    agents = workspace / "AGENTS.md"
    text = agents.read_text(encoding="utf-8")
    assert "python tools/tools.py finish" in text
    agents.write_text(
        text.replace("python tools/tools.py finish", "python tools/tools.py spec"),
        encoding="utf-8",
        newline="\n",
    )
    result = run_ws(workspace, "check", session=None)
    assert result.returncode == 1
    assert "ROUTE-5" in result.stdout
    assert "python tools/tools.py finish" in result.stdout


def test_agents_finish_requires_the_ascending_order(workspace):
    agents = workspace / "AGENTS.md"
    text = agents.read_text(encoding="utf-8")
    match = re.search(r"(?m)^## Finish[ \t]*$", text)
    assert match
    before, after = text[: match.end()], text[match.end() :]
    assert "ascending order" in after
    agents.write_text(
        before + after.replace("ascending order", "listed order", 1),
        encoding="utf-8",
        newline="\n",
    )
    result = run_ws(workspace, "check", session=None)
    assert result.returncode == 1
    assert "ROUTE-5" in result.stdout
    assert "ascending order" in result.stdout
