from __future__ import annotations

from tests.support import run_ws


def test_empty_template_passes_the_gate(workspace):
    checked = run_ws(workspace, "check")
    assert checked.ok, checked.stdout + checked.stderr
    assert "check: 0 problem(s)" in checked.stdout


def test_spec_exposes_tools_in_canonical_order(workspace):
    result = run_ws(workspace, "spec")
    assert result.ok, result.stderr
    import json

    tools = [tool["name"] for tool in json.loads(result.stdout)["tools"]]
    assert tools == ["host", "check", "figures", "library", "tmp", "update"]


def test_host_check_reports_no_failures(workspace):
    result = run_ws(workspace, "host", "check")
    assert result.ok, result.stdout + result.stderr
    assert "0 problem(s)" in result.stdout
