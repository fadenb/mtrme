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

To run the application, use the following command. It will bind to `0.0.0.0:9999` by default.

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

The application determines the client IP address by prioritizing `X-Forwarded-For` and `X-Real-IP` headers, falling back to `request.client.host` if these headers are not present or invalid. If your application is behind a reverse proxy, ensure these headers are correctly configured by your proxy. You can control whether these proxy headers are trusted by setting the `TRUST_PROXY_HEADERS` environment variable to `true` or `false` (default is `false`).

---
*All dates in this document are in ISO format (YYYY-MM-DD).*