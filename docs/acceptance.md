# Acceptance evidence

This is **local synthetic development evidence**, not a live Azure/Teams release sign-off.
Cloud prerequisites in feasibility remain NO-GO. Checkboxes in task.md mark independently
verified implementation outputs only; parent live deployment gates remain unsatisfied.

## Phase evidence

| Phase | Command | Actual outcome |
|---|---|---|
| 1 | `.venv\Scripts\python.exe -m pytest -q`; `-m ruff check .` | 1 passed; lint passed; Functions health import works |
| 2 | same test/lint commands | 11 passed; lint passed; both 300-row profiles reconcile, explicit malformed/duplicate/encoding/limit rejection, CAS race, failed-stage resumption, citation/safety denial, telemetry redaction and local expiry |
| 2 | generator; `scripts\index_guidance.py --validate` | generated synthetic fixtures; 5 local curated evidence records validated; Azure indexing false |
| 3 | canonical pytest/lint | 14 passed; lint passed. 300 cited provisional strategies; planted lifecycle/SQL/measured-oversizing/coupling findings; deterministic protected groups, lock conflicts and four-tool rejection verified. Fixed evidence ordering exposed by reversed-edge test. Hosted Code Interpreter remains blocked. |
| 4 | canonical pytest/lint | 19 passed; lint passed. Sizing constraints, allocation-only mode, measured-only comparison, unknown AHB, decimal amortization, partial subtotals, stale and ambiguous rate rejection, pagination origin guard verified. |
| 4 | public RetailPrices adapter probe (2026-12-02 UTC) | eastus Standard_D2s_v5: Linux PAYG 0.096 USD/hour; Windows PAYG 0.188 USD/hour; Linux RI1 total 519 USD /12 months; Linux RI3 total 997 USD /36 months. Linux meter 36cc2454-47d7-517f-884f-be4d6b7efa55; Windows meter d4b523b9-2068-577b-a861-be97bdc7c52d. All uniquely matched; no credentials used. This public probe is NOT part of the connection-free demo. |

Phase 2 repairs before commit: corrected SQL insert arity; assigned short pytest IDs
to oversized byte parameters to avoid Windows environment-variable length limits.

## Live blockers

T002/T003: no authenticated Teams/hosted interpreter journey or approved commercial/region proof.
T005: no operator-approved deployment. T011-T013: local SQLite/CAS/checkpoints are tested,
not Blob/Queue/provider-file deletion. T014/T015: local editorial grounding, not a live Search index.
T016: Azure Content Safety/Entra wrappers exist but live hops unverified.
T045: logical four-tool contract only, not a provisioned Foundry agent.
No real data, human architect approval, model usage bill, service residency or capacity claim.

The additional offline POC is explicitly authorized by the follow-up request. It will
make zero network connections and use illustrative synthetic rates, with no Azure
configuration requirements or expected missing-connection errors.
