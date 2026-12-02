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
| 5 | canonical pytest/lint; Functions registration | 25 passed in 18.51s; lint passed; 3 Functions HTTP entry points registered. Word/Excel reopened successfully; current approved revision metadata consistent, ERP confirmation invalidates old approval, parallel confirmations yield one winner, formula-like strings remain inert, unrelated identity denied. |
| 5 | three loopback runtime HTTP journeys | Intake/idempotency/status/pricing; preview/confirmation/reapproval/binary downloads; two concurrent isolated runs. Missing/bad credentials and bad uploads explicitly rejected. Local test identities only, not Entra or Teams proof. |
| 6 | canonical pytest/lint/compileall/pip check | Final: 31 passed, 0 failed, 0 skipped in 34.01 seconds; lint/syntax/dependency checks pass. Networking forbidden during full offline 300-VM test; four local handlers exercised. |
| 6 | `python -m migrateiq.demo` | Final CLI: 300 VMs, 300 dispositions, 299 measured, six planted findings; draft 2.844s; ERP override/reapproval through both readable r2 exports 3.906s. No connection/error messages; no Azure settings used. |
| 6 | `scripts\evaluate_assessment.py` | LOCAL_PASS, all nine checks true. Separate golden run: draft 2.687s / override 3.937s; no model/paid cloud calls. |
| 6 | Integrated browser, local file URI | Search VM-004 -> exactly one row; cost and review tabs work; Word/Excel r2 local links correct; browser resource request list empty. |

Phase 5 repair: Functions disallows two HTTP triggers on one function; split root intake
and scoped actions into separately registered entry points. Tests import and enumerate them.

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

## Local release observations

- Planted findings: OS lifecycle 1, SQL lifecycle 1, measured oversizing 1, coupling 3.
- ERP protected members 001-003 remain inseparable; confirmed wave change 1 -> 3 pushes
  consumer 005 from 2 -> 4. Audit retains actual before/after including propagated effects.
- Draft and override budgets pass locally; no live timing, SLA or human effort claim.
- Illustrative PAYG compute subtotal 163,359.40 USD/month, 300/300 priced. RI1:
  40,675.60 with 149 priced/151 unpriced. RI3: 29,054.00 with 149/151. AHB subtotal null.
  Windows RI licensing, SQL, storage, network, backup, support and tax are not zero-filled.
- Same measured subset PAYG comparison: 299 VMs, allocated 162,702.40 vs right-sized
  162,308.20, illustrative delta 394.20. No 300th-VM measured-savings inference.
- Both Word/Excel reference revision 2 and approved local status. Excel monetary cells
  are numeric and line/estate totals reconcile; no executable cell formulas.
- Local first-draft / override cost: zero model and paid cloud calls; developer time and
  human architect effort were not measured. No assertion of 80% effort reduction.

## Success criteria disposition

| Criterion | Local POC | Required live release |
|---|---|---|
| SC-001 rows/counts | PASS | Channel ingestion unverified |
| SC-002 cited strategies | PASS deterministic coverage | Hosted grounding and human quality review blocked |
| SC-003 planted risks | PASS | Architect lifecycle/quality review pending |
| SC-004 dependencies | PASS | Supplied-map constraints only, not discovery completeness |
| SC-005 costs | PASS illustrative; public representative rates separately probed | Complete commercial/license inputs unavailable |
| SC-006 budgets | PASS local timings above | Live Teams/Foundry timings blocked |
| SC-007 approved exports | PASS local r2 and stale-access denial | Teams protected downloads blocked |
| SC-008 isolation/safety | PASS local ownership/redaction; no credentials committed | Entra/RBAC/hosted-tool boundaries blocked |
| SC-009 deployment/recovery | Local retry/expiry PASS | Clean complete Azure deployment not implemented/verified |
| SC-010 tools/comparison/concurrency | PASS exact local handlers, measured-only comparisons and concurrent runs | Hosted four-tool execution blocked |

**Overall: LOCAL POC PASS; LIVE PRODUCT NOT RELEASE-READY.** Remaining tasks are unchecked,
not waived. Full runtime details and repaired failures are in runtime-validation-report.md.
