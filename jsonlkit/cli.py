"""jsonlkit CLI — validate / head / select / filter / to-csv / stats for JSONL."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from .__version__ import __version__
from . import core


def _read(path: str) -> str:
    return sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")


def _emit_jsonl(objs) -> None:
    for o in objs:
        print(json.dumps(o, ensure_ascii=False))


def cmd_validate(args: argparse.Namespace) -> int:
    parsed = core.parse_jsonl(_read(args.input))
    v = core.validate(parsed)
    print(f"lines:   {v.total}")
    print(f"valid:   {v.valid}")
    print(f"invalid: {v.invalid}")
    if v.invalid:
        print(f"first error: line {v.first_error_line}: {v.first_error}")
    return 0 if v.invalid == 0 else 1


def cmd_head(args: argparse.Namespace) -> int:
    recs = core.records(core.parse_jsonl(_read(args.input)))
    _emit_jsonl(recs[: args.n])
    return 0


def cmd_select(args: argparse.Namespace) -> int:
    paths = [p.strip() for p in args.fields.split(",") if p.strip()]
    recs = core.records(core.parse_jsonl(_read(args.input)))
    _emit_jsonl(core.select_record(r, paths) for r in recs)
    return 0


def cmd_filter(args: argparse.Namespace) -> int:
    try:
        path, op, value = core.parse_filter(args.expr)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    recs = core.records(core.parse_jsonl(_read(args.input)))
    _emit_jsonl(r for r in recs if core.apply_filter(r, path, op, value))
    return 0


def cmd_to_csv(args: argparse.Namespace) -> int:
    fields = [f.strip() for f in args.fields.split(",")] if args.fields else None
    recs = core.records(core.parse_jsonl(_read(args.input)))
    header, rows = core.csv_rows(recs, fields)
    w = csv.writer(sys.stdout)
    w.writerow(header)
    for row in rows:
        w.writerow(row)
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    recs = core.records(core.parse_jsonl(_read(args.input)))
    stats = core.compute_stats(recs)
    print(f"records: {len(recs)}")
    if not stats:
        return 0
    width = max(len(s.key) for s in stats)
    for s in stats:
        types = ", ".join(f"{t}:{n}" for t, n in sorted(s.types.items()))
        print(f"{s.key.ljust(width)}  present {s.present_pct:>5}%  [{types}]")
    return 0


def cmd_version(_: argparse.Namespace) -> int:
    print(f"jsonlkit {__version__}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="jsonlkit", description="Swiss-army CLI for JSONL/NDJSON")
    p.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command")

    pv = sub.add_parser("validate", help="Count valid/invalid JSON lines")
    pv.add_argument("input", nargs="?", default="-")
    pv.set_defaults(func=cmd_validate)

    ph = sub.add_parser("head", help="Print the first N records")
    ph.add_argument("input", nargs="?", default="-")
    ph.add_argument("-n", type=int, default=10)
    ph.set_defaults(func=cmd_head)

    ps = sub.add_parser("select", help="Project nested fields by dotpath (a,b.c) -> JSONL")
    ps.add_argument("fields")
    ps.add_argument("input", nargs="?", default="-")
    ps.set_defaults(func=cmd_select)

    pf = sub.add_parser("filter", help="Keep matching records, e.g. 'user.age>30' or 'tags contains x'")
    pf.add_argument("expr")
    pf.add_argument("input", nargs="?", default="-")
    pf.set_defaults(func=cmd_filter)

    pc = sub.add_parser("to-csv", help="Flatten dotpaths to CSV")
    pc.add_argument("input", nargs="?", default="-")
    pc.add_argument("--fields", default="", help="Comma-separated dotpaths (default: top-level keys)")
    pc.set_defaults(func=cmd_to_csv)

    pt = sub.add_parser("stats", help="Per-key presence % and type distribution")
    pt.add_argument("input", nargs="?", default="-")
    pt.set_defaults(func=cmd_stats)

    sub.add_parser("version", help="Print version").set_defaults(func=cmd_version)
    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if not getattr(args, "command", None):
        parser.print_help()
        sys.exit(0)
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
