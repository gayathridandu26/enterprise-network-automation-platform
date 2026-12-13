# Enterprise Network Automation & Compliance Platform

A production-oriented network engineering lab designed to demonstrate automated network configuration auditing, compliance validation, configuration drift detection, secure SSH automation, distributed infrastructure, observability, and Kubernetes reliability engineering.

## CI/CD Verification

[![Engineering and Deployment](https://github.com/gayathridandu26/enterprise-network-automation-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/gayathridandu26/enterprise-network-automation-platform/actions/workflows/ci.yml)

[![Enterprise Change and Resilience](https://github.com/gayathridandu26/enterprise-network-automation-platform/actions/workflows/enterprise-ci.yml/badge.svg)](https://github.com/gayathridandu26/enterprise-network-automation-platform/actions/workflows/enterprise-ci.yml)

[![Infrastructure and Recovery](https://github.com/gayathridandu26/enterprise-network-automation-platform/actions/workflows/v6-ci.yml/badge.svg)](https://github.com/gayathridandu26/enterprise-network-automation-platform/actions/workflows/v6-ci.yml)

[![SSH Automation and Security](https://github.com/gayathridandu26/enterprise-network-automation-platform/actions/workflows/v7-ci.yml/badge.svg)](https://github.com/gayathridandu26/enterprise-network-automation-platform/actions/workflows/v7-ci.yml)

[![Kubernetes Reliability](https://github.com/gayathridandu26/enterprise-network-automation-platform/actions/workflows/v8-ci.yml/badge.svg)](https://github.com/gayathridandu26/enterprise-network-automation-platform/actions/workflows/v8-ci.yml)

## Executive Overview

Enterprise networks require consistent configuration management, reliable change execution, proactive monitoring, and secure infrastructure operations.

This platform demonstrates how network engineering and DevOps practices can be combined to automate operational workflows, identify configuration inconsistencies, validate network changes, recover from failures, and enforce software security controls.

The project includes eight engineering iterations and five automated GitHub Actions verification workflows.

## Verified Engineering Results

| Metric | Measured Result |
|---|---:|
| Successful HTTP requests | 100/100 |
| HTTP request failures | 0 |
| Concurrent request workers | 8 |
| Median API latency | 14.40 ms |
| P95 API latency | 27.85 ms |
| Kubernetes pod recovery | 3.824 seconds |
| High-severity container findings | 0 |
| Critical container findings | 0 |
| Final container image size | 77.87 MB |
| Persistent storage | 1 GiB |
| Successful CI verification workflows | 5/5 |

Verification date: December 13, 2026.

Verified commit: `f0abe13`.

Results were obtained in isolated automated lab environments and should not be interpreted as commercial production SLAs.

## System Architecture

The repository contains complementary engineering labs covering application services, network automation, distributed processing, monitoring, security, and container orchestration.

```mermaid
flowchart TD
    A[Network Operations Engineer] --> B[FastAPI Audit Service]
    B --> C[Configuration Compliance Engine]
    C --> D[Audit Results and Persistent Storage]

    E[Netmiko SSH Automation] --> F[FRRouting Lab]
    G[Ansible Automation] --> F
    H[Change Validation and Rollback] --> F

    I[Distributed Audit Lab] --> J[Redis]
    I --> K[PostgreSQL]

    B --> L[Prometheus Monitoring]
    I --> L
    L --> M[Grafana]

    N[GitHub Actions] --> O[Automated Tests]
    N --> P[Docker Image Build]
    N --> Q[Trivy Security Scan]
    N --> R[Kubernetes Reliability Lab]

    R --> S[API Deployment]
    S --> T[Persistent Volume]
    S --> U[Health Probes]
    S --> V[Recovery and Rollback]
```

## Core Engineering Capabilities

### Network Automation and Compliance

- Automated configuration auditing using Python.
- Configuration drift detection and compliance validation.
- Structured audit results and persistent records.
- Repeatable testing with synthetic network configurations.
- API-based network auditing workflows.

### Network Change Management

- Live FRRouting integration in an isolated container lab.
- Automated configuration changes and validation.
- Configuration rollback verification.
- Regression testing for network change operations.
- Synthetic workload and resilience benchmarking.

### Distributed Infrastructure

- Redis-backed distributed processing lab.
- PostgreSQL-backed persistence.
- Worker recovery verification.
- Infrastructure deployment through Docker Compose.
- Operational monitoring and recovery testing.

### Secure Network Automation

- SSH-based configuration collection using Netmiko.
- Ansible automation and idempotency verification.
- FRRouting permission validation.
- Restricted access to configuration files.
- Dependency inventory and vulnerability reporting.
- Automated security verification through CI.

### Observability

- Prometheus monitoring configuration.
- Infrastructure and application metrics.
- Alerting configuration.
- Grafana-based monitoring infrastructure.
- Service health and operational diagnostics.

### Kubernetes Reliability Engineering

- Containerized application deployment into a disposable Kubernetes cluster.
- Startup, readiness, and liveness probes.
- Non-root container configuration.
- Persistent volume claims.
- CPU and memory resource configuration.
- Automated pod replacement and recovery.
- Failed release detection and deployment rollback.
- Concurrent HTTP request testing.
- Container vulnerability scanning.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| API Development | FastAPI, Uvicorn |
| Network Automation | Netmiko, Ansible |
| Routing Infrastructure | FRRouting |
| Databases | PostgreSQL, SQLite |
| Distributed Processing | Redis |
| Containerization | Docker, Docker Compose |
| Orchestration | Kubernetes, kind |
| Monitoring | Prometheus, Grafana |
| Security | Trivy, SSH, Linux permissions |
| Testing | Pytest, integration tests, smoke tests |
| CI/CD | GitHub Actions |
| Operating System | Linux, Alpine |

## Engineering Evolution

| Version | Engineering Milestone |
|---|---|
| V1 | Core network automation |
| V2 | Configuration compliance and validation |
| V3 | Containerized API, monitoring, and deployment verification |
| V4 | Live network configuration management and rollback |
| V5 | Performance and resilience benchmarking |
| V6 | Distributed infrastructure and recovery verification |
| V7 | SSH automation, Ansible, and security verification |
| V8 | Kubernetes reliability and container security remediation |

## Kubernetes Failure Recovery

The Kubernetes verification workflow evaluates application behavior during controlled infrastructure and deployment failures.

### Pod Failure Simulation

1. Deploy the network auditing service.
2. Execute authenticated API requests.
3. Generate persistent audit records.
4. Delete the application pod.
5. Allow Kubernetes to create a replacement pod.
6. Verify application readiness.
7. Confirm that audit records remain available.

Measured pod recovery time: **3.824 seconds**.

Persistent audit data after recovery: **Verified**.

### Failed Release and Rollback

A deliberately invalid container image is introduced into the deployment.

The verification workflow checks that the invalid release fails, restores the previous working deployment, and validates persistent application data.

| Reliability Check | Result |
|---|---|
| Invalid release rejected | Passed |
| Deployment rollback | Passed |
| Audit data after rollback | Passed |
| Application recovery | Passed |

## Performance Benchmarking

The application was tested using 100 HTTP requests with eight concurrent workers.

| Benchmark | Result |
|---|---:|
| Total requests | 100 |
| Failed requests | 0 |
| Successful requests | 100 |
| Success rate | 100% |
| Median response latency | 14.40 ms |
| P95 response latency | 27.85 ms |

These measurements represent a bounded synthetic workload executed in the automated Kubernetes lab.

## Security Engineering Case Study

The initial container vulnerability scan detected 58 high-severity package-level findings.

The remediation process involved operating system security updates, Python dependency upgrades, and migration to a minimal Alpine-based container.

| Remediation Stage | High-Severity Findings |
|---|---:|
| Original Debian container | 58 |
| After operating system patches | 49 |
| Final Alpine container | 0 |

The final scan reported zero high-severity and zero critical findings under the configured scanning policy.

The strict vulnerability gate remained enabled throughout remediation.

### Final Container Environment

- Alpine Linux 3.25.0
- Python 3.12.16
- Non-root application user
- Application health checks
- Container size: 77.87 MB

Security scan results are specific to the scanned image, vulnerability database, and verification date.

## Automated CI/CD Pipeline

Five independent GitHub Actions workflows provide reproducible engineering verification.

| Workflow | Verification Scope |
|---|---|
| Engineering and Deployment | Unit tests, API integration, Docker deployment, monitoring |
| Enterprise Change and Resilience | Live routing, regression, rollback, benchmarking |
| V6 Infrastructure and Recovery | Distributed services and recovery |
| V7 SSH Automation and Security | SSH collection, Ansible, dependency security reporting |
| V8 Kubernetes Reliability | Kubernetes deployment, recovery, persistence, rollback, image scanning |

All five workflows passed on verified commit `f0abe13`.

Verification reports and diagnostics are available through GitHub Actions workflow artifacts, subject to artifact retention.

## Repository Structure

```text
enterprise-network-automation-platform/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       ├── enterprise-ci.yml
│       ├── v6-ci.yml
│       ├── v7-ci.yml
│       └── v8-ci.yml
├── demo/
├── docs/
├── monitoring/
├── v6/
├── v7/
├── v8/
│   ├── kubernetes.yaml
│   └── verify_cluster.py
├── Dockerfile
├── compose.yaml
├── compose.enterprise.yaml
├── network_audit.py
├── service.py
├── router_change.py
├── resilience_benchmark.py
├── deployment_smoke.py
├── enterprise_smoke.py
├── requirements.txt
├── requirements-dev.txt
├── ENTERPRISE-UPGRADE.md
├── V6-README.md
├── V8-README.md
└── README.md
```

## Getting Started

### Prerequisites

- Git
- Python 3.12
- Docker with Docker Compose
- kubectl and kind for Kubernetes verification

### Clone the Repository

```bash
git clone https://github.com/gayathridandu26/enterprise-network-automation-platform.git

cd enterprise-network-automation-platform
```

### Install Python Dependencies

```bash
python -m pip install -r requirements-dev.txt
```

### Run Core Regression Tests

```bash
python -m pytest test_network_audit.py test_service.py test_http_transport.py test_router_change.py -v
```

Version-specific tests use isolated dependency environments. Refer to their respective workflow definitions.

### Build the Application Container

```bash
docker build -t network-audit:local .
```

### Verify Infrastructure

Review the environment configuration and operational documentation before starting services.

```bash
docker compose config
docker compose up --build -d
docker compose ps
```

Stop the local services when verification is complete:

```bash
docker compose down
```

### Run Kubernetes Verification

Open the repository's GitHub Actions tab and select:

**V8 Kubernetes reliability verification**

Select Run workflow to execute the automated cluster deployment, reliability tests, security scan, evidence collection, and cleanup.

## Documentation

- [Operational Guide](docs/operations.md)
- [Verification Guide](docs/verification.md)
- [Enterprise Upgrade](ENTERPRISE-UPGRADE.md)
- [Distributed Infrastructure](V6-README.md)
- [Kubernetes Reliability](V8-README.md)
- [GitHub Actions Verification](https://github.com/gayathridandu26/enterprise-network-automation-platform/actions)

## Engineering Practices

- Infrastructure automation.
- Configuration compliance.
- Regression testing.
- Isolated integration environments.
- Least-privilege access.
- Secure container configuration.
- Automated failure recovery.
- Deployment rollback.
- Persistent data validation.
- Vulnerability remediation.
- Reproducible verification evidence.

## Scope and Limitations

This repository is an independent, production-oriented engineering portfolio project.

Testing uses isolated lab infrastructure and synthetic workloads rather than employer or customer networks.

The Kubernetes application uses a single-replica architecture. Multi-node high availability, zero-downtime deployments, sustained production-scale traffic, and production disaster recovery have not been established.

The measured results demonstrate verified laboratory behavior, not guaranteed production availability or security.

## Portfolio

This project demonstrates practical engineering capabilities relevant to:

- Network Engineering
- Network Automation Engineering
- Network Reliability Engineering
- Infrastructure Engineering
- DevOps Engineering
- Site Reliability Engineering

## Project Maintainer

**Gayathri Dandu**

GitHub: [gayathridandu26](https://github.com/gayathridandu26)
