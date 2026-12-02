# Development setup

Python 3.11 is required. From the workspace in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -c requirements-dev.lock -e ".[dev]"
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m pytest -q
```

`.env` contains empty cloud settings, never committed credentials. Commands default to local mode. Configure defaults in `config/assessment-defaults.json`: English-only UTF-8 interchange, 1 MiB / 1,000 row limits, synthetic attestation per row, eastus/USD/730 hours, 25% headroom, 2 vCPU/8 GiB minimum, seven-day retention.

No tests initially existed. Canonical command is `.\.venv\Scripts\python.exe -m pytest -q`; unit and SQLite/file/report integration tests use isolated temporary directories and generated data. API-only application: no browser tier. Docker executable exists but `docker info` failed (daemon unavailable); Node v22.11.0 exists. Local SQLite is an explicit development adapter, not Blob/Queue fidelity evidence. Live Azure acceptance is blocked independently of Docker. On this workstation uv direct TLS failed; pip's configured package mirror succeeded without disabling TLS verification.

Do not run `azd up` until an authorized operator approves costs and the feasibility register. `.env` is not uploaded to Azure: configure managed identities and environment settings separately. Native Teams/Copilot publication and hosted Foundry execution are not locally emulated as successful cloud integrations.
