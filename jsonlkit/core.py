"""Core JSONL operations — parsing, dotpath access, select/filter/csv/stats.

Pure-stdlib. A *dotpath* walks nested dicts by key and lists by integer index,
e.g. ``user.name`` or ``items.0.id``.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Any

_FILTER = re.compile(r"^(.*?)(==|!=|>=|<=|>|<)(.*)$")
_MISSING = object()


@dataclass
class ParsedLine:
    lineno: int
    ok: bool
    value: Any = None
    error: str = ""


@dataclass
class Validation:
    total: int
    valid: int
    invalid: int
    first_error_line: int | None = None
    first_error: str = ""


def parse_jsonl(text: str) -> list[ParsedLine]:
    out: list[ParsedLine] = []
    for i, raw in enumerate(text.splitlines(), 1):
        if raw.strip() == "":
            continue
        try:
            out.append(ParsedLine(i, True, json.loads(raw)))
        except json.JSONDecodeError as exc:
            out.append(ParsedLine(i, False, None, str(exc)))
    return out


def records(parsed: list[ParsedLine]) -> list[Any]:
    return [p.value for p in parsed if p.ok]


def validate(parsed: list[ParsedLine]) -> Validation:
    valid = sum(1 for p in parsed if p.ok)
    bad = [p for p in parsed if not p.ok]
    v = Validation(total=len(parsed), valid=valid, invalid=len(bad))
    if bad:
        v.first_error_line = bad[0].lineno
        v.first_error = bad[0].error
    return v


def get(obj: Any, dotpath: str) -> tuple[bool, Any]:
    cur = obj
    for part in dotpath.split("."):
        if isinstance(cur, dict):
            if part in cur:
                cur = cur[part]
            else:
                return False, None
        elif isinstance(cur, list):
            try:
                idx = int(part)
            except ValueError:
                return False, None
            if -len(cur) <= idx < len(cur):
                cur = cur[idx]
            else:
                return False, None
        else:
            return False, None
    return True, cur


def select_record(record: Any, paths: list[str]) -> dict:
    out = {}
    for p in paths:
        found, val = get(record, p)
        out[p] = val if found else None
    return out


def _coerce(s: str) -> Any:
    low = s.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    if low == "null":
        return None
    for cast in (int, float):
        try:
            return cast(s)
        except ValueError:
            continue
    return s


def parse_filter(expr: str) -> tuple[str, str, str]:
    if " contains " in expr:
        path, _, value = expr.partition(" contains ")
        return path.strip(), "contains", value.strip()
    m = _FILTER.match(expr)
    if not m:
        raise ValueError(f"could not parse filter {expr!r}")
    return m.group(1).strip(), m.group(2), m.group(3).strip()


def apply_filter(record: Any, path: str, op: str, raw: str) -> bool:
    found, left = get(record, path)
    if not found:
        return False
    if op == "contains":
        if isinstance(left, list):
            return any(raw == str(x) or raw.lower() in str(x).lower() for x in left)
        return raw.lower() in str(left).lower()
    right = _coerce(raw)
    if op == "==":
        return left == right
    if op == "!=":
        return left != right
    try:
        l: Any = float(left)
        r: Any = float(right)
    except (TypeError, ValueError):
        l, r = str(left), str(right)
    return {">": l > r, "<": l < r, ">=": l >= r, "<=": l <= r}[op]


def _stringify(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def csv_rows(records_list: list[Any], fields: list[str] | None) -> tuple[list[str], list[list[str]]]:
    if not fields:
        keys: list[str] = []
        seen = set()
        for r in records_list:
            if isinstance(r, dict):
                for k in r:
                    if k not in seen:
                        seen.add(k)
                        keys.append(k)
        fields = keys
    rows = []
    for r in records_list:
        rows.append([_stringify(get(r, f)[1] if get(r, f)[0] else None) for f in fields])
    return fields, rows


def _jtype(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, int):
        return "int"
    if isinstance(value, float):
        return "float"
    if isinstance(value, str):
        return "str"
    if isinstance(value, list):
        return "list"
    return "dict"


@dataclass
class KeyStat:
    key: str
    present: int
    present_pct: float
    types: dict[str, int] = field(default_factory=dict)


def compute_stats(records_list: list[Any]) -> list[KeyStat]:
    total = len(records_list)
    counts: dict[str, int] = {}
    types: dict[str, Counter] = {}
    order: list[str] = []
    for r in records_list:
        if not isinstance(r, dict):
            continue
        for k, v in r.items():
            if k not in counts:
                counts[k] = 0
                types[k] = Counter()
                order.append(k)
            counts[k] += 1
            types[k][_jtype(v)] += 1
    out = []
    for k in order:
        pct = round(100 * counts[k] / total, 1) if total else 0.0
        out.append(KeyStat(k, counts[k], pct, dict(types[k])))
    return out
