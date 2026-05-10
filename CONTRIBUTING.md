# Contributing

Thanks for improving this AI app auth handoff kit.

## Local Checks

```bash
python -m pip install -e ".[dev]"
ruff check .
pytest -q
python scripts/generate_fixtures.py
python scripts/scan_public_boundary.py
```

## Contribution Scope

Good contributions improve local reproducibility, organization-seat behavior,
invite safety, email lifecycle records, auth handoff checks, audit events,
docs, or tests.

Keep the default quickstart local-only. Do not add credentials, raw tokens,
private email payloads, or live provider requirements to the default path.
