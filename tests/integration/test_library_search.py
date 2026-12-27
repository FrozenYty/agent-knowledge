from __future__ import annotations

import json
import re
from pathlib import Path

from tests.library_support import VERIFY_NOTE, chapter_body, set_body
from tests.support import run_ws

ID_RE = re.compile(r"^KNW\d{8}T\d{6}Z[0-9A-Z]{4}$")


def _new(workspace: Path, title: str, summary: str, topic: str, aliases: tuple[str, ...] = ()) -> str:
    args = ["library", "new", "--title", title, "--summary", summary, "--topic", topic]
    for alias in aliases:
        args += ["--alias", alias]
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


def _search(workspace: Path, *args: str):
    return run_ws(workspace, "library", "search", *args)


def test_search_finds_metadata_heading_and_body_with_locations(workspace):
    verified = _new(
        workspace,
        "缓存一致性",
        "解释多核 CPU 的缓存一致性协议。",
        "computer-architecture",
        aliases=("cache coherence", "MESI"),
    )
    set_body(workspace, verified, chapter_body("缓存一致性"))
    _verify(workspace, verified)

    draft = _new(
        workspace,
        "虚拟内存",
        "页表把虚拟地址翻译成物理地址。",
        "operating-systems",
        aliases=("paging", "分页"),
    )
    draft_body = """# 虚拟内存

## 2. 核心内容

### 2.2 页表

页表把虚拟地址翻译成物理地址；页表项保存映射与权限。

### 2.3 地址翻译

地址翻译先查 TLB，再查页表。
"""
    set_body(workspace, draft, draft_body)
    entry = workspace / "vault" / "library" / "entries" / f"{draft}.md"
    entry_lines = entry.read_text(encoding="utf-8").splitlines()
    heading_line = next(i for i, line in enumerate(entry_lines, 1) if line == "### 2.2 页表")
    body_line = next(i for i, line in enumerate(entry_lines, 1) if "页表项保存" in line)

    # Exact KNW ID lookup.
    exact = _search(workspace, draft, "--json")
    assert exact.ok, exact.stderr
    assert json.loads(exact.stdout)["results"][0]["id"] == draft

    # Title, alias and topic each find the intended entry.
    for query, expected in (
        ("虚拟内存", draft),
        ("paging", draft),
        ("分页", draft),
        ("operating-systems", draft),
        ("cache coherence", verified),
    ):
        result = _search(workspace, query, "--json")
        assert result.ok, result.stderr
        ids = [item["id"] for item in json.loads(result.stdout)["results"]]
        assert expected in ids, (query, ids)

    # Heading hit carries the heading's section and real file line.
    heading = _search(workspace, "页表", "--state", "drafted", "--json")
    assert heading.ok, heading.stderr
    payload = json.loads(heading.stdout)
    draft_payload = next(item for item in payload["results"] if item["id"] == draft)
    heading_match = next(m for m in draft_payload["matches"] if m["field"] == "heading")
    assert heading_match["section"] == "2.2 页表"
    assert heading_match["line"] == heading_line
    assert heading_match["field"] == "heading"
    assert "heading" in heading_match["why"]

    # Body hit under the same heading reports the exact body line.
    body = _search(workspace, "权限", "--state", "drafted", "--json")
    assert body.ok, body.stderr
    draft_payload = next(item for item in json.loads(body.stdout)["results"] if item["id"] == draft)
    body_match = next(m for m in draft_payload["matches"] if m["field"] == "body")
    assert body_match["line"] == body_line
    assert "页表项保存映射与权限" in body_match["snippet"]

    # Metadata match has no section and does not expose full body text.
    title = _search(workspace, "虚拟内存", "--state", "drafted", "--json")
    assert title.ok, title.stderr
    draft_payload = json.loads(title.stdout)["results"][0]
    title_match = next(m for m in draft_payload["matches"] if m["field"] == "title")
    assert title_match["section"] == ""
    assert title_match["line"] == 1
    assert "full body" not in json.dumps(draft_payload, ensure_ascii=False)


def test_search_state_filters_and_verified_ordering(workspace):
    verified = _new(workspace, "状态验证章", "状态检索样本。", "search-state")
    set_body(workspace, verified, chapter_body("状态验证章"))
    _verify(workspace, verified)

    draft = _new(workspace, "状态草稿章", "状态检索样本。", "search-state")
    retired = _new(workspace, "状态旧档章", "状态检索样本。", "search-state")
    assert run_ws(workspace, "library", "retire", retired, "--reason", "obsolete").ok

    default = _search(workspace, "search-state", "--json")
    assert default.ok, default.stderr
    default_payload = json.loads(default.stdout)
    assert default_payload["state"] == "live"
    assert [item["state"] for item in default_payload["results"]] == ["verified", "drafted"]
    assert {item["id"] for item in default_payload["results"]} == {verified, draft}

    for state, expected in (
        ("verified", {verified}),
        ("drafted", {draft}),
        ("retired", {retired}),
        ("all", {verified, draft, retired}),
    ):
        result = _search(workspace, "search-state", "--state", state, "--json")
        assert result.ok, result.stderr
        payload = json.loads(result.stdout)
        assert payload["state"] == state
        assert {item["id"] for item in payload["results"]} == expected

    # Verified is first when relevance ties; a topic filter still applies.
    filtered = _search(workspace, "状态", "--topic", "search-state", "--json")
    assert filtered.ok, filtered.stderr
    ids = [item["id"] for item in json.loads(filtered.stdout)["results"]]
    assert ids[:1] == [verified]


def test_search_and_any_limit_and_no_matches(workspace):
    first = _new(workspace, "缓存章", "缓存检索样本。", "search-any")
    set_body(workspace, first, "# 缓存章\n\n## 2. 核心内容\n\n缓存出现在这里。\n")
    second = _new(workspace, "页表章", "页表检索样本。", "search-any-other")
    set_body(workspace, second, "# 页表章\n\n## 2. 核心内容\n\n页表出现在这里。\n")

    # AND: neither entry has both terms.
    default = _search(workspace, "缓存", "页表", "--json")
    assert default.ok, default.stderr
    assert json.loads(default.stdout)["count"] == 0

    # --any returns both; --limit bounds the returned entries.
    either = _search(workspace, "缓存", "页表", "--any", "--json")
    assert either.ok, either.stderr
    payload = json.loads(either.stdout)
    assert payload["count"] == 2
    assert {item["id"] for item in payload["results"]} == {first, second}
    limited = _search(workspace, "缓存", "页表", "--any", "--limit", "1", "--json")
    assert limited.ok, limited.stderr
    assert json.loads(limited.stdout)["count"] == 1
    only_first = _search(workspace, "缓存", "页表", "--any", "--topic", "search-any", "--json")
    assert only_first.ok, only_first.stderr
    assert [item["id"] for item in json.loads(only_first.stdout)["results"]] == [first]
    only_second = _search(workspace, "缓存", "页表", "--any", "--topic", "search-any-other", "--json")
    assert only_second.ok, only_second.stderr
    assert [item["id"] for item in json.loads(only_second.stdout)["results"]] == [second]
    unknown_topic = _search(workspace, "缓存", "--topic", "search-any-oth", "--json")
    assert unknown_topic.ok, unknown_topic.stderr
    assert json.loads(unknown_topic.stdout)["count"] == 0

    # Human hits keep the structured result view rather than an event line.
    human = _search(workspace, "缓存")
    assert human.ok, human.stderr
    assert human.stderr == ""
    human_lines = human.stdout.splitlines()
    assert human_lines[0] == f"{first}  [drafted]  缓存章"
    assert "  §2. 核心内容 — 缓存出现在这里。  (line " in human.stdout

    # No matches is a successful empty result, not an error.
    empty = _search(workspace, "不存在的检索词")
    assert empty.returncode == 0
    assert empty.stderr == ""
    assert empty.stdout == "library search: no matches\n"
    empty_json = _search(workspace, "不存在的检索词", "--json")
    assert empty_json.returncode == 0
    assert empty_json.stderr == ""
    assert json.loads(empty_json.stdout) == {"terms": ["不存在的检索词"], "state": "live", "count": 0, "results": []}


def test_search_exact_summary_and_cross_field_terms_do_not_crash(workspace):
    summary_id = _new(workspace, "Summaryprobe", "needle-summary", "search-summary")
    set_body(workspace, summary_id, "# Summaryprobe\n\n正文里没有目标词。\n")
    for query in ("needle-summary", "NEEDLE-SUMMARY"):
        result = _search(workspace, query, "--json")
        assert result.ok, result.stderr
        payload = json.loads(result.stdout)
        assert payload["count"] == 1
        match = payload["results"][0]["matches"][0]
        assert match["field"] == "summary"
        assert "summary" in match["why"]

    phrase_id = _new(workspace, "缓存摘要", "cache coherence", "search-summary")
    set_body(workspace, phrase_id, "# 缓存摘要\n\n正文不包含英文短语。\n")
    phrase = _search(workspace, "cache", "coherence", "--json")
    assert phrase.ok, phrase.stderr
    payload = json.loads(phrase.stdout)
    assert {item["id"] for item in payload["results"]} >= {phrase_id}
    match = next(item for item in payload["results"] if item["id"] == phrase_id)["matches"][0]
    assert match["field"] == "summary"

    cross_id = _new(workspace, "Alpha", "one", "search-summary")
    set_body(workspace, cross_id, "# Alpha\n\n正文没有目标词。\n")
    cross = _search(workspace, "alpha", "one", "--json")
    assert cross.ok, cross.stderr
    payload = json.loads(cross.stdout)
    assert any(item["id"] == cross_id for item in payload["results"])


def test_search_is_read_only(workspace):
    record_id = _new(workspace, "只读检索章", "只读查询样本。", "search-readonly", aliases=("read only",))
    set_body(workspace, record_id, "# 只读检索章\n\n## 2. 核心内容\n\n只读查询正文。\n")
    before = {
        path.relative_to(workspace).as_posix(): path.read_bytes()
        for path in workspace.rglob("*")
        if path.is_file()
    }
    assert _search(workspace, "只读查询", "--json").ok
    assert _search(workspace, "read only", "--state", "verified").ok
    after = {
        path.relative_to(workspace).as_posix(): path.read_bytes()
        for path in workspace.rglob("*")
        if path.is_file()
    }
    assert after == before


def test_search_ignores_html_comments_but_keeps_code_and_heading_scopes(workspace):
    record_id = _new(workspace, "边界检索章", "注释与代码的边界。", "search-boundary")
    body = """# 边界检索章

## 2. 核心内容

<!-- 注释里的唯一词 -->
### 2.1 代码与章节

```python
## 假标题
code_only_term = "代码里的词"
```

正文里的唯一正文词。
"""
    set_body(workspace, record_id, body)

    # An HTML comment is not reader-visible and does not match.
    commented = _search(workspace, "注释里的唯一词", "--json")
    assert commented.ok, commented.stderr
    assert json.loads(commented.stdout)["count"] == 0

    # Code examples are still part of the chapter body, but a heading inside code
    # does not become the section for those lines.
    code = _search(workspace, "代码里的词", "--json")
    assert code.ok, code.stderr
    payload = json.loads(code.stdout)
    assert payload["count"] == 1
    match = payload["results"][0]["matches"][0]
    assert match["field"] == "body"
    assert match["section"] == "2.1 代码与章节"

    fake_heading = _search(workspace, "假标题", "--json")
    assert fake_heading.ok, fake_heading.stderr
    match = json.loads(fake_heading.stdout)["results"][0]["matches"][0]
    assert match["field"] == "body"
    assert match["section"] == "2.1 代码与章节"


def test_fences_comments_and_csharp_headings(workspace):
    record_id = _new(workspace, "围栏测试章", "围栏、注释和 C# 标题。", "search-fences")
    body = """# 围栏测试章

## 2. 核心内容

```html
<!-- code_comment_hidden -->
<p>code_visible_term</p>
```

```python
marker = "<!--"
inside_after_unclosed = "kept"
```

````markdown
```python
## nested_fake_heading
```
````

## 3. C#

### 3.1 F#

after_csharp
"""
    set_body(workspace, record_id, body)

    # Comment syntax inside fenced code is code, not an HTML comment.
    in_code = _search(workspace, "code_comment_hidden", "--json")
    assert in_code.ok, in_code.stderr
    payload = json.loads(in_code.stdout)
    assert payload["count"] == 1
    assert payload["results"][0]["matches"][0]["section"] == "2. 核心内容"
    assert "code_comment_hidden" in payload["results"][0]["matches"][0]["snippet"]

    # An unclosed marker in code does not hide the rest of the chapter.
    after_unclosed = _search(workspace, "inside_after_unclosed", "--json")
    assert after_unclosed.ok, after_unclosed.stderr
    assert json.loads(after_unclosed.stdout)["count"] == 1

    # A four-backtick fence keeps its nested triple fence and fake heading as code.
    nested = _search(workspace, "nested_fake_heading", "--json")
    assert nested.ok, nested.stderr
    match = json.loads(nested.stdout)["results"][0]["matches"][0]
    assert match["field"] == "body"
    assert match["section"] == "2. 核心内容"

    # A trailing '#' belongs to C#/F# headings, not a closing sequence.
    csharp = _search(workspace, "C#", "--json")
    assert csharp.ok, csharp.stderr
    csharp_payload = json.loads(csharp.stdout)
    assert csharp_payload["count"] == 1
    heading = next(m for m in csharp_payload["results"][0]["matches"] if m["field"] == "heading")
    assert heading["section"] == "3. C#"
    fsharp = _search(workspace, "F#", "--json")
    assert fsharp.ok, fsharp.stderr
    match = next(m for m in json.loads(fsharp.stdout)["results"][0]["matches"] if m["field"] == "heading")
    assert match["section"] == "3.1 F#"


def test_search_usage_errors(workspace):
    assert _search(workspace).returncode == 2
    for args in (
        ("--state", "bogus", "x"),
        ("--limit", "0", "x"),
        ("--limit", "nope", "x"),
        ("--limit", "+2", "x"),
        ("--topic", "x"),
        ("--unknown", "x"),
        ("x", "--state"),
        ("x", "--topic"),
        ("x", "--limit"),
        ("x", "--topic", "--json"),
        ("x", "--state", "verified", "--state", "drafted"),
        ("x", "--topic", "a", "--topic", "b"),
        ("x", "--limit", "1", "--limit", "2"),
        ("x", "--any", "--any"),
    ):
        result = _search(workspace, *args)
        assert result.returncode == 2, (args, result.returncode, result.stderr)

    # -- ends option parsing, so a literal flag-like term can be searched.
    record_id = _new(workspace, "选项字面量章", "搜索字面量。", "search-options")
    set_body(workspace, record_id, "# 选项字面量章\n\n正文包含 --longflag 这个字面量。\n")
    literal = _search(workspace, "--json", "--", "--longflag")
    assert literal.ok, literal.stderr
    assert json.loads(literal.stdout)["count"] == 1


def test_search_snippet_keeps_the_matched_term_after_nfkc_expansion(workspace):
    record_id = _new(workspace, "Unicode 片段章", "Unicode 片段。", "search-unicode")
    body = "# Unicode 片段章\n\n## 2. 核心内容\n\n" + ("ﬁ" * 100) + " needle_after_ligature " + ("x" * 300) + "<tail_marker>\n"
    set_body(workspace, record_id, body)
    result = _search(workspace, "needle_after_ligature", "--json")
    assert result.ok, result.stderr
    payload = json.loads(result.stdout)
    match = payload["results"][0]["matches"][0]
    assert "needle_after_ligature" in match["snippet"]
    assert "tail_marker" not in match["snippet"]


def test_search_default_limit_is_five_and_count_is_returned_entries(workspace):
    for index in range(6):
        record_id = _new(workspace, f"配额章 {index}", f"配额样本 {index}。", "search-limit")
        set_body(workspace, record_id, f"# 配额章 {index}\n\n正文配额检索。\n")
    default = _search(workspace, "search-limit", "--json")
    assert default.ok, default.stderr
    assert json.loads(default.stdout)["count"] == 5
    larger = _search(workspace, "search-limit", "--limit", "10", "--json")
    assert larger.ok, larger.stderr
    payload = json.loads(larger.stdout)
    assert payload["count"] == 6
    assert len(payload["results"]) == 6


def test_search_empty_library(workspace):
    result = _search(workspace, "anything")
    assert result.returncode == 0
    assert result.stderr == ""
    assert result.stdout == "library search: no matches\n"
    payload = _search(workspace, "anything", "--json")
    assert payload.returncode == 0
    assert payload.stderr == ""
    assert json.loads(payload.stdout)["count"] == 0


def test_search_reports_library_problems_as_findings_on_stdout(workspace):
    record_id = _new(workspace, "正常章", "正常检索样本。", "search-malformed")
    library = workspace / "vault" / "library"
    (library / "notes.txt").write_text("stray\n", encoding="utf-8")
    bad = library / "entries" / "KNW20261223T000000Z0000.md"
    bad.write_text("---\nid: KNW20261223T000000Z0000\n---\n\n# 坏记录\n", encoding="utf-8")
    expected = [
        "vault/library/notes.txt: LIB-1 stray file in the library root",
        "vault/library/entries/KNW20261223T000000Z0000.md: LIB-3 missing required field title",
        "library search: 2 problem(s); run `python tools/tools.py library check`",
    ]
    for extra in ((), ("--json",)):
        result = _search(workspace, "正常章", *extra)
        assert result.returncode == 1
        assert result.stderr == ""
        assert result.stdout.splitlines() == expected
        assert record_id not in result.stdout
        assert "no matches" not in result.stdout
