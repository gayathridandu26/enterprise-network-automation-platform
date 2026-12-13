# Enterprise Network Automation & Compliance Platform

Production-oriented independent engineering lab, v3. Implements a read-only configuration audit service with a separation-of-duties approval workflow. This is not a bank deployment, live Cisco/Arista integration, or proof of professional production experience.

## Architecture
```mermaid
flowchart LR
 F[Synthetic IOS-like fixtures] --> P[Bounded worker pool]
 P --> A[Policy checks and SHA-256 drift]
 A --> S[(SQLite WAL)]
 O[Operator] --> API[FastAPI]
 R[Reviewer] --> API
 API --> P
 API --> S
 API --> M[Metrics / Prometheus rules]
```

## Quick start
```sh
python -m venv .venv
# Activate the virtual environment before continuing.
python -m pip install -r requirements-dev.txt
python -m pytest -q
python demo_run.py
python generate_fixtures.py
python setup_env.py
docker compose up --build -d
```
Open http://localhost:8000/docs for authenticated API operations. Docker is optional for tests and the reproducible demo. To run without Docker, load the two `.env` values into your local shell as environment variables, then run `python -m uvicorn service:app --host 127.0.0.1 --port 8000`. Never expose this service on a public interface.

## Workflow
- Operator: `POST /audits` collects up to 2,000 local fixtures, isolates file errors, reports violations and drift, and saves a report with a unique ID.
- Reviewer: `POST /baselines/{run_id}/approve` with `{"reason":"approved lab baseline"}`. A complete compliant run is required, and stale runs are rejected. The initial generated fixtures deliberately include noncompliance; see `demo_run.py` for repair and approval.
- Either role: `GET /audits/{run_id}` retrieves persisted evidence. Reviewer: `GET /audit-log` reviews operation history. Public-to-local-only endpoints `/health/ready`, `/health/live`, `/metrics` expose health and aggregate counters.
- Baselines are immutable hash snapshots; only the active pointer changes. They are **not** restorable configuration backups. The service never pushes changes to devices.

## Verification and operations
`demo/summary.json` contains a measured 250-fixture run, explicit baseline approval and injected drift detection. Timing is local in-process API time, not real network throughput. Tests cover authorization, stale approval, drift, missing devices, collection errors, persisted reads and readiness. See [runbook](docs/operations.md) and [demo](demo/summary.json). GitHub Actions is configured to run tests and build the container; remote CI and Docker are not yet verified.

## Boundaries
Five limited IOS-like regex checks, not a vendor-complete policy parser or regulatory certification. Only synthetic files tested. Real vendor adapters, SSH host verification, credential vault, full config backup/restore, device rollback, and multi-node deployment are future integration tasks. Use only approved lab data. Do not upload employer configs or secrets. Credit actual contributors, including AI assistance, and review before publication.

## V3: reproducible deployment verification
The workflow runs on pushes, pull requests and manual dispatch. It builds and starts Docker Compose, validates Prometheus configuration, exercises authenticated HTTP endpoints, restarts the API to check persistence, verifies metrics scraping, and waits for the finding alert to fire and resolve. Evidence JSON and diagnostic logs are uploaded to the Actions run as `lab-verification`. These checks are supplied but have not yet been executed on a Docker host or GitHub runner by the authoring environment.

Run on a fresh disposable stack only (the smoke test deliberately modifies lab state):
```sh
python setup_env.py  # once, if .env does not already exist
docker compose --profile monitoring up -d --build
python deployment_smoke.py
```
The Prometheus UI is on http://localhost:9090; inspect Status > Targets and Alerts. Evidence is written into `output/`. To remove only this lab's disposable containers and database volume, use `docker compose --profile "*" down -v` from this repository. This deletes lab data. Never use these commands in employer environments.

### Local verification evidence
The V3 test suite includes a real loopback HTTP integration test that starts a separate Uvicorn process and checks readiness, authorization and Prometheus exposition content type. `demo/summary.json` reports workload results separately from test counts. See `docs/verification.md` for verified vs pending capabilities.

Local authoring run: **11 tests passed** (Python 3.13.5); see [local verification record](demo/local-verification.json). GitHub runner uses Python 3.12.
