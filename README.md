# 🧰 jsonlkit

[![CI](https://github.com/Amarel-Taylor-Scott/jsonlkit/actions/workflows/ci.yml/badge.svg)](https://github.com/Amarel-Taylor-Scott/jsonlkit/actions/workflows/ci.yml)
![python](https://img.shields.io/badge/python-3.10%2B-blue)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**A Swiss-army CLI for JSONL / NDJSON — validate, peek, project, filter, CSV, stats.**

JSONL is everywhere — ML datasets, model outputs, logs, event streams. `jsonlkit`
gives you the small set of operations you keep reaching for, all over **dotpaths**
into nested data, with **zero dependencies** (pure stdlib).

## Install

```bash
pip install -e .
```

## Commands

```bash
jsonlkit validate data.jsonl                 # count valid/invalid lines (+ first error)
jsonlkit head data.jsonl -n 5                # first N records
jsonlkit select id,user.name data.jsonl      # project nested fields -> JSONL
jsonlkit filter "user.age>30" data.jsonl     # keep matching records
jsonlkit filter "tags contains gpu" data.jsonl
jsonlkit to-csv data.jsonl --fields id,user.name,user.age
jsonlkit stats data.jsonl                    # per-key presence % + type distribution
cat data.jsonl | jsonlkit select id -        # '-' reads stdin
```

Examples on `examples/sample.jsonl`:

```text
$ jsonlkit validate examples/sample.jsonl
lines:   5
valid:   4
invalid: 1
first error: line 4: Expecting property name enclosed in double quotes ...

$ jsonlkit filter "user.age>30" examples/sample.jsonl
{"id": 3, "user": {"name": "carol", "age": 40}, "tags": ["a"]}

$ jsonlkit to-csv examples/sample.jsonl --fields id,user.name,user.age
id,user.name,user.age
1,alice,30
5,dave,

$ jsonlkit stats examples/sample.jsonl
records: 4
id    present 100.0%  [int:4]
user  present 100.0%  [dict:4]
tags  present 100.0%  [list:4]
```

## Dotpaths

A dotpath walks nested **dicts by key** and **lists by integer index**:

- `user.name` → `record["user"]["name"]`
- `items.0.id` → `record["items"][0]["id"]`
- negative indices work (`tags.-1`); missing paths resolve to `null`.

## Filter operators

`==`, `!=`, `>`, `<`, `>=`, `<=`, and `contains`. Numeric comparisons coerce both
sides to numbers when possible (else compare as strings). `contains` does
substring match on strings and membership on lists. Records missing the path are
excluded.

## Use it as a library

```python
from jsonlkit import parse_jsonl, records, get, apply_filter, compute_stats

recs = records(parse_jsonl(open("data.jsonl", encoding="utf-8").read()))
adults = [r for r in recs if apply_filter(r, "user.age", ">=", "18")]
for s in compute_stats(recs):
    print(s.key, s.present_pct, s.types)
```

## License

[MIT](LICENSE) © Amarel Taylor Scott.
