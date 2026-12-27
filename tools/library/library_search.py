"""Read-only candidate search for the library's knowledge entries."""

from __future__ import annotations

import re
import sys
import unicodedata

sys.dont_write_bytecode = True
from pathlib import Path

import lib

STATE_FILTERS = ("live", "verified", "drafted", "retired", "all")
DEFAULT_STATE = "live"
DEFAULT_LIMIT = 5
MAX_MATCHES = 3
MAX_SNIPPET = 180

FIELD_WEIGHTS = {
    "id": 1000,
    "title": 40,
    "alias": 32,
    "topic": 24,
    "summary": 12,
    "heading": 10,
    "body": 4,
}
EXACT_FIELD_BONUS = {
    "id": 500,
    "title": 100,
    "alias": 80,
    "topic": 60,
    "summary": 0,
}
HEADING_RE = re.compile(r"^(#{2,3})[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$")
FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
WHITESPACE_RE = re.compile(r"\s+")


def _normalize(text: str) -> str:
    return unicodedata.normalize("NFKC", text).casefold()


def _strip_comments_line(line: str, in_comment: bool) -> tuple[str, bool]:
    """Blank HTML comments in one non-code line, preserving the line length."""
    pieces: list[str] = []
    index = 0
    while index < len(line):
        if in_comment:
            end = line.find("-->", index)
            if end < 0:
                pieces.append(" " * (len(line) - index))
                index = len(line)
            else:
                pieces.append(" " * (end + 3 - index))
                index = end + 3
                in_comment = False
        else:
            start = line.find("<!--", index)
            if start < 0:
                pieces.append(line[index:])
                break
            pieces.append(line[index:start])
            pieces.append("    ")
            index = start + 4
            in_comment = True
    return "".join(pieces), in_comment


def _fence_opening(line: str) -> tuple[str, int] | None:
    match = FENCE_OPEN_RE.match(line)
    if match is None:
        return None
    run = match.group(1)
    return run[0], len(run)


def _fence_closes(line: str, fence: tuple[str, int]) -> bool:
    char, length = fence
    stripped = line.lstrip(" ")
    if len(line) - len(stripped) > 3:
        return False
    return bool(re.fullmatch(re.escape(char) + "{" + str(length) + r",}[ \t]*", stripped))


def _body_start_line(path: Path) -> int:
    """Return the 1-based file line where the parsed body begins."""
    try:
        raw_lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError):
        return 1
    try:
        closing = raw_lines.index("---", 1)
    except ValueError:
        return 1
    raw_body = "\n".join(raw_lines[closing + 1 :])
    removed = len(raw_body) - len(raw_body.lstrip("\n"))
    leading_newlines = raw_body[:removed].count("\n")
    return closing + 1 + leading_newlines + 1


def _body_sections(body: str) -> list[tuple[int, str, str, bool]]:
    """Return (zero-based body line, section, visible line, is_heading) tuples."""
    lines = body.splitlines()
    result: list[tuple[int, str, str, bool]] = []
    h2 = ""
    h3 = ""
    fence: tuple[str, int] | None = None
    in_comment = False
    for index, raw in enumerate(lines):
        if fence is not None:
            if _fence_closes(raw, fence):
                fence = None
            result.append((index, h3 or h2, raw, False))
            continue
        line, in_comment = _strip_comments_line(raw, in_comment)
        opening = _fence_opening(line)
        if opening is not None:
            fence = opening
            result.append((index, h3 or h2, line, False))
            continue
        heading = HEADING_RE.match(line)
        if heading is not None:
            text = heading.group(2).strip()
            if heading.group(1) == "##":
                h2 = text
                h3 = ""
            else:
                h3 = text
            section = text
            result.append((index, section, line, True))
        else:
            section = h3 or h2
            result.append((index, section, line, False))
    return result


def _snippet(text: str, terms: list[str]) -> str:
    text = WHITESPACE_RE.sub(" ", text).strip()
    if len(text) <= MAX_SNIPPET:
        return text
    lowered = _normalize(text)
    positions = [lowered.find(_normalize(term)) for term in terms]
    positions = [position for position in positions if position >= 0]
    target = min(positions) if positions else 0
    # Normalisation may expand characters (ligatures, case folding such as ß);
    # map the normalised match position back to an offset in the original text.
    cursor = 0
    position = len(text)
    for index, character in enumerate(text):
        width = len(_normalize(character))
        if cursor + width > target:
            position = index
            break
        cursor += width
    start = max(0, position - 60)
    end = min(len(text), start + MAX_SNIPPET)
    if end - start < MAX_SNIPPET:
        start = max(0, end - MAX_SNIPPET)
    prefix = "…" if start > 0 else ""
    suffix = "…" if end < len(text) else ""
    return prefix + text[start:end].strip() + suffix


def _field_values(record: dict) -> dict[str, list[str]]:
    return {
        "title": [record["title"]],
        "alias": list(record.get("aliases") or []),
        "topic": list(record.get("topics") or []),
        "summary": [record["summary"]],
    }


def _match_records(record: dict, terms: list[str], any_term: bool) -> tuple[dict[str, set[str]], list[dict], int] | None:
    """Return per-term hit fields, match descriptors, and ranking score.

    A term hits a metadata field only when normalized; body/heading matches are found
    on the reader-visible body with HTML comments blanked. Code examples remain
    searchable because they are part of the chapter body; headings inside fenced code
    do not create sections.
    """
    normalized_terms = [(_normalize(term), term) for term in terms]
    hit_fields: dict[str, set[str]] = {term: set() for term in terms}
    matches: list[tuple[int, int, dict]] = []
    record_id_norm = _normalize(record["id"])

    if any(_normalize(term) == record_id_norm for term in terms):
        id_term = next(term for term in terms if _normalize(term) == record_id_norm)
        hit_fields[id_term].add("id")
        matches.append(
            (
                0,
                0,
                {
                    "section": "",
                    "line": 1,
                    "field": "id",
                    "snippet": _snippet(record["id"], [id_term]),
                    "why": ["id"],
                },
            )
        )

    for field, values in _field_values(record).items():
        for value in values:
            value_norm = _normalize(value)
            matched_terms = [term for term in terms if _normalize(term) in value_norm]
            if not matched_terms:
                continue
            for term in matched_terms:
                hit_fields[term].add(field)
            priority = {"title": 1, "alias": 2, "topic": 3, "summary": 4}[field]
            matches.append(
                (
                    priority,
                    0,
                    {
                        "section": "",
                        "line": 1,
                        "field": field,
                        "snippet": _snippet(value, matched_terms),
                        "why": [field],
                    },
                )
            )

    start_line = _body_start_line(record["path"])
    for index, section, line, is_heading in _body_sections(record["body"]):
        if not is_heading and line.startswith("# "):
            continue
        line_norm = _normalize(line)
        matched_terms = [term for term in terms if _normalize(term) in line_norm]
        if not matched_terms:
            continue
        field = "heading" if is_heading else "body"
        for term in matched_terms:
            hit_fields[term].add(field)
        matches.append(
            (
                5 if is_heading else 6,
                index,
                {
                    "section": section,
                    "line": start_line + index,
                    "field": field,
                    "snippet": _snippet(line, matched_terms),
                    "why": [field],
                },
            )
        )

    matched_sets = [hit_fields[term] for term in terms]
    if any_term:
        accepted = any(matched_sets)
    else:
        accepted = all(matched_sets)
    if not accepted:
        return None

    score = 0
    for term in terms:
        fields = hit_fields[term]
        if not fields:
            continue
        score += max(FIELD_WEIGHTS[field] for field in fields)
        term_norm = _normalize(term)
        if term_norm == record_id_norm:
            score += EXACT_FIELD_BONUS["id"]
        for field, values in _field_values(record).items():
            if any(term_norm == _normalize(value) for value in values):
                score += EXACT_FIELD_BONUS.get(field, 0)
    phrase = _normalize(" ".join(terms))
    if len(terms) > 1:
        if phrase == record_id_norm:
            score += EXACT_FIELD_BONUS["id"]
        for field, values in _field_values(record).items():
            if any(phrase == _normalize(value) for value in values):
                score += EXACT_FIELD_BONUS.get(field, 0)

    matches.sort(key=lambda item: (item[0], item[1]))
    unique: list[dict] = []
    seen: set[tuple[str, int, str]] = set()
    for _priority, _index, match in matches:
        key = (match["section"], match["line"], match["field"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(match)
    metadata = [match for match in unique if match["field"] not in {"heading", "body"}]
    content = [match for match in unique if match["field"] in {"heading", "body"}]
    if content:
        # A metadata hit locates the entry; the section hit locates the evidence.
        selected = metadata[:1] + content + metadata[1:]
        selected = selected[:MAX_MATCHES]
    else:
        selected = metadata[:MAX_MATCHES]
    why_fields = [
        field
        for field in ("id", "title", "alias", "topic", "summary", "heading", "body")
        if any(field in fields for fields in hit_fields.values())
    ]
    for match in selected:
        match["why"] = list(why_fields)
    return hit_fields, selected, score


def search(
    records: list[dict],
    terms: list[str],
    *,
    root: Path,
    state: str = DEFAULT_STATE,
    topic: str | None = None,
    limit: int = DEFAULT_LIMIT,
    any_term: bool = False,
) -> dict:
    """Search enriched records and return the JSON-ready result payload."""
    if state not in STATE_FILTERS:
        raise lib.UsageError("library search: --state must be live|verified|drafted|retired|all")
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise lib.UsageError("library search: --limit must be a positive integer")
    if not terms:
        raise lib.UsageError("library search: at least one search term is required")
    terms = list(dict.fromkeys(terms))

    wanted_states = {
        "live": {"verified", "drafted"},
        "verified": {"verified"},
        "drafted": {"drafted"},
        "retired": {"retired"},
        "all": {"verified", "drafted", "retired"},
    }[state]
    topic_filter = _normalize(topic) if topic else None

    ranked: list[tuple[int, int, str, dict, list[dict]]] = []
    for record in records:
        record_state = record.get("state", "drafted")
        if record_state not in wanted_states:
            continue
        if topic_filter is not None and topic_filter not in {
            _normalize(item) for item in record.get("topics", [])
        }:
            continue
        found = _match_records(record, terms, any_term)
        if found is None:
            continue
        _hits, matches, score = found
        state_rank = {"verified": 0, "drafted": 1, "retired": 2}.get(record_state, 3)
        ranked.append((-score, state_rank, record["id"], record, matches))

    ranked.sort(key=lambda item: (item[0], item[1], item[2]))
    results = []
    for _negative_score, _state_rank, _id, record, matches in ranked[:limit]:
        results.append(
            {
                "id": record["id"],
                "title": record["title"],
                "state": record.get("state", "drafted"),
                "path": record["path"].relative_to(root).as_posix(),
                "matches": matches,
            }
        )
    return {
        "terms": list(terms),
        "state": state,
        "count": len(results),
        "results": results,
    }


def render(payload: dict) -> str:
    """Render the human-readable search result list."""
    if payload["count"] == 0:
        return "library search: no matches"
    lines: list[str] = []
    for result in payload["results"]:
        lines.append(f"{result['id']}  [{result['state']}]  {result['title']}")
        for match in result["matches"]:
            where = f"§{match['section']}" if match["section"] else f"[{match['field']}]"
            lines.append(f"  {where} — {match['snippet']}  (line {match['line']})")
    return "\n".join(lines)
