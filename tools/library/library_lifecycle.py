"""Journal, state fold and canonical body digests for the library's knowledge-entry protocol."""

from __future__ import annotations

import hashlib
import re
import sys

sys.dont_write_bytecode = True

import lib

EVENTS = ("verify", "revise", "retire", "restore")
STATES = ("drafted", "verified", "retired")
REASON_CODES = ("superseded", "duplicate", "obsolete", "withdrawn", "scope-change")
JOURNAL_HEADER = "id\tevent\tat\tdigest\tby\tnote"
HEX_DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")
VERIFY_NOTE_KEYS = ("scope", "verification", "cold", "findings", "not_checked")
NOTE_KEY_RE = re.compile(r"(?:^|;\s*)([a-z_]+)=")
SCOPES = ("new", "substantive", "targeted", "editorial")


def body_digest(body: str) -> str:
    """Hash the canonical body: parsed body, LF line endings, no trailing whitespace.

    Frontmatter is deliberately excluded: verification binds to what a reader reads.
    ``library touch`` changes only ``updated_at``, so its digest must not move.
    """
    text = body.replace("\r\n", "\n").replace("\r", "\n").rstrip()
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def _field(value: str) -> str:
    return value.strip()


def _single_line(value: str) -> bool:
    return "\t" not in value and "\n" not in value and "\r" not in value and len(value.splitlines()) <= 1


def _journal_row(parts: list[str], where: str) -> tuple[dict | None, str | None]:
    if len(parts) != 6:
        return None, f"{where}: JRN-1 journal row must have six tab-separated fields"
    record_id, event, at, digest, by, note = (part.strip() for part in parts)
    if not record_id:
        return None, f"{where}: JRN-1 record id is empty"
    if event not in EVENTS:
        return None, f"{where}: JRN-1 unknown event {event!r}"
    try:
        lib.parse_stamp(at)
    except lib.WorkspaceError as exc:
        return None, f"{where}: JRN-1 {exc}"
    if event in ("verify", "retire"):
        if not HEX_DIGEST.fullmatch(digest):
            return None, f"{where}: JRN-1 {event} needs a sha256:<64 hex> digest"
    elif digest != "-":
        return None, f"{where}: JRN-1 {event} must record '-' as digest"
    if not by:
        return None, f"{where}: JRN-1 by must not be empty"
    if not note:
        return None, f"{where}: JRN-1 note must not be empty"
    if not _single_line(by) or not _single_line(note):
        return None, f"{where}: JRN-1 by/note must be one line without tabs"
    return {
        "id": record_id,
        "event": event,
        "at": at,
        "digest": digest,
        "by": by,
        "note": note,
    }, None


def validate_event(row: dict) -> list[str]:
    """Validate one prospective event before any journal write."""
    parts = [str(row.get(key, "")) for key in ("id", "event", "at", "digest", "by", "note")]
    _clean, problem = _journal_row(parts, "candidate")
    if problem:
        return [problem]
    note = str(row.get("note", ""))
    if row.get("event") == "verify":
        return verify_note_problems(note)
    if row.get("event") == "retire":
        if retire_reason(note) is None:
            return ["retire note needs reason=<one of " + ", ".join(REASON_CODES) + ">"]
    if row.get("event") == "revise" and not note_field(note, "reason"):
        return ["revise note needs reason=<text>"]
    return []


def load_events(path) -> tuple[list[dict], list[str]]:
    """Read ``vault/library/journal/events.tsv``; a missing file means no events."""
    if not path.exists():
        return [], []
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        return [], [f"JRN-1 cannot read journal: {exc}"]
    lines = text.splitlines()
    if not lines or lines[0] != JOURNAL_HEADER:
        return [], [f"JRN-1 journal must start with the header {JOURNAL_HEADER!r}"]
    rows: list[dict] = []
    problems: list[str] = []
    last_at: dict[str, object] = {}
    for line_no, line in enumerate(lines[1:], start=2):
        where = f"{lib.JOURNAL_REL}:{line_no}"
        if not line.strip():
            problems.append(f"{where}: JRN-1 blank journal row")
            continue
        row, problem = _journal_row(line.split("\t"), where)
        if problem:
            problems.append(problem)
            continue
        assert row is not None
        row["_line"] = line_no
        if row["event"] == "verify":
            for note_problem in verify_note_problems(row["note"]):
                problems.append(f"{where}: JRN-1 {note_problem}")
        elif row["event"] == "retire":
            if retire_reason(row["note"]) is None:
                problems.append(
                    f"{where}: JRN-1 retire note needs reason=<one of {', '.join(REASON_CODES)}>"
                )
        elif row["event"] == "revise" and not note_field(row["note"], "reason"):
            problems.append(f"{where}: JRN-1 revise note needs reason=<text>")
        when = lib.parse_stamp(row["at"])
        previous = last_at.get(row["id"])
        if previous is not None and when < previous:
            problems.append(f"{where}: JRN-1 timestamp goes backwards for {row['id']}")
        last_at[row["id"]] = when
        rows.append(row)
    return rows, problems


def format_events(rows: list[dict]) -> str:
    lines = [JOURNAL_HEADER]
    for row in rows:
        lines.append("\t".join(str(row[key]) for key in ("id", "event", "at", "digest", "by", "note")))
    return "\n".join(lines) + "\n"


def append_event(path, row: dict, *, fs=None) -> None:
    """Append one validated event; the caller holds the library lock."""
    rows, problems = load_events(path)
    if problems:
        raise lib.WorkspaceError(problems[0])
    clean = {key: str(row[key]).strip() for key in ("id", "event", "at", "digest", "by", "note")}
    if any(not _single_line(value) for value in clean.values()):
        raise lib.UsageError("library: journal fields must be one line without tabs")
    candidate_problems = validate_event(clean)
    if candidate_problems:
        raise lib.UsageError("library: " + "; ".join(candidate_problems))
    candidate = dict(clean)
    candidate["_line"] = len(rows) + 2
    _states, replay_problems = replay(rows + [candidate])
    if replay_problems:
        raise lib.Refused("library: " + "; ".join(replay_problems))
    if fs is None:
        # Direct helper use outside a Context (the unit lifecycle tests): the same
        # stdlib-only file port the host serves, rooted at the journal's directory.
        from host_core import FileSystem

        fs = FileSystem(path.parent)
    fs.mkdir(path.parent)
    # Preserve every existing raw row exactly; only append the new line.
    protocol = ("id", "event", "at", "digest", "by", "note")
    line = "\t".join(clean[key] for key in protocol)
    if path.exists():
        with path.open("r", encoding="utf-8", newline="") as handle:
            raw = handle.read()
    else:
        raw = JOURNAL_HEADER + "\n"
    if not raw.endswith("\n"):
        raw += "\n"
    fs.write_text_atomic(path, raw + line + "\n")


def now_clamped(rows: list[dict], record_id: str, *, now=None) -> str:
    """Return a timestamp that does not move backwards for this record."""
    clock = now if now is not None else lib.now_stamp
    stamp = clock()
    previous = [row["at"] for row in rows if row["id"] == record_id]
    if previous and lib.parse_stamp(stamp) < lib.parse_stamp(previous[-1]):
        return previous[-1]
    return stamp


def _last_by_id(rows: list[dict]) -> dict[str, dict]:
    result: dict[str, dict] = {}
    for row in rows:
        result[row["id"]] = row
    return result


def replay(rows: list[dict]) -> tuple[dict[str, str], list[str]]:
    """Replay every event through the matrix; return final states and problems."""
    states: dict[str, str] = {}
    problems: list[str] = []
    for index, row in enumerate(rows, start=1):
        record_id = row["id"]
        event = row["event"]
        states.setdefault(record_id, "drafted")
        current = states[record_id]
        if event == "verify" and current in ("drafted", "verified"):
            states[record_id] = "verified"
        elif event == "revise" and current == "verified":
            states[record_id] = "drafted"
        elif event == "retire" and current in ("drafted", "verified"):
            states[record_id] = "retired"
        elif event == "restore" and current == "retired":
            states[record_id] = "drafted"
        else:
            line_no = row.get("_line", index + 1)
            problems.append(
                f"{lib.JOURNAL_REL}:{line_no}: JRN-2 {event} is not allowed from {current} for {record_id}"
            )
    return states, problems


def latest_events(rows: list[dict]) -> dict[str, dict]:
    return _last_by_id(rows)


def state_of(rows: list[dict], record_id: str) -> str:
    states, _ = replay([row for row in rows if row["id"] == record_id])
    return states.get(record_id, "drafted")


def verify_note_problems(note: str) -> list[str]:
    """The tool checks the presence of review fields, not the honesty of their values."""
    text = " ".join(str(note).split())
    found = {match.group(1) for match in NOTE_KEY_RE.finditer(text)}
    missing = [key for key in VERIFY_NOTE_KEYS if key not in found]
    if missing:
        return [f"verify --note is missing required field(s): {', '.join(missing)}"]
    return []


def note_field(note: str, key: str) -> str | None:
    match = re.search(rf"(?:^|;\s*){re.escape(key)}=([^;]*)", note)
    return match.group(1).strip() if match else None


def retire_reason(note: str) -> str | None:
    value = note_field(note, "reason")
    return value if value in REASON_CODES else None


def row_for(record_id: str, event: str, at: str, digest: str, by: str, note: str) -> dict:
    return {
        "id": record_id,
        "event": event,
        "at": at,
        "digest": digest,
        "by": by,
        "note": " ".join(str(note).split()),
    }
