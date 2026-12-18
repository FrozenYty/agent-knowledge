from __future__ import annotations

import re
from pathlib import Path

from tests.support import run_ws

ID_RE = re.compile(r"^KNW\d{8}T\d{6}Z[0-9A-Z]{4}$")


def _new(workspace: Path, title: str = "检索增强生成（RAG）", **extra: str) -> str:
    args = [
        "library",
        "new",
        "--title",
        title,
        "--summary",
        "RAG 在生成前检索外部证据并放入上下文，使回答能利用训练中未见过的材料，并可追溯到具体来源。",
        "--topic",
        "retrieval",
    ]
    for key, value in extra.items():
        args.extend([f"--{key}", value])
    result = run_ws(workspace, *args)
    assert result.ok, result.stderr
    record_id = result.stdout.strip()
    assert ID_RE.fullmatch(record_id), record_id
    return record_id


def test_new_record_gets_a_knw_id_and_generated_catalog(workspace):
    record_id = _new(workspace, alias="RAG", topic="large-language-models")
    record = workspace / "library" / f"{record_id}.md"
    assert record.is_file()
    text = record.read_text(encoding="utf-8")
    assert f"id: {record_id}\n" in text
    assert "title: 检索增强生成（RAG）\n" in text
    assert 'topics: ["retrieval", "large-language-models"]' in text
    assert 'aliases: ["RAG"]' in text
    assert "# 检索增强生成（RAG）\n" in text

    catalog = workspace / "library" / "catalog"
    contents = (catalog / "contents.md").read_text(encoding="utf-8")
    assert record_id in contents
    assert "[检索增强生成（RAG）](../" + record_id + ".md)" in contents
    assert "retrieval" in (catalog / "index.md").read_text(encoding="utf-8")
    assert (catalog / "topics" / "retrieval.md").is_file()
    assert (catalog / "topics" / "large-language-models.md").is_file()
    assert "**RAG**" in (catalog / "terms.md").read_text(encoding="utf-8")
    assert run_ws(workspace, "check").ok


def test_stale_or_orphan_generated_view_fails_check_and_index_repairs(workspace):
    record_id = _new(workspace)
    catalog = workspace / "library" / "catalog"
    index = catalog / "index.md"
    index.write_text(index.read_text(encoding="utf-8") + "\n- stale\n", encoding="utf-8")
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 1
    assert "VIEW-2" in checked.stdout
    fixed = run_ws(workspace, "library", "index")
    assert fixed.ok, fixed.stderr
    assert run_ws(workspace, "library", "check").ok

    orphan = catalog / "topics" / "orphan.md"
    orphan.write_text("# Orphan\n", encoding="utf-8")
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 1
    assert "VIEW-3" in checked.stdout
    assert run_ws(workspace, "library", "index").ok
    assert not orphan.exists()
    assert record_id in (catalog / "contents.md").read_text(encoding="utf-8")


def test_record_contract_rejects_heading_drift_and_unknown_fields(workspace):
    record_id = _new(workspace)
    record = workspace / "library" / f"{record_id}.md"
    original = record.read_text(encoding="utf-8")
    record.write_text(original.replace("# 检索增强生成（RAG）", "# 另一个标题"), encoding="utf-8")
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 1
    assert "H1 must equal title" in checked.stdout

    record.write_text(original.replace("summary:", "question: 为什么 RAG 需要检索？\nsummary:", 1), encoding="utf-8")
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 1
    assert "unknown field" in checked.stdout
    record.write_text(original, encoding="utf-8")
    assert run_ws(workspace, "library", "check").ok


def test_touch_updates_updated_at_without_changing_id_or_identity(workspace):
    record_id = _new(workspace)
    record = workspace / "library" / f"{record_id}.md"
    text = record.read_text(encoding="utf-8")
    old = "2020-01-01T00:00:00+00:00"
    text = re.sub(r"^updated_at: .*$", f"updated_at: {old}", text, count=1, flags=re.M)
    record.write_text(text, encoding="utf-8")
    touched = run_ws(workspace, "library", "touch", record_id)
    assert touched.ok, touched.stderr
    new_text = record.read_text(encoding="utf-8")
    assert record_id in new_text
    timestamp = re.search(r"^updated_at: (.+)$", new_text, re.M)
    assert timestamp and timestamp.group(1) != old
    assert timestamp.group(1).endswith("+08:00") or timestamp.group(1).startswith("20")
    assert record.exists()
    assert run_ws(workspace, "check").ok


def test_new_allocates_distinct_ordered_ids_and_requires_core_options(workspace):
    first = _new(workspace, title="概念一")
    second = _new(workspace, title="概念二")
    assert first < second
    assert first != second
    missing = run_ws(workspace, "library", "new", "--title", "只有标题")
    assert missing.returncode == 2
    assert "required" in missing.stderr
    listed = run_ws(workspace, "library", "list")
    assert listed.ok
    assert first in listed.stdout and second in listed.stdout
