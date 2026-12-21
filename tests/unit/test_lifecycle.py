from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "library"))

import library_lifecycle as lc  # noqa: E402

REC = "KNW20261220T000000Z0001"
NOTE = "scope=new; verification=re-derived; cold=read; findings=0; not_checked=none; evidence=test"


def row(event: str, digest: str, at: str = "2026-12-20T00:00:00+08:00", note: str = "x") -> dict:
    return {"id": REC, "event": event, "at": at, "digest": digest, "by": "agent", "note": note}


def test_digest_is_stable_under_line_endings_and_trailing_whitespace():
    body = "# Title\n\nA paragraph.\n"
    assert lc.body_digest(body) == lc.body_digest("# Title\n\nA paragraph.")
    assert lc.body_digest(body) == lc.body_digest("# Title\r\n\r\nA paragraph.\r\n")
    assert lc.body_digest(body) != lc.body_digest("# Title\n\nAnother paragraph.")


def test_replay_accepts_the_full_matrix_and_verify_self_transition():
    digest = "sha256:" + "0" * 64
    rows = [
        row("verify", digest),
        row("verify", digest),
        row("revise", "-"),
        row("verify", digest),
        row("retire", digest),
        row("restore", "-"),
    ]
    states, problems = lc.replay(rows)
    assert problems == []
    assert states[REC] == "drafted"
    assert lc.state_of(rows, REC) == "drafted"


def test_replay_rejects_invalid_transitions_including_a_second_retire():
    digest = "sha256:" + "0" * 64
    rows = [row("revise", "-")]
    states, problems = lc.replay(rows)
    assert states[REC] == "drafted"
    assert any("not allowed from drafted" in item for item in problems)

    rows = [row("retire", digest), row("retire", digest)]
    states, problems = lc.replay(rows)
    assert states[REC] == "retired"
    assert any("not allowed from retired" in item for item in problems)


def test_journal_requires_header_and_well_formed_rows(tmp_path):
    path = tmp_path / "events.tsv"
    path.write_text("wrong\n", encoding="utf-8")
    rows, problems = lc.load_events(path)
    assert rows == []
    assert any("JRN-1" in item for item in problems)

    path.write_text(
        lc.JOURNAL_HEADER
        + "\n"
        + f"{REC}\tverify\t2026-12-20T00:00:00+08:00\t-\tagent\tnote\n",
        encoding="utf-8",
    )
    rows, problems = lc.load_events(path)
    assert rows == []
    assert any("sha256" in item for item in problems)

    path.write_text(
        lc.JOURNAL_HEADER
        + "\n"
        + f"{REC}\tverify\t2026-12-20T00:00:00+08:00\tsha256:{'0' * 64}\tagent\tlooks good\n",
        encoding="utf-8",
    )
    rows, problems = lc.load_events(path)
    assert rows and any("scope" in item for item in problems)


def test_append_event_roundtrip_and_time_clamp(tmp_path, monkeypatch):
    path = tmp_path / "events.tsv"
    digest = "sha256:" + "0" * 64
    monkeypatch.setattr(lc.lib, "now_stamp", lambda: "2026-12-20T01:00:00+08:00")
    first = lc.row_for(REC, "verify", lc.now_clamped([], REC), digest, "agent", NOTE)
    lc.append_event(path, first)
    rows, problems = lc.load_events(path)
    assert problems == []
    assert rows[0]["note"] == NOTE

    # A clock step backwards must not make the next row earlier for this record.
    monkeypatch.setattr(lc.lib, "now_stamp", lambda: "2026-12-19T23:00:00+08:00")
    second_at = lc.now_clamped(rows, REC)
    assert second_at == "2026-12-20T01:00:00+08:00"
    lc.append_event(path, lc.row_for(REC, "revise", second_at, "-", "agent", "reason=fix"))
    rows, problems = lc.load_events(path)
    assert problems == []
    assert [item["event"] for item in rows] == ["verify", "revise"]


def test_append_event_preserves_existing_raw_rows(tmp_path):
    path = tmp_path / "events.tsv"
    digest = "sha256:" + "0" * 64
    old = f"{REC}\tverify\t2026-12-20T00:00:00+08:00\t{digest}\tagent\t{NOTE}  \r\n"
    path.write_bytes((lc.JOURNAL_HEADER + "\r\n" + old).encode("utf-8"))
    lc.append_event(path, lc.row_for(REC, "revise", "2026-12-20T00:00:01+08:00", "-", "agent", "reason=fix"))
    with path.open("r", encoding="utf-8", newline="") as handle:
        raw = handle.read()
    assert raw.startswith(lc.JOURNAL_HEADER + "\r\n" + old)
    rows, problems = lc.load_events(path)
    assert problems == []
    assert [item["event"] for item in rows] == ["verify", "revise"]


def test_replay_reports_the_real_journal_line_after_a_malformed_row(tmp_path):
    path = tmp_path / "events.tsv"
    digest = "sha256:" + "0" * 64
    path.write_text(
        lc.JOURNAL_HEADER
        + "\n"
        + "malformed row\n"
        + f"{REC}\tverify\t2026-12-20T00:00:00+08:00\t{digest}\tagent\t{NOTE}\n"
        + f"{REC}\trevise\t2026-12-20T00:00:01+08:00\t-\tagent\treason=fix\n"
        + f"{REC}\trevise\t2026-12-20T00:00:02+08:00\t-\tagent\treason=again\n",
        encoding="utf-8",
    )
    rows, problems = lc.load_events(path)
    assert any("JRN-1" in item for item in problems)
    _states, replay_problems = lc.replay(rows)
    assert any(":5: JRN-2" in item for item in replay_problems)


def test_verify_note_requires_all_review_fields():
    assert lc.verify_note_problems(NOTE) == []
    missing = lc.verify_note_problems("scope=new; verification=done; findings=0; not_checked=none")
    assert any("cold" in item for item in missing)
    assert any("cold" in item for item in lc.verify_note_problems("looks good"))
