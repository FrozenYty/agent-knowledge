"""Root injection must not leave process-global state between workspaces or calls."""

from __future__ import annotations

import os
import re

from tests.support import copy_workspace, run_ws


def test_two_roots_do_not_share_data_or_configuration(tmp_path):
    first = copy_workspace(tmp_path / "first")
    second = copy_workspace(tmp_path / "second")

    created = run_ws(
        first,
        "library",
        "new",
        "--title",
        "First root entry",
        "--summary",
        "A claim owned by the first root.",
        "--topic",
        "isolation",
    )
    assert created.ok, created.stderr
    first_id = created.stdout.strip().splitlines()[-1]

    first_list = run_ws(first, "library", "list")
    second_list = run_ws(second, "library", "list")
    assert first_list.ok and second_list.ok
    assert first_id in first_list.stdout
    assert first_id not in second_list.stdout

    # Returning to the first root sees its own data, not the second root's empty state.
    assert run_ws(
        second,
        "library",
        "new",
        "--title",
        "Second root entry",
        "--summary",
        "A claim owned by the second root.",
        "--topic",
        "isolation",
    ).ok
    assert first_id in run_ws(first, "library", "list").stdout
    assert (first / "vault" / "library" / "entries" / f"{first_id}.md").is_file()
    assert not (second / "vault" / "library" / "entries" / f"{first_id}.md").exists()


def test_world_changes_are_visible_on_the_next_invocation(workspace):
    config = workspace / "config.toml"
    text = config.read_text(encoding="utf-8")
    host = re.search(r'(?m)^name = "([^"]+)"$', text)
    assert host is not None
    config.write_text(
        text.replace(f'name = "{host.group(1)}"', 'name = "fresh-world"', 1),
        encoding="utf-8",
    )
    help_result = run_ws(workspace, "--help")
    assert help_result.ok
    assert "host:    fresh-world" in help_result.stdout

    created = run_ws(
        workspace,
        "library",
        "new",
        "--title",
        "Visible next call",
        "--summary",
        "A claim created after the first call.",
        "--topic",
        "fresh-world",
    )
    assert created.ok, created.stderr
    record_id = created.stdout.strip().splitlines()[-1]
    assert record_id in run_ws(workspace, "library", "list").stdout

    (workspace / "VERSION").write_text("v9.8.7\n", encoding="utf-8")
    assert run_ws(workspace, "--version").stdout.strip() == "knowledge v9.8.7"


def test_cwd_and_environment_are_not_mutated(workspace):
    before_env = dict(os.environ)
    before_cwd = os.getcwd()

    result = run_ws(workspace, "--help", env={"KNOWLEDGE_TEST_SENTINEL": "1"})
    assert result.ok
    assert "KNOWLEDGE_TEST_SENTINEL" not in os.environ
    assert dict(os.environ) == before_env
    assert os.getcwd() == before_cwd
