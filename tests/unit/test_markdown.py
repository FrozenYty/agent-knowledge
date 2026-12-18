import pytest

from tools import lib


def test_folded_block_description():
    text = """---
name: test-skill
description: >-
  First line.
  Second line.
---

# Test
"""
    fields, body = lib.parse_markdown(text)
    assert fields["description"] == "First line. Second line."
    assert body.startswith("# Test")


def test_literal_block_description():
    text = """---
name: test-skill
description: |
  First line.
  Second line.
---

# Test
"""
    fields, _ = lib.parse_markdown(text)
    assert fields["description"] == "First line.\nSecond line.\n"


def test_single_quoted_description():
    text = """---
name: test-skill
description: 'A description: with a colon.'
---

# Test
"""
    fields, _ = lib.parse_markdown(text)
    assert fields["description"] == "A description: with a colon."


def test_missing_frontmatter_is_rejected():
    with pytest.raises(lib.UsageError, match="must start with"):
        lib.parse_markdown("# no frontmatter\n")


def test_missing_closing_marker_is_rejected():
    with pytest.raises(lib.UsageError, match="no closing"):
        lib.parse_markdown("---\nname: x\n")


def test_non_field_line_is_rejected():
    with pytest.raises(lib.UsageError, match="not a field"):
        lib.parse_markdown("---\nname: x\nnot a field\n---\n")


def test_null_and_empty_values_become_none():
    fields, _ = lib.parse_markdown("---\nparent:\nparallel: ~\nclear: null\n---\n")
    assert fields == {"parent": None, "parallel": None, "clear": None}


def test_render_markdown_round_trips():
    text = lib.render_markdown({"name": "x", "description": "d"}, "# Body\n")
    fields, body = lib.parse_markdown(text)
    assert fields == {"name": "x", "description": "d"}
    assert body == "# Body"


def test_inline_lists_round_trip_as_string_arrays():
    fields = {"topics": ["large-language-models", "retrieval"], "aliases": ["RAG", "检索增强生成"]}
    text = lib.render_markdown({"title": "检索增强生成", **fields}, "# 检索增强生成\n")
    parsed, _body = lib.parse_markdown(text)
    assert parsed == {"title": "检索增强生成", **fields}


def test_render_quotes_values_with_yaml_significant_text():
    fields = {"title": "A title: with colon", "summary": "leading space"}
    fields["summary"] = " # not a comment"
    text = lib.render_markdown(fields, "# A title: with colon\n")
    parsed, _body = lib.parse_markdown(text)
    assert parsed == fields


def test_malformed_inline_list_is_rejected():
    with pytest.raises(lib.UsageError, match="malformed inline list"):
        lib.parse_markdown("---\ntopics: [a, b\n---\n")
