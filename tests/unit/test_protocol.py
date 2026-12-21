from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "library"))

import library_protocol  # noqa: E402

PROTOCOL = ROOT / "tools" / "library" / "protocol.toml"
STM = ROOT / "tools" / "library" / "stm.md"


def _check(tmp_path, stm_text: str | None = None, protocol_text: str | None = None):
    protocol = tmp_path / "protocol.toml"
    stm = tmp_path / "stm.md"
    protocol.write_text(protocol_text if protocol_text is not None else PROTOCOL.read_text(encoding="utf-8"), encoding="utf-8")
    stm.write_text(stm_text if stm_text is not None else STM.read_text(encoding="utf-8"), encoding="utf-8")
    return library_protocol.check(protocol, stm)


def test_protocol_and_matrix_are_valid():
    assert library_protocol.check(PROTOCOL, STM) == []


def test_stm_rejects_missing_initial_marker_and_wrong_initial(tmp_path):
    assert any("initial" in item for item in _check(tmp_path, STM.read_text(encoding="utf-8").replace("initial: drafted\n\n", "")))
    assert any("initial" in item for item in _check(tmp_path, STM.read_text(encoding="utf-8").replace("initial: drafted", "initial: retired")))


def test_stm_rejects_wrong_transition_and_missing_bullets(tmp_path):
    wrong = STM.read_text(encoding="utf-8").replace(
        "[readiness + note + digest] verify() → verified", "[readiness + note + digest] verify() → retired", 1
    )
    assert any("drafted/verify must lead to verified" in item for item in _check(tmp_path, wrong))

    no_event = STM.read_text(encoding="utf-8").replace("- `restore` — return a retired entry to drafting; verification is not restored.\n", "")
    assert any("Events bullets" in item for item in _check(tmp_path, no_event))

    empty_guards = STM.read_text(encoding="utf-8")
    start = empty_guards.index("## Guards")
    end = empty_guards.index("## Invariants")
    empty_guards = empty_guards[:start] + "## Guards\n\n" + empty_guards[end:]
    assert any("Guards" in item for item in _check(tmp_path, empty_guards))


def test_stm_rejects_blank_and_forged_cells(tmp_path):
    original = STM.read_text(encoding="utf-8")
    blank_row = original.replace(
        "| drafted (initial) | [readiness + note + digest] verify() → verified | ✗ | [reason + digest] retire() → retired | ✗ |",
        "| | | | | |",
    )
    problems = _check(tmp_path, blank_row)
    assert any("empty cell" in item for item in problems)

    forged = original.replace(
        "[readiness + note + digest] verify() → verified",
        "revoke() → verified ✗",
        1,
    )
    problems = _check(tmp_path, forged)
    assert any("drafted/verify must lead to verified" in item for item in problems)


def test_protocol_states_must_match_matrix(tmp_path):
    bad = PROTOCOL.read_text(encoding="utf-8").replace('name = "verified"', 'name = "accepted"', 1)
    assert any("states" in item for item in _check(tmp_path, protocol_text=bad))
