Use the following instruction to generate the project. Follow it exactly.

Title: Build a self-contained Python web app to run mtr against the visitor’s IP with realistic progress and copy-to-clipboard

Hard requirements up front:
- Order of execution is critical. Implement in the exact sequence given below.
- mtr output is not streamed. Progress cannot be derived from incremental output. Use a time-based estimate only.
- Treat pytest warnings as errors from the beginning.
- Ensure async testing works from the start.
- Provide useful debug logging in the application and tests from the start.
- Use very recent stable dependency versions. Before pinning, research with GoogleSearch to confirm current versions.

Start with these files first, in this order:

1) Makefile
- Targets:
  - run: poetry run uvicorn backend.server:create_app --factory --host 0.0.0.0 --port 9999
  - test: poetry run pytest -q
  - mypy: poetry run mypy backend
  - clean: rm -rf .pytest_cache .mypy_cache **/__pycache__ dist build
- .PHONY: run test mypy clean

2) Poetry setup: pyproject.toml
- Minimal valid metadata.
- Dependencies: fastapi, uvicorn[standard], jinja2, pydantic
- Test and dev dependencies: pytest, pytest-asyncio, anyio, httpx, mypy, types packages as needed
- Configure mypy to check the backend package strictly enough to catch common issues
- Do not create a Poetry script to run the app

3) Entry point for uvicorn reporting a dummy message
- File: backend/server.py
- Provide a FastAPI app factory create_app()
- GET / returns plain text: OK: scaffold ready
- File: main.py may exist for local debugging, but the primary run method is uvicorn with the factory
- Start command: poetry run uvicorn backend.server:create_app --factory --host 0.0.0.0 --port 9999

4) Immediate testing and type checking
- File: tests/test_smoke.py with a trivial TestClient check that GET / returns 200 and contains the dummy text
- File: pytest.ini with:
  - addopts set to: -q -W error
  - log_cli = true
  - log_cli_level = INFO
  - asyncio_mode = auto
- Run: make mypy and make test
- When successful, commit changes

Scope:
- FastAPI backend, minimal frontend, clear separation of backend and frontend
- Dependencies managed by Poetry
- Must run on Linux with mtr available in PATH
- Single-process service
- Default bind 0.0.0.0 and port 9999
- Each source file under 500 lines
- Provide .gitignore
- When encountering unclear errors or design questions, research with GoogleSearch before making assumptions

Functional requirements:
1) On GET /
- Determine client IP reliably
- Immediately start mtr against that IP in report mode with:
  - 10 cycles
  - Show ASNs
  - Show hostnames and IPs
  - Wide report format
  - Exact flags: mtr -r -c 10 -z -b -w <TARGET_IP>
- Launch the run in a background task without blocking the initial response

2) While mtr runs
- Show an HTML page that displays:
  - The detected target IP with a note about proxy header trust
  - A realistic progress bar with percent and ETA based on elapsed time only
  - Server-Sent Events for periodic progress updates
  - An optional Cancel button to terminate the process safely

3) On completion
- Replace progress with the final mtr report in a monospace block
- Provide a Copy to clipboard button using the Clipboard API
- Provide a Run again link for the current client IP

4) Error handling
- If mtr is unavailable or insufficient privileges, show a clear error banner
- If ASN data is missing, still show the report with a short note

Non-functional requirements:
- Run using: poetry run uvicorn backend.server:create_app --factory --host 0.0.0.0 --port 9999
- No database; keep in-memory state keyed by job ID
- Concurrency-safe job state
- Clean shutdown of subprocesses
- Type-annotated code and mypy clean
- Log at INFO by default and DEBUG when an environment variable such as LOG_LEVEL=DEBUG is set

Project layout:
- main.py
  - Optional debug entry if needed
- backend/
  - __init__.py
  - server.py
    - create_app(), route registration
  - jobs.py
    - Job manager and dataclasses for status, progress, process handles
  - ip_utils.py
    - Client IP extraction and validation
  - sse.py
    - SSE utilities and streaming generator
  - types.py
    - Pydantic models for SSE messages and results
- frontend/
  - templates/
    - index.html for progress UI and final report
  - static/
    - app.js for SSE, ETA, result fetch, copy-to-clipboard, cancel
    - style.css minimal styles
- tests/
  - test_smoke.py first
  - test_ip_detection.py
  - test_progress.py
  - test_app_integration.py
- pyproject.toml
  - Poetry, pytest, mypy configuration
- pytest.ini
  - Warnings as errors, log settings, asyncio mode
- .gitignore
  - Standard Python, Poetry, venv, caches, editors
- Makefile
  - run, test, mypy, clean
- README.md
  - How to set up, run, test, type-check, and how to trust proxy headers

Endpoints:
- GET /
  - Starts job and returns HTML that includes job_id
- GET /events/{job_id}
  - SSE JSON ticks: {percent, eta_seconds, status}. The stream concludes with a final `event: end` message containing the final status.
- GET /result/{job_id}
  - Returns final report text
- POST /cancel/{job_id}
  - Cancels a running job

Backend implementation details, simplified and essential only:
- Execute mtr via asyncio.create_subprocess_exec with argv list, shell=False
- Validate and sanitize the target IP before invoking mtr
- Hard timeout 120 seconds; terminate and then kill if needed
- Progress is time-based: cycles=10, interval_s=1.0, overhead_s≈2.0, percent and ETA derived from elapsed time
- Capture stdout as UTF-8 with errors=replace and present verbatim
- Structured and level-controlled logging; include job_id in log context

Frontend implementation details:
- Vanilla JS or HTMX via CDN
- Progress UI shows percent and ETA
- On completion, fetch result and render in a pre block
- Copy button uses navigator.clipboard.writeText
- Run again link re-triggers a new job

Poetry dependencies:
- Runtime: fastapi, uvicorn[standard], jinja2, pydantic
- Test and async: pytest, pytest-asyncio, anyio, httpx
- Dev: mypy and appropriate types packages
- Pin to recent stable versions after verifying with GoogleSearch

Makefile targets:
- run: poetry run uvicorn backend.server:create_app --factory --host 0.0.0.0 --port 9999
- test: poetry run pytest -q
- mypy: poetry run mypy backend
- clean: rm -rf .pytest_cache .mypy_cache **/__pycache__ dist build

README.md content:
- Setup
  python3 -m venv .venv
  source .venv/bin/activate
  pip install poetry
  poetry install
- Run
  make run
- Tests
  make test
- Type check
  make mypy
- Research note
  Use GoogleSearch to verify latest dependency versions and research blocking issues
- Reverse proxy note
  Explain TRUST_PROXY_HEADERS and expected X-Forwarded-For handling

.gitignore minimum:
- .venv/
- __pycache__/
- .mypy_cache/
- .pytest_cache/
- .coverage
- dist/
- build/
- .DS_Store
- .idea/
- .vscode/
- *.pyc

Git and commit workflow:
- Use git to evolve the project step by step
- Work mostly test-driven
- After each coherent step, run make mypy and make test
- When both are successful and free of warnings and errors, commit the changes
- Do not predefine commit messages in this document

Step-by-step implementation plan, in order:
1) Bootstrap
- Create Makefile, pyproject.toml, backend/server.py with create_app() and dummy GET / returning OK: scaffold ready, tests/test_smoke.py, pytest.ini, .gitignore, README.md skeleton
- Run make mypy and make test
- Commit

2) Minimal server
- Ensure uvicorn factory start works on 0.0.0.0:9999
- Add basic template scaffold and logging configuration with LOG_LEVEL env support
- Run tests and mypy
- Commit

3) IP utilities
- Implement ip_utils.get_client_ip with proxy header handling and validation via ipaddress
- Add unit tests for header parsing and IPv4 and IPv6 cases
- Run tests and mypy
- Commit

4) Job model and progress
- Implement jobs.py with dataclasses and time-based progress estimation helpers
- Add test_progress.py
- Run tests and mypy
- Commit

5) SSE
- Implement sse.py and /events/{job_id} streaming percent and eta_seconds per second
- Add integration test using a fake job object
- Run tests and mypy
- Commit

6) mtr runner
- Execute: mtr -r -c 10 -z -b -w <IP> via asyncio.create_subprocess_exec
- Enforce timeout and cancellation
- Mock subprocess in tests to validate behavior and output capture
- Run tests and mypy
- Commit

7) Frontend
- Implement templates/index.html, static/app.js, static/style.css for progress, ETA, result, copy button, and run again link
- Add integration test for /result/{job_id}
- Run tests and mypy
- Commit

8) Errors and polish
- Add error banners, cancel endpoint, and robust shutdown handling
- Improve logging and test debug output using caplog where relevant
- Run tests and mypy
- Commit

9) README and confirmation
- Finalize README and verify defaults to 0.0.0.0:9999 with uvicorn
- Confirm no file exceeds 500 lines and no trailing spaces
- Run tests and mypy
- Commit
- Request that the user start the application and confirm it is working once the pytest suite passes without warnings or errors

Exact deliverables:
- Full file tree
- Full source for every file
- Commands in README use Poetry, uvicorn, and Makefile
- All dates in README or comments use ISO format YYYY-MM-DD

Acceptance criteria:
- poetry install succeeds
- poetry run uvicorn backend.server:create_app --factory --host 0.0.0.0 --port 9999 serves the app
- Visiting / initiates an mtr run against the client IP and shows progress that advances over about 10 to 12 seconds, then displays the final report
- Copy button copies the exact report text to clipboard
- make test passes with mocked subprocess tests and treats warnings as errors
- make mypy passes on backend
- Logs are visible at INFO by default and at DEBUG when LOG_LEVEL=DEBUG
