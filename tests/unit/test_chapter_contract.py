from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "library"))

import library_chapter  # noqa: E402
from tests.library_support import chapter_body  # noqa: E402


def test_chapter_contract_matches_the_skill_template():
    contract = library_chapter.load_contract()
    template = ROOT / ".agents" / "skills" / "text-workflow" / "references" / "chapter.md"
    source = template.read_text(encoding="utf-8")
    headings, labels = library_chapter.chapter_md_shape(source)
    assert headings == [library_chapter.section_heading(section) for section in contract["sections"]]
    expected_labels = list(contract["opener"]["labels"])
    assert [label for label in labels if label in expected_labels] == expected_labels
    # The skill template is prose guidance for authors; it is not a record.
    assert "<!-- fill:" not in source
    # Apart from its deliberate TODO prompts, the template is structurally complete.
    problems = library_chapter.readiness_problems(source, contract)
    assert all("TODO" in item for item in problems), problems


def test_valid_chapter_has_no_readiness_problem():
    contract = library_chapter.load_contract()
    assert library_chapter.readiness_problems(chapter_body(), contract) == []


def test_opener_labels_must_stay_in_order():
    contract = library_chapter.load_contract()
    swapped = chapter_body().replace(
        "**为什么学**：为了验证一章能不能完整走通。\n\n**学习目标**：能复述定义、完成一个练习并检查答案。",
        "**学习目标**：能复述定义、完成一个练习并检查答案。\n\n**为什么学**：为了验证一章能不能完整走通。",
    )
    problems = library_chapter.readiness_problems(swapped, contract)
    assert any("required order" in item for item in problems)


def test_missing_section_and_missing_answers_are_readiness_problems():
    contract = library_chapter.load_contract()
    body = chapter_body().replace("## 8. 术语与符号", "## 8. 术语")
    problems = library_chapter.readiness_problems(body, contract)
    assert any("missing required H2" in item for item in problems)
    assert any("unexpected H2" in item for item in problems)

    body = chapter_body().replace("**C2.** 函数名在调用括号之前。\n", "")
    problems = library_chapter.readiness_problems(body, contract)
    assert any("checkpoint(s) without answer: 2" in item for item in problems)


def test_section_one_needs_at_least_one_checkpoint():
    contract = library_chapter.load_contract()
    body = chapter_body().replace("**检查点 C1** 你会把重复部分叫什么？", "你会把重复部分叫什么？")
    problems = library_chapter.readiness_problems(body, contract)
    assert any("section 1 needs at least one checkpoint" in item for item in problems)


def test_placeholders_and_image_captions_are_checked():
    contract = library_chapter.load_contract()
    body = chapter_body().replace("一个具体问题：", "TODO 一个具体问题：")
    problems = library_chapter.readiness_problems(body, contract)
    assert any("placeholder 'TODO'" in item for item in problems)

    body = chapter_body().replace(
        "一个具体问题：",
        "![示意图](missing.png)\n一个具体问题：",
    )
    record_path = ROOT / "vault" / "library" / "entries" / "KNW20261220T000000Z0001.md"
    problems = library_chapter.readiness_problems(body, contract, record_path)
    assert any("image target is missing" in item for item in problems)
    assert any("italic caption" in item for item in problems)


def test_local_links_must_stay_inside_the_vault():
    contract = library_chapter.load_contract()
    record_path = ROOT / "vault" / "library" / "entries" / "KNW20261220T000000Z0001.md"
    body = chapter_body().replace(
        "边界与下一步：本章不讨论参数传递的细节。",
        "外部说明见 [docs](../../../docs/README.md)。边界与下一步：本章不讨论参数传递的细节。",
    )
    problems = library_chapter.readiness_problems(body, contract, record_path)
    assert any("escapes the vault" in item for item in problems), problems


def test_reference_and_html_links_must_stay_inside_the_vault():
    contract = library_chapter.load_contract()
    record_path = ROOT / "vault" / "library" / "entries" / "KNW20261220T000000Z0001.md"
    for addition in (
        "\n\n[external][docs]\n\n[docs]: ../../../docs/README.md\n",
        "\n\n[external][docs]\n\n> [docs]: ../../../docs/README.md\n",
        '\n\n<a href="../../../docs/README.md">docs</a>\n',
    ):
        body = chapter_body().replace("## 5. 本章小结", "## 5. 本章小结" + addition)
        problems = library_chapter.readiness_problems(body, contract, record_path)
        assert any("escapes the vault" in item for item in problems), problems


def test_fenced_and_inline_code_do_not_trigger_markers_placeholders_or_images():
    contract = library_chapter.load_contract()
    body = chapter_body()
    body = body.replace(
        "**C1.** 复用/函数。",
        "**C1.** 复用/函数。\n\n```python\n**检查点 C9**\nTODO = 1\n1. print('not an exercise')\n2. print('also not an exercise')\n```",
    )
    body = body.replace(
        "## 5. 本章小结",
        "## 5. 本章小结\n\nInline code `![alt](missing.png)` and `**检查点 C8**` are prose about syntax, not markers.\n",
    )
    assert library_chapter.readiness_problems(body, contract) == []
