"""The library tool: knowledge records and their generated catalog views."""

from __future__ import annotations

import re
import sys
sys.dont_write_bytecode = True
from datetime import datetime
from pathlib import Path

import lib

LIBRARY = lib.ROOT / "library"
CATALOG = LIBRARY / "catalog"
LOCK = lib.ROOT / "tmp" / "cache" / "library" / "library.lock"
TOPIC_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REQUIRED = ("id", "title", "summary", "topics", "updated_at")
ALLOWED = set(REQUIRED) | {"aliases"}


def _prefix(ctx) -> str:
    return lib.tool_prefix(ctx.config, "library")


def _problem(where: str, code: str, message: str) -> str:
    return f"{where}: {code} {message}"


def _text(value: object, field: str, where: str, *, nonempty: bool = True) -> str:
    if not isinstance(value, str):
        raise lib.UsageError(f"{where}: {field} must be text")
    if nonempty and not value.strip():
        raise lib.UsageError(f"{where}: {field} must not be empty")
    return value.strip() if nonempty else value


def _list_value(value: object, field: str, where: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise lib.UsageError(f"{where}: {field} must be a list of strings")
    return [item.strip() for item in value]


def _parse(path: Path) -> dict:
    where = path.relative_to(lib.ROOT).as_posix()
    try:
        fields, body = lib.parse_markdown(path.read_text(encoding="utf-8"))
    except lib.WorkspaceError as exc:
        raise lib.UsageError(f"{where}: {exc}") from exc
    unknown = sorted(set(fields) - ALLOWED)
    if unknown:
        raise lib.UsageError(f"{where}: unknown field(s): {', '.join(unknown)}")
    for field in REQUIRED:
        if field not in fields or fields[field] is None:
            raise lib.UsageError(f"{where}: missing required field {field}")
    record_id = _text(fields["id"], "id", where)
    if record_id != path.stem:
        raise lib.UsageError(f"{where}: id field must equal the filename stem")
    if not record_id.startswith("KNW"):
        raise lib.UsageError(f"{where}: knowledge ID must start with KNW")
    title = _text(fields["title"], "title", where)
    summary = _text(fields["summary"], "summary", where)
    topics = _list_value(fields["topics"], "topics", where)
    if not topics:
        raise lib.UsageError(f"{where}: topics must contain at least one topic")
    for topic in topics:
        if not TOPIC_RE.fullmatch(topic):
            raise lib.UsageError(f"{where}: topic {topic!r} is not a lowercase-hyphenated key")
    if len(set(topics)) != len(topics):
        raise lib.UsageError(f"{where}: topics repeat a topic")
    aliases = _list_value(fields.get("aliases"), "aliases", where)
    if len(set(aliases)) != len(aliases):
        raise lib.UsageError(f"{where}: aliases repeat one value")
    if any(not alias for alias in aliases):
        raise lib.UsageError(f"{where}: aliases must not be empty")
    updated_raw = fields["updated_at"]
    if not isinstance(updated_raw, str):
        raise lib.UsageError(f"{where}: updated_at must be an RFC 3339 timestamp")
    try:
        updated = lib.parse_stamp(updated_raw)
    except lib.WorkspaceError as exc:
        raise lib.UsageError(f"{where}: updated_at: {exc}") from exc
    h1 = lib.first_h1(body)
    if h1 is None:
        raise lib.UsageError(f"{where}: the first content line must be an H1")
    if h1 != title:
        raise lib.UsageError(f"{where}: the H1 must equal title")
    return {
        "id": record_id,
        "title": title,
        "summary": summary,
        "topics": topics,
        "aliases": aliases,
        "updated_at": updated_raw,
        "when": updated,
        "path": path,
        "body": body,
    }


def _records() -> tuple[list[dict], list[str]]:
    if not LIBRARY.exists():
        return [], ["library: the library directory is missing"]
    records: list[dict] = []
    problems: list[str] = []
    for path in sorted(LIBRARY.iterdir()):
        if path.name == "catalog":
            continue
        if path.is_dir():
            problems.append(_problem(f"library/{path.name}", "LIB-1", "unknown directory in the flat library"))
            continue
        if path.suffix != ".md":
            problems.append(_problem(f"library/{path.name}", "LIB-1", "stray file in the flat library"))
            continue
        try:
            records.append(_parse(path))
        except lib.WorkspaceError as exc:
            message = str(exc)
            prefix = f"{path.relative_to(lib.ROOT).as_posix()}: "
            if message.startswith(prefix):
                message = message[len(prefix) :]
            problems.append(_problem(path.relative_to(lib.ROOT).as_posix(), "LIB-3", message))
    return records, problems


def _title_order(record: dict) -> tuple[str, str]:
    return (record["title"].casefold(), record["id"])


def _one_line(text: str) -> str:
    return " ".join(text.split())


def _link_text(text: str) -> str:
    return text.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")


def _entry_line(record: dict, *, depth: int, summary: bool = True) -> str:
    base = "../" * depth
    link = f"{base}{record['id']}.md"
    line = f"- `{record['id']}` — [{_link_text(record['title'])}]({link})"
    if summary:
        line += f" — {_one_line(record['summary'])}"
    return line


def _generated(command: str) -> str:
    return f"Generated by `{command} library index` at {lib.now_stamp()}; do not edit."


def _head(title: str, command: str) -> list[str]:
    return [f"# {title}", "", _generated(command), ""]


def _views(records: list[dict], command: str) -> dict[str, str]:
    ordered = sorted(records, key=_title_order)
    topic_map: dict[str, list[dict]] = {}
    for record in ordered:
        for topic in record["topics"]:
            topic_map.setdefault(topic, []).append(record)
    views: dict[str, str] = {}

    index = _head("Knowledge library", command)
    index.extend(
        [
            "Browse every entry in [contents](contents.md); look up a word in [terms](terms.md).",
            "",
            "## Topics",
        ]
    )
    if topic_map:
        for topic in sorted(topic_map):
            index.append(f"- [{topic}](topics/{topic}.md) — {len(topic_map[topic])}")
    else:
        index.append("- none yet")
    index.extend(["", "## Recent"])
    recent = sorted(sorted(records, key=lambda item: item["id"]), key=lambda item: item["when"], reverse=True)[:8]
    if recent:
        for record in recent:
            index.append(
                f"- `{record['id']}` — [{_link_text(record['title'])}](../{record['id']}.md) · {lib.view_stamp(record['updated_at'])}"
            )
    else:
        index.append("- none yet")
    views["index.md"] = "\n".join(index).rstrip() + "\n"

    contents = _head("Contents", command)
    contents.append("## Entries")
    contents.extend(_entry_line(record, depth=1) for record in ordered)
    if not ordered:
        contents.append("- none yet")
    views["contents.md"] = "\n".join(contents).rstrip() + "\n"

    for topic in sorted(topic_map):
        page = _head(f"Topic: {topic}", command)
        page.append("## Entries")
        page.extend(_entry_line(record, depth=2) for record in topic_map[topic])
        views[f"topics/{topic}.md"] = "\n".join(page).rstrip() + "\n"

    terms_map: dict[str, list[dict]] = {}
    for record in ordered:
        for alias in record["aliases"]:
            terms_map.setdefault(alias, []).append(record)
    terms = _head("Terms", command)
    terms.append("## Aliases")
    if terms_map:
        for alias in sorted(terms_map, key=lambda item: (item.casefold(), item)):
            links = " · ".join(
                f"[{_link_text(record['title'])}](../{record['id']}.md)" for record in terms_map[alias]
            )
            terms.append(f"- **{_link_text(alias)}** — {links}")
    else:
        terms.append("- none yet")
    views["terms.md"] = "\n".join(terms).rstrip() + "\n"
    return views


def _compare_lines(text: str) -> list[str]:
    return [line for line in text.splitlines() if not line.startswith("Generated by `")]


def _check_views(records: list[dict], command: str) -> list[str]:
    problems: list[str] = []
    expected = _views(records, command)
    existing: dict[str, Path] = {}
    if CATALOG.exists():
        for path in CATALOG.rglob("*.md"):
            existing[path.relative_to(CATALOG).as_posix()] = path
        for path in CATALOG.rglob("*"):
            if path.is_file() and path.suffix != ".md":
                problems.append(
                    _problem(f"library/catalog/{path.relative_to(CATALOG).as_posix()}", "VIEW-1", "non-Markdown file in generated catalog")
                )
    for relative, expected_text in expected.items():
        path = CATALOG / relative
        if not path.exists():
            problems.append(_problem(f"library/catalog/{relative}", "VIEW-2", "generated view is missing; run library index"))
            continue
        actual = path.read_text(encoding="utf-8", errors="replace")
        if _compare_lines(actual) != _compare_lines(expected_text):
            problems.append(_problem(f"library/catalog/{relative}", "VIEW-2", "generated view is out of date; run library index"))
    for relative in sorted(set(existing) - set(expected)):
        problems.append(_problem(f"library/catalog/{relative}", "VIEW-3", "orphan generated page; run library index"))
    return problems


def _write_views(records: list[dict], ctx) -> None:
    command = lib.root_command(ctx.config)
    views = _views(records, command)
    CATALOG.mkdir(parents=True, exist_ok=True)
    for path in sorted(CATALOG.rglob("*.md")):
        relative = path.relative_to(CATALOG).as_posix()
        if relative not in views:
            path.unlink()
    for relative, text in views.items():
        target = CATALOG / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        lib.write_text_atomic(target, text)
    for path in sorted((CATALOG / "topics").glob("*")) if (CATALOG / "topics").exists() else []:
        if path.is_dir() and not any(path.iterdir()):
            path.rmdir()


def _locked(ctx, action):
    try:
        with ctx.host.lock.exclusive(LOCK, timeout=5.0):
            return action()
    except lib.HostUnavailable as exc:
        raise lib.WorkspaceError(f"library: {exc}") from exc
    except Exception:
        raise


def _values_for_new(argv: list[str]) -> dict[str, object]:
    title: str | None = None
    summary: str | None = None
    topics: list[str] = []
    aliases: list[str] = []
    index = 0
    while index < len(argv):
        token = argv[index]
        if token not in ("--title", "--summary", "--topic", "--alias") or index + 1 >= len(argv):
            raise lib.UsageError("library new: use --title TEXT --summary TEXT --topic TOPIC ... [--alias ALIAS ...]")
        value = argv[index + 1].strip()
        if not value:
            raise lib.UsageError(f"library new: {token} must not be empty")
        if token == "--title":
            if title is not None:
                raise lib.UsageError("library new: --title may be given once")
            title = value
        elif token == "--summary":
            if summary is not None:
                raise lib.UsageError("library new: --summary may be given once")
            summary = value
        elif token == "--topic":
            topics.append(value)
        else:
            aliases.append(value)
        index += 2
    if title is None or summary is None or not topics:
        raise lib.UsageError("library new: --title, --summary and at least one --topic are required")
    return {"title": title, "summary": summary, "topics": topics, "aliases": aliases}


def cmd_new(ctx, argv: list[str]) -> int:
    values = _values_for_new(argv)
    prefix = _prefix(ctx)

    def run() -> int:
        LIBRARY.mkdir(parents=True, exist_ok=True)
        record_id = lib.new_id(prefix, len(prefix), LIBRARY)
        now = lib.now_stamp()
        fields = {
            "id": record_id,
            "title": values["title"],
            "summary": values["summary"],
            "topics": values["topics"],
            "aliases": values["aliases"],
            "updated_at": now,
        }
        body = f"# {values['title']}\n"
        lib.write_text_atomic(LIBRARY / f"{record_id}.md", lib.render_markdown(fields, body))
        records, problems = _records()
        if problems:
            raise lib.WorkspaceError(problems[0])
        _write_views(records, ctx)
        print(record_id)
        return 0

    return _locked(ctx, run)


def _find(record_id: str) -> Path:
    if lib.id_suffix(record_id) is None or not record_id.startswith("KNW"):
        raise lib.UsageError(f"library: {record_id!r} is not a knowledge file ID")
    path = LIBRARY / f"{record_id}.md"
    if not path.exists():
        raise lib.UsageError(f"library: no knowledge file {record_id}")
    return path


def cmd_touch(ctx, argv: list[str]) -> int:
    if len(argv) != 1:
        raise lib.UsageError("library touch: needs exactly one ID")
    record_id = argv[0]
    _prefix(ctx)

    def run() -> int:
        path = _find(record_id)
        fields, body = lib.parse_markdown(path.read_text(encoding="utf-8"))
        fields["updated_at"] = lib.now_stamp()
        lib.write_text_atomic(path, lib.render_markdown(fields, body))
        records, problems = _records()
        if problems:
            raise lib.WorkspaceError(problems[0])
        _write_views(records, ctx)
        print(f"library: touched {record_id}")
        return 0

    return _locked(ctx, run)


def cmd_index(ctx, argv: list[str]) -> int:
    if argv:
        raise lib.UsageError("library index: takes no arguments")
    _prefix(ctx)

    def run() -> int:
        records, problems = _records()
        if problems:
            raise lib.WorkspaceError(problems[0])
        _write_views(records, ctx)
        print(f"library: catalog written; {len(records)} entr{'y' if len(records) == 1 else 'ies'}")
        return 0

    return _locked(ctx, run)


def cmd_list(ctx, argv: list[str]) -> int:
    if argv:
        raise lib.UsageError("library list: takes no arguments")
    records, problems = _records()
    for problem in problems:
        print(problem, file=sys.stderr)
    for record in sorted(records, key=_title_order):
        print(f"{record['id']}  {record['title']}")
    if not records:
        print("library: empty")
    return 1 if problems else 0


def check(ctx) -> list[str]:
    records, problems = _records()
    try:
        command = lib.root_command(ctx.config)
    except lib.WorkspaceError:
        command = "knowledge"
    if not problems:
        problems.extend(_check_views(records, command))
    seen: set[str] = set()
    for record in records:
        if record["id"] in seen:
            problems.append(_problem(f"library/{record['id']}.md", "LIB-2", "duplicate ID"))
        seen.add(record["id"])
    return problems


def _cmd_check(ctx, argv: list[str]) -> int:
    if argv:
        raise lib.UsageError("library check: takes no arguments")
    problems = check(ctx)
    for problem in problems:
        print(problem)
    if problems:
        print(f"library check: {len(problems)} problem(s)")
        return 1
    print("library check: 0 problem(s)")
    return 0


HANDLERS = {
    ("new",): cmd_new,
    ("touch",): cmd_touch,
    ("index",): cmd_index,
    ("list",): cmd_list,
    ("check",): _cmd_check,
}
