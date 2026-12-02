# Runtime validation report

Generated 2026-12-02 UTC. Target: MigrateIQ local synthetic development and offline POC.

## Summary

| Tier | Result | Exit code | Evidence |
|---|---|---|---|
| Startup | PASS | 0 | Three real loopback HTTP fixtures started on random ports; authenticated `/health` returned ready; all shut down |
| Unit/integration/API | PASS | 0 | Canonical pytest: 31 passed, 0 failed, 0 skipped in 34.01 seconds |
| Browser | PASS (interactive provider check) | n/a | HTML opened via file URI; inventory search reduced to one VM; cost/review tabs visible; r2 local download links correct; zero resource requests |
| Offline golden evaluation | LOCAL_PASS | 0 | Nine deterministic checks in generated evaluation.json; all true |
| Lint | PASS | 0 | `python -m ruff check .` |
| Syntax / dependencies | PASS | 0 | compileall; pip check: no broken requirements |
| Azure/Teams live acceptance | BLOCKED | not run | Required licensed channel, project/service endpoints, approved provisioning and integration adapters unavailable |
| Human architect review | NOT PERFORMED | n/a | Scripted local approval is not human sign-off |

## Actual full demo

Latest CLI demo: 300 accepted VMs/300 dispositions, 299 measured, six planted findings,
ERP group wave 1 -> 3 and consumer wave 2 -> 4. Draft 2.844 seconds; override through
locally approved and reopened Word/Excel r2: 3.906 seconds.

Golden evaluation separately observed 2.687/3.937 seconds. Both are local timings only.
Model calls 0; paid cloud calls 0. No subscription resource was provisioned.

All amounts are illustrative synthetic prices in the offline demo. PAYG has 300 priced
compute lines; RI1/RI3 each price 149 Linux VMs and leave 151 unpriced. AHB is entirely
unpriced. All monetary workbook cells are numeric; rounded line/wave/estate subtotals
reconcile. Unknown/excluded items remain distinct from zero.

## Journeys and boundaries

- Both CSV profiles, row provenance/dispositions, duplicate and malformed variants.
- Missing utilization/dependencies, allocation-only sizing, measured-only comparison.
- Live-retail adapter contract guards: stale/ambiguous meters, units, pagination origin.
- Pricing timeout: failing stage retained, approval denied, explicit safe retry.
- 300-VM end-to-end generation with socket connection methods forbidden.
- Actual loopback HTTP intake/idempotency/status/pricing; preview/confirmation/reapproval/
  binary downloads; two concurrent isolated runs. Missing/bad credentials and malformed
  requests rejected.
- Two additional concurrent 300-VM assessments preserve separate revision identities.
- Cross-identity denial; CAS race yields exactly one confirmed override.
- Formula-like cells inert; missing citation rejected; protected-group lock conflicts visible.
- Local safety block and mocked Azure Safety block/outage contracts fail explicitly.
- Local expiry/retention deletes assessment-scoped rows; redacted telemetry excludes content.
- Exactly four local handlers exercised. Hosted Code Interpreter/agent provisioning not claimed.

## Failures found and repaired before completion

1. SQL insert arity and oversized pytest parameter IDs on Windows.
2. Nondeterministic dependency source ordering.
3. Multiple Functions triggers on one decorated function.
4. Demo lambda lint violation.
5. Generator malformed fixture initially lacked synthetic attestation; replaced with one
   invalid-allocation row retaining the flag and added disposition/manifest verification.
6. Cached retail evidence now preserves its original retrieval timestamp and refreshes
   after expiry instead of appearing newly fetched.
7. Monetary workbook cells changed from strings to numeric values; readback verifies sums.
8. Override audit now records actual before/after assignments, including propagated consumers.
9. One runtime HTTP attempt exposed Windows WinError 10053 on unauthenticated POST:
   returning before draining the body could reset the connection. Bounded body consumption
   now precedes authentication (no parsing before auth), with request size/time limits.
   The final full suite passes after this repair.

## Environment and gaps

- Python 3.11.9, Windows.
- Docker executable present; `docker info` failed because the daemon was unavailable.
- Node 22.11.0 present; integrated browser provider successfully exercised the static HTML.
- No legacy tests existed. New tests use pytest, requests, temporary SQLite/file stores,
  python-docx/openpyxl readers and an actual loopback server.
- Infrastructure tier: explicit local SQLite adapter; **not** Blob/Queue protocol fidelity.
- Browser tier: embedded browser checked static HTML; no Teams browser automation performed.
- Cloud wrappers have local contract tests only. Search sources are curated editorial
  summaries, not a live Search index; local screening is not Azure Content Safety.
- No provider-file deletion, production concurrency/SLA, model quality, service residency,
  license entitlement or clean Azure deployment proof.

```yaml
environment:
  docker: UNAVAILABLE - docker info daemon failure
  node: AVAILABLE - v22.11.0
  playwright: AVAILABLE - integrated browser provider
  infra-tier: FALLBACK(local SQLite) - approved offline development path, not cloud acceptance
  browser-tier: static HTML checked; Teams channel unverified
startup: PASS - loopback server /health readiness
integration: PASS - exit_code: 0, passed: 31, failed: 0, skipped: 0
e2e: PARTIAL - offline golden exit_code: 0; live Teams/Foundry not run
overall: NEEDS_SIGNOFF - local POC passes; live release and human review blocked
```
