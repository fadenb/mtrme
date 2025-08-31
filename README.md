# MTRME

A self-contained Python web app to run mtr against the visitor’s IP with realistic progress and copy-to-clipboard.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install poetry
poetry install
```

## Run

```bash
make run
```

## Tests

```bash
make test
```

## Type check

```bash
make mypy
```

## Research note

Use GoogleSearch to verify latest dependency versions and research blocking issues.

## Reverse proxy note

Explain TRUST_PROXY_HEADERS and expected X-Forwarded-For handling.
