# MigrateIQ

Synthetic-only, advisory migration assessment development project.

**Working now:** a connection-free 300-VM POC with an HTML walkthrough, deterministic
assessment, illustrative prices, ERP override/reapproval, Word business case and Excel plan.

**Not a completed Azure product:** live Teams/Copilot publication, hosted Foundry execution,
Blob/Queue orchestration, Search, cloud identity/safety integration and full deployment remain
blocked. No cloud resources were created. See [feasibility](docs/feasibility.md) and
[acceptance evidence](docs/acceptance.md); unchecked [tasks](task.md) are not claimed complete.

## Run the offline demo

One-time dependency installation requires a package source. After installation, the demo
itself needs **no internet, Azure connection, credentials, API server, Docker, or `.env`**.
Use Python 3.11 in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -c requirements-dev.lock -e ".[dev]"
.\.venv\Scripts\python.exe -m migrateiq.demo
```

Open the printed `demo.html` path in your browser. The four tabs show intake, strategies/risks,
waves/costs, and the confirmed ERP change with Word/Excel r2 downloads. Files are in a unique
`artifacts\offline-demo\run-*` directory. Every price is labeled **illustrative synthetic**,
not an Azure quote. Approval is scripted local POC approval, not human sign-off.

## Validate

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe scripts\evaluate_assessment.py
```

The test suite includes a 300-VM demo with networking explicitly forbidden, three actual
loopback HTTP journeys, negative cases and concurrent runs. Evaluation writes JSON,
HTML, Word and Excel to a unique ignored output folder.

## Optional local HTTP API

```powershell
$env:MIGRATEIQ_LOCAL_TOKEN = [guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')
.\.venv\Scripts\python.exe -m migrateiq.server --port 7071
```

Bind address is loopback only; requests require `Authorization: Bearer <local token>`.
This is a single local test identity, **not Entra auth and not a Teams backend**.
Never deploy this local identity mode publicly.

## Azure handoff

An ignored `.env` with empty cloud fields was created for you. If recreating:

```powershell
Copy-Item .env.example .env
```

Fill endpoints, audience/client/tenant references and resource URLs using managed identity
where supported; do not paste secrets into chat. Follow [setup](docs/setup.md),
[operations](docs/operations.md), and [Copilot publication](copilot/README.md).
Environment values alone do not enable missing adapters. The Bicep template is a private
storage foundation only, **not** a deployable complete product. Provisioning requires
explicit operator approval and a budget.

## Guides

- [Demo walkthrough](docs/demo.md)
- [CSV formats](docs/input-formats.md)
- [Assumptions and local deviations](ASSUMPTIONS.md)
- [Pilot and roadmap](docs/pilot-and-roadmap.md)
- [Runtime validation](docs/runtime-validation-report.md)

No workload migration, customer messaging, real-data intake, license entitlement decision,
TCO/ROI promise, production SLA, or service-residency guarantee is included.
