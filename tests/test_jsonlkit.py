"""Offline tests — parsing, dotpath, select/filter/csv/stats. No network."""

from __future__ import annotations

from pathlib import Path

from jsonlkit import (apply_filter, compute_stats, csv_rows, get, parse_filter,
                      parse_jsonl, records, select_record, validate)

JSONL = (Path(__file__).resolve().parent.parent / "examples" / "sample.jsonl").read_text(encoding="utf-8")


def test_validate_counts():
    v = validate(parse_jsonl(JSONL))
    assert v.total == 5
    assert v.valid == 4
    assert v.invalid == 1
    assert v.first_error_line == 4


def test_records_skips_invalid():
    recs = records(parse_jsonl(JSONL))
    assert len(recs) == 4
    assert recs[0]["id"] == 1


def test_get_dotpath():
    rec = records(parse_jsonl(JSONL))[0]
    assert get(rec, "user.name") == (True, "alice")
    assert get(rec, "tags.1") == (True, "b")
    assert get(rec, "user.missing") == (False, None)
    assert get(rec, "tags.9") == (False, None)


def test_select_projects_nested():
    rec = records(parse_jsonl(JSONL))[0]
    out = select_record(rec, ["id", "user.name", "user.missing"])
    assert out == {"id": 1, "user.name": "alice", "user.missing": None}


def test_parse_filter():
    assert parse_filter("user.age>30") == ("user.age", ">", "30")
    assert parse_filter("user.name==bob") == ("user.name", "==", "bob")
    assert parse_filter("tags contains a") == ("tags", "contains", "a")


def test_filter_numeric_and_contains():
    recs = records(parse_jsonl(JSONL))
    older = [r for r in recs if apply_filter(r, "user.age", ">", "30")]
    assert [r["id"] for r in older] == [3]                 # carol (40); dave has no age
    tagged = [r for r in recs if apply_filter(r, "tags", "contains", "a")]
    assert {r["id"] for r in tagged} == {1, 3}


def test_filter_eq_missing_excluded():
    recs = records(parse_jsonl(JSONL))
    got = [r for r in recs if apply_filter(r, "user.name", "==", "dave")]
    assert [r["id"] for r in got] == [5]


def test_to_csv():
    recs = records(parse_jsonl(JSONL))
    header, rows = csv_rows(recs, ["id", "user.name", "tags"])
    assert header == ["id", "user.name", "tags"]
    assert rows[0][0] == "1" and rows[0][1] == "alice"
    assert rows[0][2] == '["a", "b"]'   # list flattened to JSON


def test_stats_present_pct():
    recs = records(parse_jsonl(JSONL))
    stats = {s.key: s for s in compute_stats(recs)}
    assert stats["id"].present_pct == 100.0
    assert stats["user"].present_pct == 100.0
    assert "dict" in stats["user"].types
