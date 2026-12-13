# V8 — Kubernetes reliability lab

Deploys the existing V3 FastAPI application, not a dummy service. The original SQLite application is single replica with a persistent volume and Recreate strategy to avoid divergent state. This is not a zero-downtime rolling release or a highly available deployment. V6 PostgreSQL is a separate integration lab.

## Verification
The workflow creates a disposable kind cluster, builds the existing root Dockerfile, creates temporary credentials, deploys a restricted non-root workload, verifies unauthorized access rejection and runs an authenticated audit of 250 synthetic configurations. It measures 100 readiness requests at concurrency 8, deletes the pod, verifies the audit survives recovery, deliberately deploys a nonexistent image, rolls back, and checks the audit again. Trivy scans the API image for HIGH and CRITICAL vulnerabilities and fails on findings. Download the v8-verification artifact for actual measurements. No runtime results are claimed before CI passes.

## Security and limitations
No credentials are committed. The pod has restricted Pod Security, no service account token, dropped capabilities, read-only root filesystem and resource limits. A NetworkPolicy is supplied; standard kind networking does not enforce it, so it is not verified. Single-node kind and local PVC do not demonstrate multi-node or storage disaster recovery. Vulnerability scanning is not proof of absence of vulnerabilities. The load test exercises readiness, not full concurrent audits.

## Upload
Upload the entire v8 folder and this README to the root; copy v8-ci.yml into .github/workflows/v8-ci.yml. Existing workflows remain unchanged. Review on a feature branch before merging. For local execution, use a disposable kind cluster with Docker and kubectl and follow the workflow commands. Never point this workflow at a production cluster.
