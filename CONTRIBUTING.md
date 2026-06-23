# Contributing

Thanks for helping improve **jsonlkit**!

## Dev setup

```bash
pip install -e ".[dev]"
pytest -q                    # runs fully offline on a bundled JSONL fixture
```

## Where things live

- **Core ops (parse, dotpath, select/filter/csv/stats)** -> `jsonlkit/core.py`
- **CLI** -> `jsonlkit/cli.py`

Keep it **dependency-free** (json + csv + argparse). New operators/commands come
with tests on the fixture.

## Quality bar

- Add/extend tests in `tests/`; `pytest -q` passes.
- `python -m compileall jsonlkit` is clean.
