from __future__ import annotations

import re
import shutil
from pathlib import Path

from tests.library_support import VERIFY_NOTE, chapter_body, set_body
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
    assert result.stdout == record_id + "\n"
    assert result.stderr == ""
    return record_id


def _verify(workspace: Path, record_id: str) -> None:
    result = run_ws(workspace, "library", "verify", record_id, "--note", VERIFY_NOTE)
    assert result.ok, result.stdout + result.stderr
    assert result.stdout == f"library: verified {record_id}\n"
    assert result.stderr == ""


def test_new_record_gets_a_knw_id_and_generated_catalog(workspace):
    record_id = _new(workspace, alias="RAG", topic="large-language-models")
    record = workspace / "vault" / "library" / "entries" / f"{record_id}.md"
    assert record.is_file()
    text = record.read_text(encoding="utf-8")
    assert f"id: {record_id}\n" in text
    assert "title: 检索增强生成（RAG）\n" in text
    assert 'topics: ["retrieval", "large-language-models"]' in text
    assert 'aliases: ["RAG"]' in text
    assert "# 检索增强生成（RAG）\n" in text

    catalog = workspace / "vault" / "library" / "catalog"
    contents = (catalog / "contents.md").read_text(encoding="utf-8")
    assert record_id in contents
    assert "[检索增强生成（RAG）](../entries/" + record_id + ".md)" in contents
    index = (catalog / "index.md").read_text(encoding="utf-8")
    assert "drafted: 1" in index
    assert "## Drafts" in index
    assert record_id in index
    assert "| ID | Title | Updated |" in index
    assert "## Verified\n- none yet" in index
    assert "## Topics\n- none yet" in index
    assert "| ID | Title |" not in contents  # contents keeps its summary list
    # Drafts are in the catalog, but not in the reader-facing topic/term views.
    assert not (catalog / "topics" / "retrieval.md").exists()
    terms_text = (catalog / "terms.md").read_text(encoding="utf-8")
    assert "**RAG**" not in terms_text
    assert "| Alias |" not in terms_text
    assert "- none yet" in terms_text
    assert run_ws(workspace, "check").ok


def test_catalog_tables_escape_pipes_in_draft_titles(workspace):
    record_id = _new(workspace, title="A | B")
    catalog = workspace / "vault" / "library" / "catalog"
    index = (catalog / "index.md").read_text(encoding="utf-8")
    row = next(line for line in index.splitlines() if record_id in line)
    assert "A \\| B" in row
    assert row.startswith(f"| `{record_id}` |")
    assert "| ID | Title | Updated |" in index


def test_catalog_link_titles_keep_backslashes_literal_before_pipes(workspace):
    record_id = _new(workspace, title="A \\| B")
    catalog = workspace / "vault" / "library" / "catalog"
    index = (catalog / "index.md").read_text(encoding="utf-8")
    row = next(line for line in index.splitlines() if record_id in line)
    assert "A " + "\\" * 3 + "| B" in row


def test_stale_or_orphan_generated_view_fails_check_and_index_repairs(workspace):
    record_id = _new(workspace)
    catalog = workspace / "vault" / "library" / "catalog"
    index = catalog / "index.md"
    index.write_text(index.read_text(encoding="utf-8") + "\n- stale\n", encoding="utf-8")
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 1
    assert "VIEW-2" in checked.stdout
    fixed = run_ws(workspace, "library", "index")
    assert fixed.ok, fixed.stderr
    assert run_ws(workspace, "library", "check").ok

    orphan = catalog / "topics" / "orphan.md"
    orphan.parent.mkdir(parents=True, exist_ok=True)
    orphan.write_text("# Orphan\n", encoding="utf-8")
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 1
    assert "VIEW-3" in checked.stdout
    assert run_ws(workspace, "library", "index").ok
    assert not orphan.exists()
    assert record_id in (catalog / "contents.md").read_text(encoding="utf-8")


def test_index_repairs_unexpected_non_markdown_catalog_content(workspace):
    _new(workspace)
    stray = workspace / "vault" / "library" / "catalog" / "notes.txt"
    stray.write_text("not generated\n", encoding="utf-8")
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 1
    assert "VIEW-4" in checked.stdout
    assert run_ws(workspace, "library", "index").ok
    assert not stray.exists()
    assert run_ws(workspace, "library", "check").ok


def test_record_contract_rejects_heading_drift_and_unknown_fields(workspace):
    record_id = _new(workspace)
    record = workspace / "vault" / "library" / "entries" / f"{record_id}.md"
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
    record = workspace / "vault" / "library" / "entries" / f"{record_id}.md"
    text = record.read_text(encoding="utf-8")
    old = "2020-01-01T00:00:00+00:00"
    text = re.sub(r"^updated_at: .*$", f"updated_at: {old}", text, count=1, flags=re.M)
    record.write_text(text, encoding="utf-8")
    touched = run_ws(workspace, "library", "touch", record_id)
    assert touched.ok, touched.stderr
    assert touched.stdout == f"library: touched {record_id}\n"
    assert touched.stderr == ""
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
    assert "drafted" in listed.stdout


def test_verify_requires_ready_chapter_then_marks_verified(workspace):
    record_id = _new(workspace, alias="RAG")
    blank = run_ws(workspace, "library", "verify", record_id, "--note", VERIFY_NOTE)
    assert blank.returncode == 1
    assert blank.stderr == ""
    blank_lines = blank.stdout.strip().splitlines()
    assert all(": CH-2 " in line for line in blank_lines[:-1])
    assert blank_lines[-1] == f"library verify: {len(blank_lines) - 1} readiness problem(s); state unchanged"
    assert not (workspace / "vault" / "library" / "journal" / "events.tsv").exists()

    # A draft with missing chapter structure is a note, not a red gate.
    draft_check = run_ws(workspace, "library", "check")
    assert draft_check.returncode == 0
    assert draft_check.stderr == ""
    draft_lines = draft_check.stdout.strip().splitlines()
    draft_notes = [line for line in draft_lines if line.startswith("note: ")]
    assert len(draft_notes) >= 2
    assert all(line.startswith("note: ") for line in draft_lines[:-1])
    assert draft_lines[-1] == f"library check: 0 problem(s), {len(draft_notes)} note(s)"
    assert run_ws(workspace, "check").ok

    set_body(workspace, record_id, chapter_body())
    _verify(workspace, record_id)
    verified = run_ws(workspace, "library", "check")
    assert verified.ok, verified.stdout
    assert verified.stderr == ""
    assert verified.stdout == "library check: 0 problem(s)\n"

    journal = (workspace / "vault" / "library" / "journal" / "events.tsv").read_text(encoding="utf-8")
    assert journal.startswith("id\tevent\tat\tdigest\tby\tnote\n")
    assert f"{record_id}\tverify\t" in journal
    updated = run_ws(workspace, "library", "list", "--state", "verified")
    assert updated.ok and record_id in updated.stdout

    catalog = workspace / "vault" / "library" / "catalog"
    contents = (catalog / "contents.md").read_text(encoding="utf-8")
    assert "[测试章](../entries/" + record_id + ".md)" in contents
    assert "testing" not in contents
    terms = (catalog / "terms.md").read_text(encoding="utf-8")
    assert "**RAG**" in terms
    assert record_id in terms
    assert "| Alias | Verified entries |" in terms
    index = (catalog / "index.md").read_text(encoding="utf-8")
    assert "| ID | Title | Verified |" in index
    assert record_id in index
    assert "| Topic | Verified entries |" in index
    topic = (catalog / "topics" / "retrieval.md").read_text(encoding="utf-8")
    assert "## Verified entries" in topic
    assert "- `" in topic  # the narrative topic view keeps its summary line, not a table
    assert "| ID |" not in topic
    assert (catalog / "topics" / "retrieval.md").exists()
    assert run_ws(workspace, "check").ok


def test_verified_drift_is_a_note_and_verify_self_transition_clears_it(workspace):
    record_id = _new(workspace)
    set_body(workspace, record_id, chapter_body())
    _verify(workspace, record_id)

    body = chapter_body().replace("为了验证一章能不能完整走通", "为了验证一个已经验证过的章节能不能继续修改")
    set_body(workspace, record_id, body)
    touched = run_ws(workspace, "library", "touch", record_id)
    assert touched.ok, touched.stderr
    checked = run_ws(workspace, "library", "check")
    assert checked.ok, checked.stdout
    assert "changed since verified" in checked.stdout
    assert checked.stdout.splitlines()[-1] == "library check: 0 problem(s), 1 note(s)"
    contents = (workspace / "vault" / "library" / "catalog" / "contents.md").read_text(encoding="utf-8")
    assert "changed since verified" in contents

    _verify(workspace, record_id)
    cleared = run_ws(workspace, "library", "check")
    assert cleared.ok, cleared.stdout
    assert cleared.stdout == "library check: 0 problem(s)\n"
    contents = (workspace / "vault" / "library" / "catalog" / "contents.md").read_text(encoding="utf-8")
    assert "changed since verified" not in contents
    journal = (workspace / "vault" / "library" / "journal" / "events.tsv").read_text(encoding="utf-8")
    assert journal.count(f"{record_id}\tverify\t") == 2


def test_revise_retire_restore_and_refusals(workspace):
    record_id = _new(workspace)
    set_body(workspace, record_id, chapter_body())
    _verify(workspace, record_id)

    revised = run_ws(workspace, "library", "revise", record_id, "--reason", "needs correction")
    assert revised.ok, revised.stderr
    assert revised.stdout == f"library: revised {record_id} -> drafted\n"
    assert revised.stderr == ""
    assert "drafted" in run_ws(workspace, "library", "list").stdout
    assert not (workspace / "vault" / "library" / "catalog" / "topics" / "retrieval.md").exists()
    assert "changed since verified" not in (workspace / "vault" / "library" / "catalog" / "contents.md").read_text(encoding="utf-8")

    _verify(workspace, record_id)
    retired = run_ws(workspace, "library", "retire", record_id, "--reason", "obsolete", "--note", "superseded by test")
    assert retired.ok, retired.stderr
    assert retired.stdout == f"library: retired {record_id} (obsolete)\n"
    assert retired.stderr == ""
    assert "retired" in run_ws(workspace, "library", "list").stdout
    assert "Retired" in (workspace / "vault" / "library" / "catalog" / "contents.md").read_text(encoding="utf-8")
    assert not (workspace / "vault" / "library" / "catalog" / "topics" / "retrieval.md").exists()
    verify_retired = run_ws(workspace, "library", "verify", record_id, "--note", VERIFY_NOTE)
    assert verify_retired.returncode == 3

    restored = run_ws(workspace, "library", "restore", record_id)
    assert restored.ok, restored.stderr
    assert restored.stdout == f"library: restored {record_id} -> drafted\n"
    assert restored.stderr == ""
    assert "drafted" in run_ws(workspace, "library", "list").stdout
    assert run_ws(workspace, "library", "check").ok
    assert run_ws(workspace, "library", "revise", record_id, "--reason", "not verified").returncode == 3
    assert run_ws(workspace, "library", "restore", record_id).returncode == 3

    _verify(workspace, record_id)
    first_retire = run_ws(workspace, "library", "retire", record_id, "--reason", "obsolete")
    assert first_retire.ok
    before = (workspace / "vault" / "library" / "journal" / "events.tsv").read_text(encoding="utf-8")
    again = run_ws(workspace, "library", "retire", record_id, "--reason", "duplicate")
    assert again.ok
    assert again.stdout == f"library: {record_id} is already retired; no event appended\n"
    assert again.stderr == ""
    # A repeated retire is a no-op: the matrix has no self-transition for retire.
    assert (workspace / "vault" / "library" / "journal" / "events.tsv").read_text(encoding="utf-8") == before
    assert run_ws(workspace, "check").ok


def test_verify_note_requires_review_fields_and_bad_transitions_refuse(workspace):
    record_id = _new(workspace)
    set_body(workspace, record_id, chapter_body())
    bad_note = run_ws(workspace, "library", "verify", record_id, "--note", "looks good")
    assert bad_note.returncode == 2
    assert "scope" in bad_note.stderr

    assert run_ws(workspace, "library", "revise", record_id, "--reason", "bad").returncode == 3
    assert run_ws(workspace, "library", "retire", record_id, "--reason", "not-a-reason").returncode == 2
    assert run_ws(workspace, "library", "retire", record_id, "--reason", "obsolete").ok
    assert run_ws(workspace, "library", "verify", record_id, "--note", VERIFY_NOTE).returncode == 3
    assert run_ws(workspace, "check").ok


def test_verified_record_with_broken_chapter_is_a_problem(workspace):
    record_id = _new(workspace)
    set_body(workspace, record_id, chapter_body())
    _verify(workspace, record_id)
    broken = chapter_body().replace("## 9. 来源与依据", "## 9. 来源")
    set_body(workspace, record_id, broken)
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 1
    assert "CH-2" in checked.stdout
    assert checked.stdout.splitlines()[-1] == "library check: 4 problem(s)"
    assert "note(s)" not in checked.stdout
    # The aggregate gate sees the verified record's structural failure too.
    assert run_ws(workspace, "check").returncode == 1


def test_missing_catalog_directory_is_reported_not_ignored(workspace):
    _new(workspace)
    shutil.rmtree(workspace / "vault" / "library" / "catalog")
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 1
    assert "VIEW-1" in checked.stdout


def test_direct_body_edit_shows_view_problem_before_drift_note(workspace):
    record_id = _new(workspace)
    set_body(workspace, record_id, chapter_body())
    _verify(workspace, record_id)
    set_body(workspace, record_id, chapter_body().replace("为了验证一章能不能完整走通", "为了验证目录刷新之前的状态"))
    before = run_ws(workspace, "library", "check")
    assert before.returncode == 1
    assert "VIEW-2" in before.stdout
    assert "changed since verified" not in before.stdout
    assert before.stdout.splitlines()[-1] == "library check: 2 problem(s)"
    assert run_ws(workspace, "library", "index").ok
    after = run_ws(workspace, "library", "check")
    assert after.returncode == 0
    assert "changed since verified" in after.stdout
    assert after.stdout.splitlines()[-1] == "library check: 0 problem(s), 1 note(s)"


def test_library_check_failure_summary_includes_note_count(workspace):
    draft_id = _new(workspace, title="草稿章")
    verified_id = _new(workspace, title="测试章")
    set_body(workspace, verified_id, chapter_body())
    _verify(workspace, verified_id)
    set_body(
        workspace,
        verified_id,
        chapter_body().replace("## 9. 来源与依据", "## 9. 来源"),
    )
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 1
    assert checked.stderr == ""
    lines = checked.stdout.strip().splitlines()
    first_note = next(index for index, line in enumerate(lines) if line.startswith("note: "))
    problems = lines[:first_note]
    notes = lines[first_note:-1]
    assert all(line.startswith("note: ") for line in notes)
    assert any(": CH-2 " in line for line in problems)
    assert any(": VIEW-2 " in line for line in problems)
    assert any(line.startswith(f"note: vault/library/entries/{draft_id}.md: CH-2 ") for line in notes)
    assert lines[-1] == f"library check: {len(problems)} problem(s), {len(notes)} note(s)"


def test_library_check_failure_without_notes_omits_note_count(workspace):
    entries = workspace / "vault" / "library" / "entries"
    entries.mkdir(parents=True, exist_ok=True)
    bad = entries / "KNW20261223T000000Z0000.md"
    bad.write_text("---\nid: KNW20261223T000000Z0000\n---\n\n# 坏记录\n", encoding="utf-8")
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 1
    assert checked.stderr == ""
    assert checked.stdout.splitlines() == [
        "vault/library/entries/KNW20261223T000000Z0000.md: LIB-3 missing required field title",
        "library check: 1 problem(s)",
    ]


def test_library_list_clean_rows_and_empty_line(workspace):
    empty = run_ws(workspace, "library", "list")
    assert empty.returncode == 0
    assert empty.stdout == "library: empty\n"
    assert empty.stderr == ""

    record_id = _new(workspace, title="列表章")
    listed = run_ws(workspace, "library", "list")
    assert listed.returncode == 0
    assert listed.stdout == f"{record_id}  drafted  列表章\n"
    assert listed.stderr == ""


def test_library_list_problems_print_findings_on_stdout_without_rows(workspace):
    record_id = _new(workspace, title="应隐藏的列表行")
    library = workspace / "vault" / "library"
    (library / "notes.txt").write_text("stray\n", encoding="utf-8")
    bad = library / "entries" / "KNW20261223T000000Z0000.md"
    bad.write_text("---\nid: KNW20261223T000000Z0000\n---\n\n# 坏记录\n", encoding="utf-8")
    expected = [
        "vault/library/notes.txt: LIB-1 stray file in the library root",
        "vault/library/entries/KNW20261223T000000Z0000.md: LIB-3 missing required field title",
        "library list: 2 problem(s); run `python tools/tools.py library check`",
    ]
    for extra in ((), ("--state", "drafted")):
        result = run_ws(workspace, "library", "list", *extra)
        assert result.returncode == 1
        assert result.stderr == ""
        assert result.stdout.splitlines() == expected
        assert record_id not in result.stdout
        assert "library: empty" not in result.stdout


def test_library_list_with_problems_never_prints_empty(workspace):
    entries = workspace / "vault" / "library" / "entries"
    entries.mkdir(parents=True, exist_ok=True)
    bad = entries / "KNW20261223T000000Z0000.md"
    bad.write_text("---\nid: KNW20261223T000000Z0000\n---\n\n# 坏记录\n", encoding="utf-8")
    result = run_ws(workspace, "library", "list")
    assert result.returncode == 1
    assert result.stderr == ""
    assert result.stdout == (
        "vault/library/entries/KNW20261223T000000Z0000.md: LIB-3 missing required field title\n"
        "library list: 1 problem(s); run `python tools/tools.py library check`\n"
    )
    assert "library: empty" not in result.stdout


def test_invalid_new_values_never_leave_broken_entries(workspace):
    attempts = [
        ["--title", "T", "--summary", "S", "--topic", "Bad Topic"],
        ["--title", "T", "--summary", "S", "--topic", "a", "--topic", "a"],
        ["--title", "T", "--summary", "S", "--topic", "a", "--alias", "X", "--alias", "X"],
        ["--title", "a\nb", "--summary", "S", "--topic", "a"],
    ]
    for args in attempts:
        result = run_ws(workspace, "library", "new", *args)
        assert result.returncode == 2, (args, result.stdout, result.stderr)
    entries = workspace / "vault" / "library" / "entries"
    assert not entries.exists() or list(entries.glob("*.md")) == []
    assert run_ws(workspace, "check").ok


def test_tabs_and_newlines_in_journal_options_are_rejected(workspace):
    record_id = _new(workspace)
    set_body(workspace, record_id, chapter_body())
    bad = run_ws(
        workspace,
        "library",
        "verify",
        record_id,
        "--note",
        "scope=new;\nverification=pass;\tcold=pass; findings=0; not_checked=none",
    )
    assert bad.returncode == 2
    assert "one line" in bad.stderr
    assert not (workspace / "vault" / "library" / "journal" / "events.tsv").exists()
    assert run_ws(workspace, "library", "retire", record_id, "--reason", "obsolete", "--note", "a\nb").returncode == 2
    assert run_ws(workspace, "library", "index").ok
    assert run_ws(workspace, "check").ok


def test_invalid_lifecycle_values_never_leave_a_journal_row(workspace):
    record_id = _new(workspace)
    set_body(workspace, record_id, chapter_body())
    _verify(workspace, record_id)
    bad_reason = run_ws(workspace, "library", "revise", record_id, "--reason", ";")
    assert bad_reason.returncode == 2
    assert not (workspace / "vault" / "library" / "journal" / "events.tsv").read_text(encoding="utf-8").endswith("reason=;\n")
    assert run_ws(workspace, "library", "check").ok

    # A line separator that splitlines() recognizes must not reach the TSV.
    weird_by = "agent\u2028rogue"
    bad_by = run_ws(workspace, "library", "verify", record_id, "--note", VERIFY_NOTE, "--by", weird_by)
    assert bad_by.returncode == 2
    journal = (workspace / "vault" / "library" / "journal" / "events.tsv").read_text(encoding="utf-8")
    assert journal.count(f"{record_id}\tverify\t") == 1
    assert run_ws(workspace, "library", "check").ok


def test_new_can_bootstrap_a_checkout_without_library_directory(workspace):
    shutil.rmtree(workspace / "vault" / "library")
    result = run_ws(
        workspace,
        "library",
        "new",
        "--title",
        "新章",
        "--summary",
        "从无到有。",
        "--topic",
        "bootstrap",
    )
    assert result.ok, result.stdout + result.stderr
    record_id = result.stdout.strip()
    assert (workspace / "vault" / "library" / "entries" / f"{record_id}.md").is_file()
    assert (workspace / "vault" / "library" / "catalog" / "index.md").is_file()
    assert run_ws(workspace, "library", "check").returncode == 0


def test_retired_body_and_reason_integrity(workspace):
    record_id = _new(workspace)
    set_body(workspace, record_id, chapter_body())
    _verify(workspace, record_id)
    assert run_ws(workspace, "library", "retire", record_id, "--reason", "obsolete").ok
    set_body(workspace, record_id, chapter_body().replace("为了验证一章能不能完整走通", "退役后又被修改了"))
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 1
    assert "JRN-3" in checked.stdout
    assert "retired chapter material" in checked.stdout
    assert run_ws(workspace, "library", "restore", record_id).ok
    assert run_ws(workspace, "library", "check").ok

    journal = workspace / "vault" / "library" / "journal" / "events.tsv"
    text = journal.read_text(encoding="utf-8")
    text = text.replace("reason=obsolete", "reason=not-a-code", 1)
    journal.write_text(text, encoding="utf-8")
    broken = run_ws(workspace, "library", "check")
    assert broken.returncode == 1
    assert "JRN-1" in broken.stdout


def test_non_utf8_entry_and_journal_are_problems_not_crashes(workspace):
    record_id = _new(workspace)
    record = workspace / "vault" / "library" / "entries" / f"{record_id}.md"
    record.write_bytes(b"\xff\xfe not utf-8")
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 1
    assert "LIB-3" in checked.stdout
    assert "internal error" not in checked.stderr

    record.write_text("# bad\n", encoding="utf-8")
    journal = workspace / "vault" / "library" / "journal" / "events.tsv"
    journal.parent.mkdir(parents=True, exist_ok=True)
    journal.write_bytes(b"\xff\xfe not utf-8")
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 1
    assert "JRN-1" in checked.stdout
    assert "internal error" not in checked.stderr


def test_malformed_embedded_ids_are_rejected(workspace):
    entries = workspace / "vault" / "library" / "entries"
    entries.mkdir(parents=True, exist_ok=True)
    for bad_id in ("KNW20261220T000000ZIIII", "KNW20261399T996161Z0ABC"):
        text = (
            f"---\nid: {bad_id}\ntitle: T\nsummary: S\ntopics: [\"a\"]\nupdated_at: 2026-12-20T00:00:00+08:00\n---\n\n# T\n"
        )
        (entries / f"{bad_id}.md").write_text(text, encoding="utf-8")
    checked = run_ws(workspace, "library", "check")
    assert checked.returncode == 1
    assert "LIB-3" in checked.stdout
