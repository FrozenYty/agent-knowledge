from __future__ import annotations

from tests.support import run_ws


def test_scratch_new_list_check_and_discard(workspace):
    created = run_ws(workspace, "tmp", "scratch", "new", "--title", "Research notes", "--note", "Keep this short.")
    assert created.ok, created.stderr
    entry_id = created.stdout.strip()
    assert entry_id.startswith("SCR")
    note = workspace / "tmp" / "scratch" / entry_id / "NOTE.md"
    assert note.read_text(encoding="utf-8").startswith("# Research notes")
    assert run_ws(workspace, "tmp", "check").ok
    assert entry_id in run_ws(workspace, "tmp", "list").stdout
    assert run_ws(workspace, "tmp", "index").ok
    assert entry_id in (workspace / "tmp" / "index.md").read_text(encoding="utf-8")
    discarded = run_ws(workspace, "tmp", "scratch", "discard", entry_id)
    assert discarded.ok, discarded.stderr
    assert not note.exists()
    assert run_ws(workspace, "tmp", "check").ok


def test_cache_clean_removes_only_the_named_cache(workspace):
    cache = workspace / "tmp" / "cache"
    (cache / "host").mkdir(parents=True)
    (cache / "update").mkdir(parents=True)
    (cache / "host" / "probe.txt").write_text("x", encoding="utf-8")
    (cache / "update" / "thing.txt").write_text("y", encoding="utf-8")
    assert run_ws(workspace, "tmp", "cache", "clean", "host").ok
    assert not (cache / "host").exists()
    assert (cache / "update" / "thing.txt").exists()
    assert run_ws(workspace, "tmp", "cache", "clean", "--all").ok
    assert not (cache / "update").exists()
    assert cache.exists()


def test_tmp_check_reports_stray_entries(workspace):
    stray = workspace / "tmp" / "stray.txt"
    stray.parent.mkdir(parents=True, exist_ok=True)
    stray.write_text("x", encoding="utf-8")
    checked = run_ws(workspace, "tmp", "check")
    assert checked.returncode == 1
    assert "TEMP-1" in checked.stdout
