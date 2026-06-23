# Changelog

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-06-22

### Added
- JSONL/NDJSON parsing with per-line validity tracking.
- Dotpath access into nested dicts (by key) and lists (by index).
- Commands: validate, head, select, filter (==/!=/>/</>=/<=/contains), to-csv,
  stats (per-key presence % + type distribution).
- `jsonlkit` CLI with stdin (`-`) support. Pure stdlib (json/csv/argparse).
- 9 offline tests + CI.
