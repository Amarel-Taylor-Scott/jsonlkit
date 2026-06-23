"""jsonlkit — a pure-stdlib Swiss-army CLI/library for JSONL/NDJSON."""

from __future__ import annotations

from .__version__ import __version__
from .core import (KeyStat, ParsedLine, Validation, apply_filter, compute_stats,
                   csv_rows, get, parse_filter, parse_jsonl, records,
                   select_record, validate)

__all__ = [
    "__version__",
    "parse_jsonl", "records", "validate", "get", "select_record",
    "parse_filter", "apply_filter", "csv_rows", "compute_stats",
    "ParsedLine", "Validation", "KeyStat",
]
