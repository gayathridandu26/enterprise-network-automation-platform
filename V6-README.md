# V6 — Distributed audit infrastructure

An independent integration lab reuses `network_audit.py` for policy evaluation. Redis Streams deliver encrypted configuration jobs to a worker, PostgreSQL stores encrypted configuration snapshots and audit outcomes, and Prometheus scrapes worker metrics. Grafana displays persisted audit counts and failed deliveries. Existing V3–V5 APIs and workflows are unchanged; this is not a migration of their SQLite database.

## Architecture
Producer → Redis Streams → Python worker → PostgreSQL; worker → Prometheus → Grafana.

## Verification
Run from repository root with Python 3.12 and Docker Compose, on a disposable machine:

```sh
python -m pip install -r v6/requirements.txt
python -m pytest v6/test_queue_lab.py -q
python v6/setup_lab.py
docker compose --env-file v6/.env -f v6/compose.yaml up -d --build
python -m v6.smoke
```

Grafana: http://localhost:13000 (admin, generated V6_GRAFANA_PASSWORD in local v6/.env); Prometheus: http://localhost:19090. Smoke is for a fresh lab; reruns require cleanup. Cleanup destroys lab volumes: `docker compose --env-file v6/.env -f v6/compose.yaml down -v --remove-orphans`.

## Evidence and limitations
Unit tests cover encryption roundtrip, wrong key, tampering, and policy evaluation. CI attempts duplicate delivery, simulated crash after commit before acknowledgement, pending message reclamation, database persistence on restart, Prometheus metric query and Grafana API checks. Runtime tests are not verified until CI passes. No live production devices, real credentials or employer configuration may be used. No TLS between lab containers, no external key management, no key rotation, no dead-letter handling, no bounded stream retention, no HA or production deployment. Redis and database bind to loopback. Never upload v6/.env; generated keys are ephemeral and losing the key prevents decryption. No Netmiko, Ansible, Kubernetes or vulnerability scanning implemented by this increment. Credit actual contributors and AI assistance accurately.
