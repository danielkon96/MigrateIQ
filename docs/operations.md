# Operations and cloud activation handoff

## Local modes

`MIGRATEIQ_MODE` selects `synthetic` or `cloud` (see README and `.env.example`; legacy value
`local` is treated as `synthetic`). `python -m migrateiq.preflight [--live]` validates the
selected mode. Cloud mode wires live retail pricing, Entra token validation (401 for missing
or invalid tokens, 403 for denied access) and Azure Content Safety; none of that has been run
against a real tenant. Storage, queue, Foundry, Search and telemetry settings are recorded
only. `python -m migrateiq.showcase` and `python -m migrateiq.demo` never connect.

`python -m migrateiq.demo` is a deterministic, connection-free POC. It does not read `.env`,
authenticate to Azure, probe missing services or print expected connection errors. Rates are
invented, tagged `illustrative-synthetic`, and never substitute for failed live retrieval.

`python -m migrateiq.server` is an optional loopback HTTP development service. A random
24+-character `MIGRATEIQ_LOCAL_TOKEN` maps only to `local:architect`. It is not a production
authentication scheme. The application service uses an explicitly supplied `Principal`
and enforces that owner's assessment scope on every operation.

Functions local entry points register root intake, scoped actions and health. Core Tools
was not installed/tested here; use the tested loopback server without Azure dependencies.
Non-local Functions activation fails closed with a feasibility message, not mock success.

## API contract

All paths below are relative to the local server root (Functions adds `/api`).
Send JSON, except GET. Include the local bearer token on every call.

| Method / path | Body / behavior |
|---|---|
| GET `/health` | Authenticated local readiness |
| POST `/assessments` | `inventory_base64`, optional `dependencies_base64`, `profile`, `idempotency_key`; returns assessment ID |
| GET `/assessments/{id}/status` | Stage status, durations, attempts, current/approved revisions, expiry |
| POST `/assessments/{id}/run` | Explicit synchronous local worker; runs pending stages only |
| GET `/assessments/{id}/review` | Completed revision including evidence, risks, targets, limitations |
| GET `/assessments/{id}/pricing` | Persisted rates and complete/incomplete subtotals |
| POST `/assessments/{id}/preview` | `revision`, `change`: `{kind,workloads,value,reason}` |
| POST `/assessments/{id}/confirm` | Server-issued `token`; atomic single-use CAS; new revision queued |
| POST `/assessments/{id}/approve` | Exact current `revision`; local human/API action required |
| POST `/assessments/{id}/download` | `revision`, `format`: docx/xlsx, `final`: true/false; returns binary |

`kind`: wave (integer 1..100, protected group expands), strategy (one of six-R), target
(supported SKU satisfying resources), assumptions (empty workload list and object value).
Preview lasts ten minutes. Confirmation invalidates approval immediately; run the new
revision then reapprove. No customer auto-messaging exists. Downloaded copies cannot be
revoked; operators must not distribute superseded files.

## Recovery and concurrency

Duplicate `(owner,idempotency_key)` returns the original run only if input/config hashes
match; changed input with the same key is rejected. Revisions are immutable. SQLite
transactions provide optimistic concurrency and separate assessment state. Stage
checkpoints allow explicit retry; after three stage attempts, correct the root cause and
start a new run/key. Never reset state manually to hide errors.

Five-minute leases prevent simultaneous local workers. Local timeout detection occurs
after helper return (cooperative budget, not process preemption); a production queue
worker needs a proven host timeout, lease renewal, poison-message handling and visibility
policy. Do not claim production durability or throughput from this adapter.

Pricing outages fail the stage and preserve completed stages; no automatic synthetic
fallback. Missing uniquely matched meters are explicit unpriced values. Date/ambiguity/unit
checks reject unsupported evidence. Retail cache lasts only for the provider instance;
the revision retains raw matched meters and timestamps. Refresh stale runs through a new
revision/assessment rather than reusing stale approved estimates.

## Azure prerequisites to supply locally

Use the ignored `.env` (template `.env.example`):

- Subscription/tenant: approved sandbox only, selected region, cost envelope and budget alert.
- Entra API audience, delegated `Assessment.Access`, approved connector client IDs, architect
  access policy. Validate signature, issuer, tenant, audience, expiry and client allowlist.
- Private Storage account URL and queue URL. Managed identity scoped to the assessment
  container and queue, not subscription Contributor. Revisions/artifacts require immutable
  paths plus ETag conditional pointer changes.
- Foundry project endpoint and model deployment; confirm selected API version, model/region
  availability, quota, Code Interpreter limits/file staging and deletion.
- Search endpoint/index with governed passages, versions/retrieval timestamps and appropriate
  Search Index Data Reader/Contributor role separation.
- Azure Content Safety endpoint and authorized service credential (managed identity).
  Check both inputs and outputs, reject provider failures and malformed responses.
- Application Insights connection string via application settings; redact raw content,
  prompts, tokens and inventory values.
- Copilot Studio environment/license, Teams test user and supported OAuth connector handoff.

Existing Entra and Azure Safety wrappers are unverified against the selected environment.
`BlobArchive` is only an immutable staging primitive, not a complete cloud store.
`agent/provision.py` is a logical four-tool contract, not a Foundry API provisioner.
Search indexing script currently validates local editorial guidance only.

**Remaining implementation before live testing:** production Blob state/ETag and Queue
adapters, identity propagation into HTTP actions, hosted Foundry client/tool/file workflow,
real Search ingestion/retrieval, service safety wiring, scoped provider deletion, complete
Functions/Foundry/Search/telemetry/RBAC infrastructure, and a real exported Copilot solution.
Supplying `.env` values enables follow-up integration work, not an already finished product.

Do not grant workload-management permissions. Do not configure tools for arbitrary
code, arbitrary URLs/paths, VM deployment, migration execution or external customer messages.
Require explicit operator approval before `azd provision` or any billable action.
The checked-in Bicep/azd assets provision **storage foundation only** and are not live-validated.

## Retention and safe cleanup

Local run inputs, revisions, checkpoints, preview tokens and artifacts in SQLite expire
after seven days. The cleanup helper deletes only known expired assessment rows:

```powershell
@'
from datetime import datetime, timezone
from pathlib import Path
from migrateiq.storage import Store
from migrateiq.retention import cleanup
print(cleanup(Store(Path(".migrateiq") / "assessments.db"), datetime.now(timezone.utc)))
'@ | .\.venv\Scripts\python.exe -
```

POC exports/samples in a demo folder are operator-owned downloaded copies, not covered by
database deletion. They are synthetic only. Remove only the specific `artifacts\...\run-ID`
folder you created, after closing documents. Never recursively delete the workspace,
shared storage account, shared resource group or a wildcard-selected tree.

Azure lifecycle policy is scoped to the assessment container prefix, not every blob.
Before real data, add and verify deletion of Foundry files/threads, Search evidence,
Blob versions/snapshots/soft-deleted objects, queue payloads and service traces. Service
retention may outlive application expiry; disclose and obtain governance approval.
Current cleanup does not claim secure physical erasure of SQLite free pages/backups.

## Teardown / production gaps

No cloud resources were created by this implementation, so no cloud teardown is needed.
After a future approved deployment, inventory resource IDs from that deployment and
delete only confirmed dedicated resources; never blindly delete a shared group.

Production needs private networking, secret rotation, delegated authorization testing,
hosted tool isolation, service retention/data-processing review, quota/cost budgets,
load tests and recovery drills, monitoring/alerts, partner consent and human architect
sign-off. No real-data pilot until these gates pass.
