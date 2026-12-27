"""The library tool: knowledge entries, chapter readiness, journal-backed lifecycle and catalog."""

from __future__ import annotations

import hashlib
import re
import sys
from datetime import datetime

sys.dont_write_bytecode = True
from pathlib import Path

TOOL_DIR = Path(__file__).resolve().parent
if str(TOOL_DIR) not in sys.path:
    sys.path.insert(0, str(TOOL_DIR))

import lib
import library_chapter
import library_lifecycle as lifecycle
import library_protocol
import library_search
import library_views

LIBRARY_REL = lib.LIBRARY_REL
JOURNAL_REL = lib.JOURNAL_REL
FIGURES_REL = lib.FIGURES_REL
CATALOG_REL = f"{LIBRARY_REL}/catalog"
TOPIC_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REQUIRED = ("id", "title", "summary", "topics", "updated_at")
ALLOWED = set(REQUIRED) | {"aliases"}
FLAG_RE = re.compile(r"^--[a-z]+$")
ID_RE = re.compile(r"^KNW(\d{8}T\d{6}Z)([0-9A-Z]{4})$")


def _library_dir(ctx) -> Path:
    return ctx.path("vault", "library")


def _entries_dir(ctx) -> Path:
    return ctx.path("vault", "library", "entries")


def _catalog_dir(ctx) -> Path:
    return ctx.path("vault", "library", "catalog")


def _journal_events(ctx) -> Path:
    return ctx.path("vault", "library", "journal", "events.tsv")


def _lock_path(ctx) -> Path:
    return ctx.path("tmp", "cache", "library", "library.lock")


def _prefix(ctx) -> str:
    return lib.tool_prefix(ctx.config, "library")


def _problem(where: str, code: str, message: str) -> str:
    return f"{where}: {code} {message}"


def _problem_summary(command: str, count: int) -> str:
    """Final line for a query that cannot run because library data is invalid."""
    return f"{command}: {count} problem(s); run `python tools/tools.py library check`"


def _valid_id(value: object) -> bool:
    """Validate prefix, UTC timestamp and the Crockford suffix, not just the regex."""
    if not isinstance(value, str):
        return False
    match = ID_RE.fullmatch(value)
    if match is None:
        return False
    try:
        lib.suffix_value(match.group(2))
        datetime.strptime(match.group(1), "%Y%m%dT%H%M%SZ")
    except (ValueError, lib.WorkspaceError):
        return False
    return True


def _chapter_digest(ctx, record: dict) -> str:
    """Digest the reader-visible chapter: Markdown body plus its figure package.

    Entries without a figure package or with an empty package keep the v0.2 body-only digest.
    With figures, every file in ``vault/figures/<ID>/`` is bound (outputs, generator and editable
    sources), so a changed image or source invalidates ``verified`` until re-verification.
    """
    base = lifecycle.body_digest(record["body"])
    package = ctx.path("vault", "figures", record["id"])
    if not package.is_dir():
        return base
    files = sorted(
        (path for path in package.rglob("*") if path.is_file()),
        key=lambda path: path.relative_to(package).as_posix(),
    )
    if not files:
        return base
    digest = hashlib.sha256()
    digest.update(b"knowledge-chapter-material-v1\0")
    digest.update(base.encode("ascii"))
    digest.update(b"\0")
    for path in files:
        relative = path.relative_to(package).as_posix()
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return "sha256:" + digest.hexdigest()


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


def _one_line(value: str, label: str) -> str:
    if any(char in value for char in ("\t", "\r", "\n")) or len(value.splitlines()) > 1:
        raise lib.UsageError(f"library: {label} must be one line without tabs or newlines")
    return value.strip()


def _parse(ctx, path: Path) -> dict:
    where = path.relative_to(ctx.root).as_posix()
    try:
        fields, body = lib.parse_markdown(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, lib.WorkspaceError) as exc:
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
    if not _valid_id(record_id):
        raise lib.UsageError(f"{where}: knowledge ID must be KNW plus a valid UTC timestamp and Crockford suffix")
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
    first_line = body.splitlines()[0].strip() if body.splitlines() else ""
    h1 = lib.first_h1(body)
    if h1 is None:
        raise lib.UsageError(f"{where}: the first content line must be an H1")
    if not first_line.startswith("# "):
        raise lib.UsageError(f"{where}: the body must begin with an H1")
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


def _records(ctx) -> tuple[list[dict], list[str]]:
    library = _library_dir(ctx)
    entries = _entries_dir(ctx)
    if not library.exists():
        return [], [_problem(LIBRARY_REL, "LIB-1", "the library directory is missing")]
    records: list[dict] = []
    problems: list[str] = []
    if not library.is_dir():
        return [], [_problem(LIBRARY_REL, "LIB-1", "library must be a directory")]
    for path in sorted(library.iterdir()):
        if path.name in ("entries", "catalog", "journal"):
            if not path.is_dir():
                problems.append(_problem(f"{LIBRARY_REL}/{path.name}", "LIB-1", "must be a directory"))
            continue
        if path.is_dir():
            problems.append(_problem(f"{LIBRARY_REL}/{path.name}", "LIB-1", "unknown directory in the library"))
        else:
            problems.append(_problem(f"{LIBRARY_REL}/{path.name}", "LIB-1", "stray file in the library root"))
    if not entries.exists():
        return records, problems
    if not entries.is_dir():
        return records, problems + [_problem(f"{LIBRARY_REL}/entries", "LIB-1", "entries must be a directory")]
    for path in sorted(entries.iterdir()):
        if path.is_dir():
            problems.append(_problem(f"{LIBRARY_REL}/entries/{path.name}", "LIB-1", "entries are flat; no subdirectories"))
            continue
        if path.suffix != ".md":
            problems.append(_problem(f"{LIBRARY_REL}/entries/{path.name}", "LIB-1", "stray file in entries"))
            continue
        try:
            records.append(_parse(ctx, path))
        except lib.WorkspaceError as exc:
            message = str(exc)
            prefix = f"{LIBRARY_REL}/entries/{path.name}: "
            if message.startswith(prefix):
                message = message[len(prefix) :]
            problems.append(_problem(f"{LIBRARY_REL}/entries/{path.name}", "LIB-3", message))
    return records, problems


def _journal_problems(prefixes: list[str]) -> list[str]:
    return [problem if problem.startswith(f"{LIBRARY_REL}/") else f"{JOURNAL_REL}: {problem}" for problem in prefixes]


def _state_context(ctx, *, material: bool = True) -> tuple[list[dict], list[dict], dict[str, str], list[str]]:
    """Return enriched records, journal rows, state map and all structural problems.

    ``material=False`` skips the chapter material digest and figure reads; a read-only
    query that only needs the editorial state (list, search) must not touch figure bytes.
    """
    records, problems = _records(ctx)
    entries = _entries_dir(ctx)
    events, journal_problems = lifecycle.load_events(_journal_events(ctx))
    problems.extend(_journal_problems(journal_problems))
    states, replay_problems = lifecycle.replay(events)
    problems.extend(_journal_problems(replay_problems))
    known_ids = {path.stem for path in entries.glob("*.md")} if entries.is_dir() else set()
    for row in events:
        if row["id"] not in known_ids:
            problems.append(_problem(JOURNAL_REL, "JRN-1", f"event for unknown entry {row['id']}"))
    latest = lifecycle.latest_events(events)
    enriched: list[dict] = []
    for record in records:
        state = states.get(record["id"], "drafted")
        last = latest.get(record["id"])
        item = dict(record)
        if not material:
            item.update(state=state)
            enriched.append(item)
            continue
        digest = _chapter_digest(ctx, record)
        verified_at = last["at"] if last and state == "verified" and last["event"] == "verify" else None
        changed = bool(state == "verified" and last and last["digest"] != digest)
        retired_digest_matches = True
        retired_reason_valid = True
        if state == "retired" and last and last["event"] == "retire":
            retired_digest_matches = last["digest"] == digest
            retired_reason_valid = lifecycle.retire_reason(last["note"]) is not None
        item.update(
            state=state,
            verified_at=verified_at,
            changed_since_verified=changed,
            retired_digest_matches=retired_digest_matches,
            retired_reason_valid=retired_reason_valid,
        )
        enriched.append(item)
    return enriched, events, states, problems


def _refresh_views(ctx, records: list[dict]) -> None:
    command = lib.root_command(ctx.config)
    expected = library_views.render_views(records, command, ctx.now_stamp())
    catalog = _catalog_dir(ctx)
    ctx.host.fs.mkdir(catalog)
    for path in sorted(catalog.rglob("*"), key=lambda item: len(item.parts), reverse=True):
        relative = path.relative_to(catalog).as_posix()
        if path.is_file():
            if relative not in expected:
                ctx.host.fs.remove(path, missing_ok=False)
        elif path.is_dir() and not any(path.iterdir()):
            ctx.host.fs.remove(path, missing_ok=False)
    for relative, text in expected.items():
        target = catalog / relative
        ctx.host.fs.mkdir(target.parent)
        ctx.host.fs.write_text_atomic(target, text)
    topics_dir = catalog / "topics"
    if topics_dir.exists():
        for path in sorted(topics_dir.iterdir()):
            if path.is_dir() and not any(path.iterdir()):
                ctx.host.fs.remove(path, missing_ok=False)
        if not any(topics_dir.iterdir()):
            ctx.host.fs.remove(topics_dir, missing_ok=False)


def _refresh(ctx) -> list[dict]:
    records, _events, _states, problems = _state_context(ctx)
    if problems:
        raise lib.WorkspaceError(problems[0])
    _refresh_views(ctx, records)
    return records


def _compare_lines(text: str) -> list[str]:
    return [line for line in text.splitlines() if not line.startswith("Generated by `")]


def _check_views(ctx, records: list[dict], command: str) -> list[str]:
    problems: list[str] = []
    expected = library_views.render_views(records, command, ctx.now_stamp())
    catalog = _catalog_dir(ctx)
    existing: dict[str, Path] = {}
    if catalog.is_dir():
        for path in catalog.rglob("*.md"):
            existing[path.relative_to(catalog).as_posix()] = path
        for path in catalog.rglob("*"):
            if path.is_file() and path.suffix != ".md":
                problems.append(_problem(f"{CATALOG_REL}/{path.relative_to(catalog).as_posix()}", "VIEW-4", "catalog contains a non-Markdown file"))
        for relative, path in sorted(existing.items()):
            if relative not in expected:
                problems.append(_problem(f"{CATALOG_REL}/{relative}", "VIEW-3", "orphan generated view"))
                continue
            actual = ctx.host.fs.read_text(path)
            if _compare_lines(actual) != _compare_lines(expected[relative]):
                problems.append(_problem(f"{CATALOG_REL}/{relative}", "VIEW-2", "stale generated view; run `library index`"))
    for relative in expected:
        if relative not in existing:
            problems.append(_problem(f"{CATALOG_REL}/{relative}", "VIEW-1", "generated view is missing"))
    return problems


def _contract_or_problem(ctx) -> tuple[dict | None, list[str]]:
    try:
        return library_chapter.load_contract(root=ctx.root), []
    except lib.WorkspaceError as exc:
        return None, [_problem("tools/library/chapter.toml", "CH-1", str(exc))]


def _chapter_problems(ctx, record: dict, contract: dict) -> list[str]:
    messages = library_chapter.readiness_problems(
        record["body"], contract, record["path"], root=ctx.root
    )
    return [_problem(record["path"].relative_to(ctx.root).as_posix(), "CH-2", message) for message in messages]


def _figure_problems(ctx, record_id: str) -> list[str]:
    """Ask the owning figures tool for its static record check before a verify event."""
    tool = ctx.tools.get("figures")
    checker = getattr(tool.module, "check_record", None) if tool is not None else None
    if checker is None:
        return [_problem(FIGURES_REL, "FIG-1", "figures checker is unavailable; verify cannot be recorded")]
    return checker(ctx, record_id)


def _protocol_problems(ctx) -> list[str]:
    return library_protocol.check(root=ctx.root)


def check(ctx) -> list[str]:
    """Aggregate check: problems only. Draft readiness gaps are notes for library check."""
    records, _events, _states, problems = _state_context(ctx)
    data_problems = list(problems)
    command = lib.root_command(ctx.config)
    contract, contract_problems = _contract_or_problem(ctx)
    problems.extend(contract_problems)
    problems.extend(_protocol_problems(ctx))
    if contract is not None:
        for record in records:
            if record["state"] == "verified":
                problems.extend(_chapter_problems(ctx, record, contract))
    for record in records:
        if record["state"] != "retired":
            continue
        where = record["path"].relative_to(ctx.root).as_posix()
        if not record["retired_digest_matches"]:
            problems.append(_problem(where, "JRN-3", "retired chapter material no longer matches the recorded digest"))
        if not record["retired_reason_valid"]:
            problems.append(_problem(where, "JRN-3", "retired event has no valid reason code"))
    if not data_problems:
        problems.extend(_check_views(ctx, records, command))
    seen: set[str] = set()
    for record in records:
        if record["id"] in seen:
            problems.append(_problem(record["path"].relative_to(ctx.root).as_posix(), "LIB-2", "duplicate ID"))
        seen.add(record["id"])
    return problems


def _notes(ctx) -> list[str]:
    """Draft readiness gaps and verified digest drift; not failures by themselves."""
    records, _events, _states, problems = _state_context(ctx)
    if problems:
        return []
    contract, contract_problems = _contract_or_problem(ctx)
    if contract is None:
        return []
    command = lib.root_command(ctx.config)
    catalog_fresh = not _check_views(ctx, records, command)
    notes: list[str] = []
    for record in records:
        where = record["path"].relative_to(ctx.root).as_posix()
        if record["state"] == "drafted":
            for message in library_chapter.readiness_problems(
                record["body"], contract, record["path"], root=ctx.root
            ):
                notes.append(_problem(where, "CH-2", message))
        elif record["state"] == "verified" and record["changed_since_verified"] and catalog_fresh:
            notes.append(_problem(where, "JRN-3", "changed since verified"))
    return notes


def _locked(ctx, action):
    try:
        with ctx.host.lock.exclusive(_lock_path(ctx), timeout=5.0):
            return action()
    except lib.HostUnavailable as exc:
        raise lib.WorkspaceError(f"library: {exc}") from exc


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
        raw_value = argv[index + 1]
        if any(char in raw_value for char in ("\t", "\r", "\n")) or len(raw_value.splitlines()) > 1:
            raise lib.UsageError(f"library new: {token} must be one line without tabs or newlines")
        value = raw_value.strip()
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
    title = _one_line(title, "--title")
    summary = _one_line(summary, "--summary")
    if any(not TOPIC_RE.fullmatch(topic) for topic in topics):
        raise lib.UsageError(
            "library new: --topic values must be lowercase-hyphenated keys"
        )
    if len(set(topics)) != len(topics):
        raise lib.UsageError("library new: --topic values must not repeat")
    aliases = [_one_line(alias, "--alias") for alias in aliases]
    if any(not alias for alias in aliases):
        raise lib.UsageError("library new: --alias must not be empty")
    if len(set(aliases)) != len(aliases):
        raise lib.UsageError("library new: --alias values must not repeat")
    return {"title": title, "summary": summary, "topics": topics, "aliases": aliases}


def _flags(argv: list[str], allowed: set[str], positional: int = 0) -> tuple[list[str], dict[str, str]]:
    """Small strict option parser: positionals first, then --name value pairs."""
    if len(argv) < positional:
        raise lib.UsageError("library: missing positional argument")
    pos = argv[:positional]
    rest = argv[positional:]
    options: dict[str, str] = {}
    index = 0
    while index < len(rest):
        token = rest[index]
        if not FLAG_RE.fullmatch(token) or token not in allowed:
            raise lib.UsageError(f"library: unexpected option {token!r}")
        if index + 1 >= len(rest):
            raise lib.UsageError(f"library: {token} needs a value")
        if token in options:
            raise lib.UsageError(f"library: {token} may be given once")
        raw_value = rest[index + 1]
        if any(char in raw_value for char in ("\t", "\r", "\n")) or len(raw_value.splitlines()) > 1:
            raise lib.UsageError(f"library: {token} must be one line without tabs or newlines")
        value = raw_value.strip()
        if not value:
            raise lib.UsageError(f"library: {token} must not be empty")
        options[token] = value
        index += 2
    return pos, options


def cmd_new(ctx, argv: list[str]) -> int:
    values = _values_for_new(argv)
    prefix = _prefix(ctx)

    def run() -> int:
        library = _library_dir(ctx)
        entries = _entries_dir(ctx)
        if library.exists():
            _existing, _events, _states, state_problems = _state_context(ctx)
            if state_problems:
                raise lib.WorkspaceError(state_problems[0])
        ctx.host.fs.mkdir(library)
        ctx.host.fs.mkdir(entries)
        record_id = ctx.new_id(prefix, len(prefix), entries)
        now = ctx.now_stamp()
        fields = {
            "id": record_id,
            "title": values["title"],
            "summary": values["summary"],
            "topics": values["topics"],
            "aliases": values["aliases"],
            "updated_at": now,
        }
        body = f"# {values['title']}\n"
        new_path = entries / f"{record_id}.md"
        ctx.host.fs.write_text_atomic(new_path, lib.render_markdown(fields, body))
        try:
            _refresh(ctx)
        except Exception:
            ctx.host.fs.remove(new_path)
            raise
        print(record_id)
        return 0

    return _locked(ctx, run)


def _find(ctx, record_id: str) -> Path:
    if not _valid_id(record_id):
        raise lib.UsageError(f"library: {record_id!r} is not a knowledge entry ID")
    path = _entries_dir(ctx) / f"{record_id}.md"
    if not path.exists():
        raise lib.UsageError(f"library: no knowledge entry {record_id}")
    return path


def cmd_touch(ctx, argv: list[str]) -> int:
    if len(argv) != 1:
        raise lib.UsageError("library touch: needs exactly one ID")
    record_id = argv[0]
    _prefix(ctx)

    def run() -> int:
        path = _find(ctx, record_id)
        _existing, _events, _states, state_problems = _state_context(ctx)
        if state_problems:
            raise lib.WorkspaceError(state_problems[0])
        fields, body = lib.parse_markdown(path.read_text(encoding="utf-8"))
        fields["updated_at"] = ctx.now_stamp()
        ctx.host.fs.write_text_atomic(path, lib.render_markdown(fields, body))
        _refresh(ctx)
        print(f"library: touched {record_id}")
        return 0

    return _locked(ctx, run)


def _note_and_by(options: dict[str, str], *, note_key: str = "--note") -> tuple[str, str]:
    note = _one_line(options.get(note_key, ""), note_key)
    by = _one_line(options.get("--by", "agent"), "--by")
    if not note:
        raise lib.UsageError(f"library: {note_key} is required")
    if not by:
        raise lib.UsageError("library: --by must not be empty")
    if len(by) > 64:
        raise lib.UsageError("library: --by is too long")
    return note, by


def cmd_verify(ctx, argv: list[str]) -> int:
    pos, options = _flags(argv, {"--note", "--by"}, positional=1)
    record_id = pos[0]
    note, by = _note_and_by(options)
    _prefix(ctx)
    note_problems = lifecycle.verify_note_problems(note)
    if note_problems:
        raise lib.UsageError("library verify: " + "; ".join(note_problems))

    def run() -> int:
        path = _find(ctx, record_id)
        records, events, states, problems = _state_context(ctx)
        if problems:
            raise lib.WorkspaceError(problems[0])
        state = states.get(record_id, "drafted")
        if state == "retired":
            raise lib.Refused(
                f"library: {record_id} is retired; run `library restore {record_id}` before verify"
            )
        record = next(item for item in records if item["id"] == record_id)
        contract, contract_problems = _contract_or_problem(ctx)
        if contract is None:
            raise lib.WorkspaceError(contract_problems[0])
        readiness = _chapter_problems(ctx, record, contract)
        if readiness:
            for item in readiness:
                print(item)
            print(f"library verify: {len(readiness)} readiness problem(s); state unchanged")
            return 1
        figure_problems = _figure_problems(ctx, record_id)
        if figure_problems:
            for item in figure_problems:
                print(item)
            print(f"library verify: {len(figure_problems)} figure problem(s); state unchanged")
            return 1
        at = lifecycle.now_clamped(events, record_id, now=ctx.now_stamp)
        digest = _chapter_digest(ctx, record)
        lifecycle.append_event(
            _journal_events(ctx),
            lifecycle.row_for(record_id, "verify", at, digest, by, note),
            fs=ctx.host.fs,
        )
        _refresh(ctx)
        print(f"library: verified {record_id}")
        return 0

    return _locked(ctx, run)


def cmd_revise(ctx, argv: list[str]) -> int:
    pos, options = _flags(argv, {"--reason", "--by"}, positional=1)
    record_id = pos[0]
    reason = _one_line(options.get("--reason", ""), "--reason")
    if not reason:
        raise lib.UsageError("library revise: --reason is required")
    if ";" in reason:
        raise lib.UsageError("library revise: --reason must not contain ';'")
    if "--by" in options:
        by = _one_line(options["--by"], "--by")
    else:
        by = "agent"
    if not by:
        raise lib.UsageError("library revise: --by must not be empty")
    _prefix(ctx)

    def run() -> int:
        _find(ctx, record_id)
        _records_now, events, states, problems = _state_context(ctx)
        if problems:
            raise lib.WorkspaceError(problems[0])
        state = states.get(record_id, "drafted")
        if state != "verified":
            raise lib.Refused(f"library: revise is only allowed from verified; {record_id} is {state}")
        at = lifecycle.now_clamped(events, record_id, now=ctx.now_stamp)
        lifecycle.append_event(
            _journal_events(ctx),
            lifecycle.row_for(record_id, "revise", at, "-", by, f"reason={reason}"),
            fs=ctx.host.fs,
        )
        _refresh(ctx)
        print(f"library: revised {record_id} -> drafted")
        return 0

    return _locked(ctx, run)


def cmd_retire(ctx, argv: list[str]) -> int:
    pos, options = _flags(argv, {"--reason", "--note", "--by"}, positional=1)
    record_id = pos[0]
    reason = _one_line(options.get("--reason", ""), "--reason")
    if reason not in lifecycle.REASON_CODES:
        raise lib.UsageError(
            "library retire: --reason must be one of " + ", ".join(lifecycle.REASON_CODES)
        )
    note = _one_line(options.get("--note", reason), "--note")
    by = _one_line(options.get("--by", "agent"), "--by")
    if not note or not by:
        raise lib.UsageError("library retire: note and by must not be empty")
    _prefix(ctx)

    def run() -> int:
        _find(ctx, record_id)
        records, events, states, problems = _state_context(ctx)
        if problems:
            raise lib.WorkspaceError(problems[0])
        state = states.get(record_id, "drafted")
        if state == "retired":
            print(f"library: {record_id} is already retired; no event appended")
            return 0
        record = next(item for item in records if item["id"] == record_id)
        at = lifecycle.now_clamped(events, record_id, now=ctx.now_stamp)
        digest = _chapter_digest(ctx, record)
        lifecycle.append_event(
            _journal_events(ctx),
            lifecycle.row_for(record_id, "retire", at, digest, by, f"reason={reason}; note={note}"),
            fs=ctx.host.fs,
        )
        _refresh(ctx)
        print(f"library: retired {record_id} ({reason})")
        return 0

    return _locked(ctx, run)


def cmd_restore(ctx, argv: list[str]) -> int:
    pos, options = _flags(argv, {"--note", "--by"}, positional=1)
    record_id = pos[0]
    note = _one_line(options.get("--note", "-"), "--note")
    by = _one_line(options.get("--by", "agent"), "--by")
    if not note or not by:
        raise lib.UsageError("library restore: note and by must not be empty")
    _prefix(ctx)

    def run() -> int:
        _find(ctx, record_id)
        _records_now, events, states, problems = _state_context(ctx)
        if problems:
            raise lib.WorkspaceError(problems[0])
        state = states.get(record_id, "drafted")
        if state != "retired":
            raise lib.Refused(f"library: restore is only allowed from retired; {record_id} is {state}")
        at = lifecycle.now_clamped(events, record_id, now=ctx.now_stamp)
        lifecycle.append_event(
            _journal_events(ctx),
            lifecycle.row_for(record_id, "restore", at, "-", by, note),
            fs=ctx.host.fs,
        )
        _refresh(ctx)
        print(f"library: restored {record_id} -> drafted")
        return 0

    return _locked(ctx, run)


def cmd_index(ctx, argv: list[str]) -> int:
    if argv:
        raise lib.UsageError("library index: takes no arguments")
    _prefix(ctx)

    def run() -> int:
        records = _refresh(ctx)
        print(f"library: catalog written; {len(records)} entr{'y' if len(records) == 1 else 'ies'}")
        return 0

    return _locked(ctx, run)


def cmd_list(ctx, argv: list[str]) -> int:
    if argv:
        if len(argv) == 2 and argv[0] == "--state" and argv[1] in lifecycle.STATES:
            wanted = argv[1]
        else:
            raise lib.UsageError("library list: use no arguments or --state drafted|verified|retired")
    else:
        wanted = None
    records, _events, _states, problems = _state_context(ctx, material=False)
    if problems:
        for problem in problems:
            print(problem)
        print(_problem_summary("library list", len(problems)))
        return 1
    for record in sorted(records, key=lambda item: (item["title"].casefold(), item["id"])):
        if wanted is None or record["state"] == wanted:
            print(f"{record['id']}  {record['state']}  {record['title']}")
    if not records:
        print("library: empty")
    return 0


def _search_args(argv: list[str]) -> tuple[list[str], str, str | None, int, bool, bool]:
    terms: list[str] = []
    state = library_search.DEFAULT_STATE
    topic: str | None = None
    limit = library_search.DEFAULT_LIMIT
    any_term = False
    as_json = False
    seen: set[str] = set()
    index = 0
    while index < len(argv):
        value = argv[index]
        if value == "--":
            terms.extend(" ".join(argv[index + 1 :]).split())
            break
        if value in ("--any", "--json"):
            if value in seen:
                raise lib.UsageError(f"library search: {value} may be given once")
            seen.add(value)
            if value == "--any":
                any_term = True
            else:
                as_json = True
            index += 1
            continue
        if value in ("--state", "--topic", "--limit"):
            if value in seen:
                raise lib.UsageError(f"library search: {value} may be given once")
            seen.add(value)
            if index + 1 >= len(argv):
                raise lib.UsageError(f"library search: {value} needs a value")
            raw = argv[index + 1]
            if raw.startswith("--"):
                raise lib.UsageError(f"library search: {value} needs a value")
            index += 2
            if value == "--state":
                if raw not in library_search.STATE_FILTERS:
                    raise lib.UsageError("library search: --state must be live|verified|drafted|retired|all")
                state = raw
            elif value == "--topic":
                if not raw.strip():
                    raise lib.UsageError("library search: --topic must not be empty")
                topic = raw.strip()
            else:
                if not re.fullmatch(r"[0-9]+", raw):
                    raise lib.UsageError("library search: --limit must be a positive integer")
                parsed = int(raw)
                if parsed < 1:
                    raise lib.UsageError("library search: --limit must be a positive integer")
                limit = parsed
            continue
        if value.startswith("--"):
            raise lib.UsageError(f"library search: unknown option {value!r}")
        terms.extend(value.split())
        index += 1
    if not terms:
        raise lib.UsageError("library search: at least one search term is required")
    return terms, state, topic, limit, any_term, as_json


def cmd_search(ctx, argv: list[str]) -> int:
    terms, state, topic, limit, any_term, as_json = _search_args(argv)
    records, _events, _states, problems = _state_context(ctx, material=False)
    if problems:
        for problem in problems:
            print(problem)
        print(_problem_summary("library search", len(problems)))
        return 1
    payload = library_search.search(
        records,
        terms,
        root=ctx.root,
        state=state,
        topic=topic,
        limit=limit,
        any_term=any_term,
    )
    if as_json:
        lib.emit(payload)
    else:
        print(library_search.render(payload))
    return 0


def _cmd_check(ctx, argv: list[str]) -> int:
    if argv:
        raise lib.UsageError("library check: takes no arguments")
    problems = check(ctx)
    notes = _notes(ctx)
    for problem in problems:
        print(problem)
    for note in notes:
        print(f"note: {note}")
    summary = f"library check: {len(problems)} problem(s)"
    if notes:
        summary += f", {len(notes)} note(s)"
    print(summary)
    return 1 if problems else 0


HANDLERS = {
    ("new",): cmd_new,
    ("touch",): cmd_touch,
    ("verify",): cmd_verify,
    ("revise",): cmd_revise,
    ("retire",): cmd_retire,
    ("restore",): cmd_restore,
    ("index",): cmd_index,
    ("list",): cmd_list,
    ("search",): cmd_search,
    ("check",): _cmd_check,
}
