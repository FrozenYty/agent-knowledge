"""Small structural checks for the library's single fixed protocol and its STM."""

from __future__ import annotations

import re
import sys

sys.dont_write_bytecode = True
import tomllib
from pathlib import Path

import library_lifecycle as lifecycle

PROTOCOL_REL = "tools/library/protocol.toml"
STM_REL = "tools/library/stm.md"
MATRIX_HEADING = "# matrix: knowledge-entry"
REQUIRED_H2 = ("States", "Events", "Matrix", "Guards", "Invariants")
INITIAL_RE = re.compile(r"\s+\(initial\)\s*$")
BULLET_NAME_RE = re.compile(r"^\s*-\s+`([^`]+)`")
ALLOWED = {
    "drafted": {"verify": "verified", "revise": None, "retire": "retired", "restore": None},
    "verified": {"verify": "verified", "revise": "drafted", "retire": "retired", "restore": None},
    "retired": {"verify": None, "revise": None, "retire": "—", "restore": "drafted"},
}


def _table_rows(text: str) -> tuple[list[str], list[list[str]]]:
    lines = text.splitlines()
    in_matrix = False
    rows: list[list[str]] = []
    for line in lines:
        if line.startswith("## "):
            in_matrix = line[3:].strip() == "Matrix"
            continue
        if not in_matrix:
            continue
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if all(cell and set(cell) <= {"-", ":", " "} for cell in cells):
            continue
        rows.append(cells)
    return rows[0] if rows else [], rows[1:]


def _section_text(text: str, name: str) -> str:
    lines = text.splitlines()
    active = False
    found: list[str] = []
    for line in lines:
        if line.startswith("## "):
            active = line[3:].strip() == name
            continue
        if active:
            found.append(line)
    return "\n".join(found).strip()


def _bullet_names(text: str, section: str) -> list[str]:
    return [
        match.group(1)
        for line in _section_text(text, section).splitlines()
        if (match := BULLET_NAME_RE.match(line))
    ]


def check(
    protocol_path: Path | None = None,
    stm_path: Path | None = None,
    *,
    root: Path | None = None,
) -> list[str]:
    """Check the protocol files; a ``root`` reads both from that checkout at call time."""
    if root is not None:
        protocol_path = protocol_path or Path(root) / PROTOCOL_REL
        stm_path = stm_path or Path(root) / STM_REL
    if protocol_path is None or stm_path is None:
        raise TypeError("library_protocol.check needs protocol and stm paths or root=")
    problems: list[str] = []
    proto_where = PROTOCOL_REL
    stm_where = STM_REL
    try:
        with protocol_path.open("rb") as handle:
            data = tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        return [f"{proto_where}: PROTO-1 unreadable protocol: {exc}"]
    if data.get("schema") != 1:
        problems.append(f"{proto_where}: PROTO-1 schema must be 1")
    if data.get("surface") != "library" or data.get("surface_api") != 1:
        problems.append(f"{proto_where}: PROTO-1 surface/surface_api must describe the library")
    if data.get("protocol") != "knowledge-entry":
        problems.append(f"{proto_where}: PROTO-1 protocol must be knowledge-entry")
    if data.get("initial") != "drafted":
        problems.append(f"{proto_where}: PROTO-1 initial must be drafted")
    if data.get("terminal", None) != []:
        problems.append(f"{proto_where}: PROTO-1 terminal must be []")
    if data.get("stm") != "stm.md":
        problems.append(f"{proto_where}: PROTO-1 stm must be stm.md")
    states = [state.get("name") for state in data.get("states", []) if isinstance(state, dict)]
    if states != list(lifecycle.STATES):
        problems.append(f"{proto_where}: PROTO-1 states must be {list(lifecycle.STATES)}")
    events = [command.get("name") for command in data.get("commands", []) if isinstance(command, dict)]
    if events != list(lifecycle.EVENTS):
        problems.append(f"{proto_where}: PROTO-1 commands must be the four lifecycle events")
    if not stm_path.exists():
        return problems + [f"{stm_where}: STM-1 matrix file is missing"]
    text = stm_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0].strip() != MATRIX_HEADING:
        problems.append(f"{stm_where}: STM-1 first line must be '# matrix: knowledge-entry'")
    initial_match = re.search(r"(?m)^initial:\s*(\S+)\s*$", text)
    if initial_match is None or initial_match.group(1) != data.get("initial", lifecycle.STATES[0]):
        problems.append(f"{stm_where}: STM-1 initial must match protocol.toml initial (drafted)")
    headings = [line[3:].strip() for line in lines if line.startswith("## ")]
    for name in REQUIRED_H2:
        if name not in headings:
            problems.append(f"{stm_where}: STM-1 missing '## {name}'")
    if _bullet_names(text, "States") != list(lifecycle.STATES):
        problems.append(f"{stm_where}: STM-1 States bullets must name {list(lifecycle.STATES)}")
    if _bullet_names(text, "Events") != list(lifecycle.EVENTS):
        problems.append(f"{stm_where}: STM-1 Events bullets must name {list(lifecycle.EVENTS)}")
    for name in ("Guards", "Invariants"):
        body = _section_text(text, name)
        if not body or not any(line.strip().startswith("- ") for line in body.splitlines()):
            problems.append(f"{stm_where}: STM-1 '## {name}' needs at least one bullet")
    header, rows = _table_rows(text)
    if not header or "state" not in header[0].lower():
        return problems + [f"{stm_where}: STM-1 matrix needs a table with a state column"]
    matrix_events = header[1:]
    if matrix_events != list(lifecycle.EVENTS):
        problems.append(f"{stm_where}: STM-1 matrix events must be {list(lifecycle.EVENTS)}")
    matrix_states: list[str] = []
    initial_found = False
    for row in rows:
        if len(row) != len(header):
            problems.append(f"{stm_where}: STM-1 matrix row has {len(row)} cells, expected {len(header)}")
            continue
        if any(not cell for cell in row):
            problems.append(f"{stm_where}: STM-1 matrix row {row[0]!r} has an empty cell")
        label = row[0]
        if INITIAL_RE.search(label):
            initial_found = True
        state = INITIAL_RE.sub("", label).strip()
        matrix_states.append(state)
        if len(row) == len(header):
            for index, event in enumerate(matrix_events, start=1):
                expected = ALLOWED.get(state, {}).get(event, None)
                cell = row[index]
                if expected is None:
                    if "✗" not in cell or "→" in cell or "—" in cell:
                        problems.append(f"{stm_where}: STM-1 {state}/{event} must be refused (✗)")
                elif expected == "—":
                    if (
                        "—" not in cell
                        or "→" in cell
                        or "✗" in cell
                        or f"{event}()" not in cell
                    ):
                        problems.append(f"{stm_where}: STM-1 {state}/{event} must be a no-op (—)")
                else:
                    targets = re.findall(r"→\s*`?([a-z]+)`?", cell)
                    if targets != [expected] or "✗" in cell or f"{event}()" not in cell:
                        problems.append(f"{stm_where}: STM-1 {state}/{event} must lead to {expected}")
    if matrix_states != list(lifecycle.STATES):
        problems.append(f"{stm_where}: STM-1 matrix states must be {list(lifecycle.STATES)}")
    if not initial_found:
        problems.append(f"{stm_where}: STM-1 the initial state must be marked '(initial)'")
    if "(terminal)" in text:
        # The matrix format may mark terminal states; knowledge-entry has none.
        terminal_rows = [row[0] for row in rows if "(terminal)" in row[0]]
        if terminal_rows:
            problems.append(f"{stm_where}: STM-1 knowledge-entry has no terminal state")
    return problems
