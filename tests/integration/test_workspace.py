from __future__ import annotations

from tests.support import run_ws


def test_empty_template_passes_the_gate(workspace):
    checked = run_ws(workspace, "check")
    assert checked.ok, checked.stdout + checked.stderr
    assert "check: 0 problem(s)" in checked.stdout


def test_the_knowledge_vault_is_a_dedicated_directory(workspace):
    assert (workspace / "vault" / "library").is_dir()
    assert not (workspace / "library").exists()
    assert not (workspace / "figures").exists()


def test_figure_package_bytes_are_not_line_ending_normalized(workspace):
    rules = (workspace / ".gitattributes").read_text(encoding="utf-8").splitlines()
    assert "vault/figures/** -text" in rules


def test_spec_exposes_tools_in_canonical_order(workspace):
    result = run_ws(workspace, "spec")
    assert result.ok, result.stderr
    import json

    tools = [tool["name"] for tool in json.loads(result.stdout)["tools"]]
    assert tools == ["host", "check", "figures", "library", "tmp", "update"]


def test_version_surfaces_share_the_v_prefixed_release_tag(workspace):
    import json

    version = (workspace / "VERSION").read_text(encoding="utf-8").strip()
    assert version.startswith("v")
    cli = run_ws(workspace, "--version")
    assert cli.ok, cli.stderr
    assert cli.stdout.strip() == f"knowledge {version}"
    spec = json.loads(run_ws(workspace, "spec").stdout)
    assert spec["version"] == version


def test_host_check_reports_no_failures(workspace):
    result = run_ws(workspace, "host", "check")
    assert result.ok, result.stdout + result.stderr
    assert "0 problem(s)" in result.stdout


def test_spec_and_help_expose_command_parameters(workspace):
    import json

    result = run_ws(workspace, "spec")
    assert result.ok, result.stderr
    commands = {
        (tool["name"], tuple(command["path"])): command
        for tool in json.loads(result.stdout)["tools"]
        for command in tool["commands"]
    }
    expected = {
        ("library", ("new",)): ["title", "summary", "topic", "alias"],
        ("library", ("touch",)): ["id"],
        ("library", ("verify",)): ["id", "note", "by"],
        ("library", ("revise",)): ["id", "reason", "by"],
        ("library", ("retire",)): ["id", "reason", "note", "by"],
        ("library", ("restore",)): ["id", "note", "by"],
        ("library", ("list",)): ["state"],
        ("library", ("search",)): ["terms", "state", "topic", "limit", "any", "json"],
        ("figures", ("new",)): ["id"],
        ("figures", ("build",)): ["id"],
        ("tmp", ("scratch", "new")): ["title", "what", "why", "discard-when"],
        ("tmp", ("scratch", "discard")): ["id"],
        ("tmp", ("cache", "clean")): ["key", "all"],
    }
    for key, names in expected.items():
        params = commands[key]["params"]
        assert [param["name"] for param in params] == names, key
        assert all(isinstance(param["required"], bool) for param in params)
        assert all(param["kind"] in ("flag", "value") for param in params)

    for args, names in (
        (("library", "new", "--help"), ("--title", "--summary", "--topic", "--alias")),
        (("library", "verify", "--help"), ("<id>", "--note", "--by")),
        (("library", "search", "--help"), ("<terms>", "--state", "--topic", "--limit", "--any", "--json")),
        (("figures", "build", "--help"), ("<id>",)),
        (("tmp", "scratch", "new", "--help"), ("--title", "--what", "--why", "--discard-when")),
        (("tmp", "cache", "clean", "--help"), ("<key>", "--all")),
    ):
        helped = run_ws(workspace, *args)
        assert helped.ok, helped.stderr
        for name in names:
            assert name in helped.stdout, (args, name)
