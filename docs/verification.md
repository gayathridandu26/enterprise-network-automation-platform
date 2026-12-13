# Verification and evidence

Run `python -m pytest -q` and `python demo_run.py` in this repository. A local test suite does not prove container deployment.

After upload, open Actions > Engineering and deployment verification > Run workflow (or open the automatic push run). Expand each step. Download the `lab-verification` artifact. A green run and `deployment-smoke.json` with status `passed` are evidence of Docker startup, HTTP verification, restart persistence, Prometheus scraping and alert lifecycle. Do not publish passing deployment claims if the run failed or the artifact is missing.

Local Docker: install and start Docker Desktop with Linux containers. Use a fresh stack with no existing lab database. Generate `.env` once using `python setup_env.py`; never upload that file. Start `docker compose --profile monitoring up -d --build` and run `python deployment_smoke.py`. Open the local API docs and Prometheus UI. Stop containers with `docker compose --profile "*" down`; add `-v` only to delete disposable lab database data.

The Docker tests use intentional synthetic lab changes, not employer equipment. Capture the GitHub Actions run URL, commit SHA, test logs and evidence JSON; review diagnostic logs for secrets before sharing. Update public claims only after the actual successful run.

## Authoring environment results
11 tests passed on Python 3.13.5, including separate-process loopback HTTP. Four YAML configuration files parsed successfully with PyYAML. Docker, Prometheus runtime, remote GitHub Actions and FRR runtime were unavailable here and are pending verification.
