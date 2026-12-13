# V4/V5 increment: live change control and resilience

This additive update preserves V3. It is an independent lab, not an employer deployment. V4 introduces a restricted FRRouting adapter using Docker exec and vtysh (not Netmiko or Ansible). A pre-change hash guards against stale plans, explicit approval is required, and a failed postcheck triggers verified rollback of the interface description. The test deliberately injects a failed postcheck; it does not simulate production traffic disruption. The adapter is restricted to the disposable router service and must not be exposed as a public API. Approval is a local boolean gate, not an authenticated multi-user approval workflow. Only one operator should use the lab at a time; the hash checks do not provide distributed locking. Config hashes are evidence, not encrypted configuration backups.

## V5 increment
Five repeated runs over 1,000 synthetic configuration files, with expected policy violations and drift assertions. Timings measure local file processing, not 1,000 live routers or network throughput. Regression tests include rejected approval, stale state, invalid input, successful change, failed postcheck and failed rollback.

## Install
Upload the five Python/YAML implementation files from this patch to the root (router_change.py, test_router_change.py, enterprise_smoke.py, resilience_benchmark.py, compose.enterprise.yaml). Upload this Markdown file too. Create `.github/workflows/enterprise-ci.yml` using the contents of `enterprise-ci.yml` from this patch; do not put it at the root. Keep the original `ci.yml` unchanged. GitHub Actions runs both workflows. Only describe the live FRR test as successful after the new workflow passes. Download its `enterprise-verification` artifact for the exact results.

## Local execution
From repository root, with Python dependencies and Docker installed:

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
python resilience_benchmark.py
docker compose -f compose.enterprise.yaml up -d
python enterprise_smoke.py
docker compose -f compose.enterprise.yaml down -v
```

## Remaining engineering work
Authenticated change approval integration, encrypted backups, real SSH/Netmiko/Ansible, PostgreSQL and Redis, Grafana, redundant-path failover, security scanning and Kubernetes deployment are not implemented in this increment. Node.js action deprecation warnings from V3 may also appear here. Real enterprise production readiness requires separate environment-specific testing and controls.
