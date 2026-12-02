# MigrateIQ - Implementation Tasks

**Status:** Local implementation and the additional offline POC are tested and committed by phase. 23 independently verified outputs are checked below; 23 cloud-dependent/integration tasks remain blocked or partial, NOT complete. The user's fallback authorizes local development, not waiver of live gates. See ASSUMPTIONS.md and docs/acceptance.md.  
**Inputs:** [Specification](spec.md), [implementation plan](plan.md).  
**Coverage:** 41 requirements across 13 plan items.

## Execution Rules

- Track task completion in this file. Task IDs are stable references; execute in document order, not numeric order.
- Each task inherits its plan item's requirements, prerequisites, design inputs, and exit criteria. The additional task dependencies listed below also apply.
- Full per-task completion criteria are in the plan's [Task Execution Checklist](plan.md#task-execution-checklist). Check a task complete only after recording actual evidence.
- Failed feasibility gates block dependent implementation. Provisioning requires explicit operator approval. Use synthetic data only.
- Do not run edits to shared files concurrently. A missing dependency, permission, or service leaves the task blocked, not complete.
- Paths below are relative to the workspace root and describe future implementation outputs.

## Phase 1 - Setup and Feasibility

### P1.1 - Verify platform, channel, and pricing feasibility

**Requirements:** REQ-001, REQ-002, REQ-013, REQ-014, REQ-015, REQ-024, REQ-028, REQ-035.  
**Gate:** Authorized operator, sandbox access, licenses, and subscription permissions.

- [x] T001 [Plan:1.1] Record supported runtime/API versions, region/model access, quotas, licenses, costs, data-processing boundaries, and advisory-only permissions in `docs/feasibility.md`. Evidence: dated register records local runtime/public API probe and explicitly unresolved cloud access, API generation, costs and permissions.
- [ ] T002 [Plan:1.1] Prove authenticated Teams submission/status/download and Foundry/Code Interpreter file/tool integration; record identity hops, cleanup boundaries, and limitations in `docs/feasibility.md`. Additional dependencies: T001.
- [ ] T003 [Plan:1.1] Verify supported CSV profiles, upload limits, regional SKUs, PAYG/reservation meters, and conditional AHB basis; record evidence and every gate's go/no-go decision in `docs/feasibility.md`. Additional dependencies: T002.

### P1.2 - Establish the reproducible, synthetic-only sandbox

**Requirements:** REQ-023, REQ-024, REQ-025, REQ-026, REQ-031, REQ-032, REQ-035, REQ-037.  
**Prerequisite:** P1.1 passes.

- [x] T004 [Plan:1.2] Bootstrap `function_app.py`, pinned `pyproject.toml`, `host.json`, and non-secret `local.settings.example.json`; extend `.gitignore` for secrets and generated assessment files. Evidence: Phase 1 import/health test and lint pass locally; cloud hosting remains gated.
- [ ] T005 [Plan:1.2] Define resources, identities, least-privilege RBAC, private containers, and lifecycle settings in `infra/main.bicep` and `azure.yaml`; verify an operator-approved sandbox deployment. Additional dependencies: T004.
- [x] T006 [Plan:1.2] Configure pricing, sizing, English-only locale, file/row limits, seven-day synthetic retention, safety, branding, and synthetic-only policy in `config/assessment-defaults.json` and `docs/setup.md`. Evidence: local configuration tests; T005 live activation remains blocked under the documented fallback.

## Phase 2 - Foundational Intake, Execution, and Grounding

### P2.1 - Normalize inputs and profile the estate

**Requirements:** REQ-002, REQ-003, REQ-004, REQ-005, REQ-026.  
**Prerequisite:** P1.2.

- [x] T007 [Plan:2.1] Define validated assessment, inventory, dependency, result, citation, and artifact structures with ownership, revision, provenance, units, completeness, and unknown states in `src/migrateiq/models.py`. Evidence: Phase 2 validated intake/revision round trips; local scope only.
- [x] T008 [Plan:2.1] Implement both CSV adapters, encoding/size/row limits, unit validation, explicit row dispositions, duplicate handling, and optional dependency-map validation in `src/migrateiq/intake.py`; document accepted columns in `docs/input-formats.md`. Evidence: test_intake validates both 300-row profiles and rejection cases.
- [x] T009 [Plan:2.1] Implement reconcilable estate counts/resources and measured-versus-allocated utilization coverage in `src/migrateiq/analysis/profile.py`. Evidence: 300 accepted, 299 measured; resource sums reconciled in test_intake.
- [x] T010 [Plan:2.1] Create a repeatable approximately 300-VM manufacturing fixture with ERP, SQL, planted risks, and malformed/missing-evidence variants in `scripts/generate_synthetic_inventory.py` and `data/synthetic/golden-manifest.json`. Evidence: generator executed; both profiles, malformed and allocation-only files generated; normalization tests pass.

### P2.2 - Persist versioned runs and orchestrate resumable stages

**Requirements:** REQ-006, REQ-023, REQ-029, REQ-033, REQ-037, REQ-041.  
**Prerequisites:** P1.2, P2.1.

- [ ] T011 [Plan:2.2] Implement assessment-scoped Blob operations, immutable revisions, authorized staging, conditional updates, and artifact metadata in `src/migrateiq/storage.py`. Additional dependencies: none.
- [ ] T012 [Plan:2.2] Implement queue-backed stage state, idempotency, bounded retries/timeouts, resumption, actionable progress/errors, and concurrent-assessment isolation in `src/migrateiq/orchestration.py`; register entry points in `function_app.py`. Additional dependencies: T011.
- [ ] T013 [Plan:2.2] Implement correlated redacted telemetry in `src/migrateiq/telemetry.py` and scoped retention cleanup in `src/migrateiq/retention.py`, including provider-managed files and disclosed deletion limitations. Additional dependencies: T011, T012.

### P2.3 - Curate guidance and secure agent boundaries

**Requirements:** REQ-008, REQ-024, REQ-025, REQ-027, REQ-028, REQ-036, REQ-039.  
**Prerequisites:** P1.2, P2.1; executing runs also requires P2.2.

- [ ] T014 [Plan:2.3] Curate CAF/WAF/six-R/lifecycle passages, canonical references, retrieval/version dates, and refresh ownership in `config/knowledge-sources.json` and `scripts/index_guidance.py`. Additional dependencies: none.
- [ ] T015 [Plan:2.3] Implement retrieval, citation validation, revision-specific evidence retention, and visible missing/conflicting guidance in `src/migrateiq/knowledge.py`. Additional dependencies: T014.
- [ ] T016 [Plan:2.3] Implement independent caller/service authorization and explicit safety blocks/failures in `src/migrateiq/security.py`; define structured inputs, tool allowlists, untrusted-content handling, and restricted file/execution boundaries in `src/migrateiq/agent/instructions.md`. Additional dependencies: T015.
- [ ] T045 [Plan:2.3] Define the versioned four-stage Foundry agent in `src/migrateiq/agent/provision.py` with exactly Code Interpreter, pricing, knowledge search, and report tools; reject extra tools and do not expose pending implementations as working. Additional dependencies: T016.

## Phase 3 - US2: Cited Strategies, Risks, and Waves

### P3.1 - Produce evidence-backed recommendations and findings

**Requirements:** REQ-007, REQ-008, REQ-009, REQ-022, REQ-036.  
**Prerequisites:** P2.1, P2.2, P2.3.

- [x] T017 [US2] [Plan:3.1] Implement one explained six-R strategy per accepted workload, with evidence, confidence, and provisional review for gaps, in `src/migrateiq/classification.py`. Evidence: 300 local provisional recommendations with evidence and low-confidence rationale; test_recommendations passes.
- [x] T018 [US2] [Plan:3.1] Implement evidenced lifecycle, measured oversizing, and observed coupling findings with severity/impact/mitigation in `src/migrateiq/analysis/risks.py`; preserve uncertainty and avoid snapshot-only retirement claims. Evidence: planted OS/SQL/oversizing/coupling tests pass; no retirement inference.
- [ ] T019 [US2] [Plan:3.1] Connect profile/classify computation through Code Interpreter and grounding through knowledge search in `src/migrateiq/agent/tools.py`, validating structured revision-bound results without adding top-level tools. Additional dependencies: T017, T018.

### P3.2 - Build dependency-aware migration waves

**Requirements:** REQ-005, REQ-008, REQ-010, REQ-011.  
**Prerequisites:** P2.1, P3.1.

- [x] T020 [US2] [Plan:3.2] Implement dependency direction, inseparable groups, deterministic cycle grouping, stable ordering, and provenance in `src/migrateiq/analysis/dependencies.py`. Evidence: protected ERP component, reversed-edge stability and source provenance tests pass.
- [x] T021 [US2] [Plan:3.2] Implement wave assignment, prerequisites, locks, and visible unresolved/unsatisfiable constraints in `src/migrateiq/analysis/waves.py`. Evidence: ERP wave-3 moves dependent VM to wave 4; conflicting locks remain visible; no-map schedules provisional.
- [ ] T022 [US2] [Plan:3.2] Integrate wave results and evidence-backed explanations in `src/migrateiq/agent/tools.py`; disclose provisional grouping without a dependency map. Additional dependencies: T021.

## Phase 4 - US3: Deterministic Sizing and Defensible Pricing

### P4.1 - Recommend constrained regional targets

**Requirements:** REQ-008, REQ-012, REQ-013, REQ-017.  
**Prerequisites:** P2.1, P2.3; end-to-end integration also requires P3.2.

- [ ] T023 [US3] [Plan:4.1] Create a dated, versioned regional SKU/resource catalog with OS assumptions and refresh guidance in `config/sku-catalog.json`; do not imply quota/capacity guarantees. Additional dependencies: none.
- [x] T024 [US3] [Plan:4.1] Implement supplied-statistic sizing, configurable headroom/minimums, resource checks, and labeled allocation-only mode in `src/migrateiq/analysis/sizing.py`. Evidence: test_pricing checks measured/allocated modes, planted downsizing and invalid/undersized target denial; catalog subscription validation remains blocked.
- [ ] T025 [US3] [Plan:4.1] Integrate validated sizing assumptions/results in `src/migrateiq/agent/tools.py`; reject unsupported targets and keep PaaS requests as unpriced follow-up recommendations. Additional dependencies: T024.

### P4.2 - Price comparable scenarios and reconcile totals

**Requirements:** REQ-014, REQ-015, REQ-016, REQ-017, REQ-032, REQ-033, REQ-040.  
**Prerequisites:** P2.2, P4.1.

- [x] T026 [US3] [Plan:4.2] Implement live retail-price retrieval, pagination, bounded retries, meter matching, ambiguity/staleness handling, and timestamped rate evidence in `src/migrateiq/pricing/retail.py`. Evidence: public Linux/Windows PAYG and Linux 1/3-year rates retrieved; guard/ambiguity/staleness tests pass, actual values in docs/acceptance.md.
- [x] T027 [US3] [Plan:4.2] Implement verified PAYG/reservation/AHB scenarios and measured-data-only like-for-like versus right-sized comparisons in `src/migrateiq/pricing/scenarios.py`; preserve unknown eligibility/prices. Evidence: Linux reservation amortization, supported PAYG and measured-only subset checks pass; AHB and Windows reservation license basis explicitly unpriced.
- [x] T028 [US3] [Plan:4.2] Implement decimal arithmetic, reservation amortization, license/storage inclusion, incomplete subtotals, and minor-unit reconciliation in `src/migrateiq/pricing/totals.py`. Evidence: exact 1200/12 amortization, 1.01+2.02 reconciliation and unknown-wave subtotal tests pass; excluded licensing/storage never zero-filled.
- [ ] T029 [US3] [Plan:4.2] Register the pricing action/tool in `function_app.py` and `src/migrateiq/agent/tools.py`; persist rate evidence, effective assumptions, and exclusions without zero-filling unknown costs. Additional dependencies: T028.

## Phase 5 - US4: Reports, Teams Review, and Approval

### P5.1 - Generate revision-consistent business deliverables

**Requirements:** REQ-008, REQ-016, REQ-018, REQ-019, REQ-022, REQ-023, REQ-032, REQ-039, REQ-040.  
**Prerequisites:** P3.1, P3.2, P4.2.

- [x] T030 [US4] [Plan:5.1] Define brandable settings in `config/report-branding.json` and one validated revision-bound export view with consistent citations, rounding, and comparison scope in `src/migrateiq/reports/view.py`. Evidence: shared validated view checks coverage, citations, constraints and decimal reconciliation before either format.
- [x] T031 [US4] [Plan:5.1] Generate readable Word business-case sections, cited evidence, limitations, completeness labels, and draft/approved status in `src/migrateiq/reports/word.py`. Evidence: test_review_reports opens generated documents, checks APPROVED marker; full local demo evidence recorded in Phase 6.
- [x] T032 [US4] [Plan:5.1] Generate all required Excel sheets with row provenance, consistent totals, readable formatting, and inert untrusted cell values in `src/migrateiq/reports/excel.py`. Evidence: source fields/dispositions retained, workbook opens, same-revision status verified, all cells checked for formula injection.
- [x] T033 [US4] [Plan:5.1] Implement revision-scoped publication, protected downloads, explicit expired/stale handling, and current-approval gating in `src/migrateiq/reports/publish.py`. Evidence: local authenticated HTTP/API tests deny unapproved/stale/cross-identity access; local expiry tested. Azure access remains blocked.
- [ ] T046 [US4] [Plan:5.1] Register the revision-reference-only report tool in `src/migrateiq/agent/tools.py`; publish both formats with consistent comparisons/disclosures and verify all four declared tools are implemented. Additional dependencies: T033.

### P5.2 - Complete Teams review, overrides, and final approval

**Requirements:** REQ-001, REQ-020, REQ-021, REQ-022, REQ-024, REQ-033, REQ-035.  
**Prerequisites:** P2.2, P2.3, P3.2, P4.2, P5.1.

- [ ] T034 [US4] [Plan:5.2] Implement authorized start/status/review/override/approval/download actions with independent identity/ownership/revision checks in `src/migrateiq/api.py`. Additional dependencies: none.
- [x] T035 [US4] [Plan:5.2] Implement change preview/confirmation, actor/time/reason/before/after audit, optimistic concurrency, dependency checks, new revisions, and approval invalidation in `src/migrateiq/review.py`. Evidence: local service/runtime tests confirm expanded ERP change, actor/time/reason audit, CAS race winner and immediate superseded-approval gating. T034 Entra integration remains blocked.
- [ ] T036 [US4] [Plan:5.2] Export Copilot topics/actions under `copilot/`; document publication in `copilot/README.md` and connect upload, progress, evidence, confirmed overrides, approval, and downloads to live actions. Additional dependencies: T035.
- [ ] T037 [US4] [Plan:5.2] Connect confirmed changes to recalculation/regeneration in `src/migrateiq/orchestration.py`; immediately gate superseded approvals, require reapproval, and never auto-message customers. Additional dependencies: T035, T036.

## Phase 6 - Operational Acceptance and Handoff

### P6.1 - Evaluate the synthetic release candidate

**Requirements:** REQ-026, REQ-027, REQ-028, REQ-029, REQ-030, REQ-034, REQ-035, REQ-037, REQ-039, REQ-041.  
**Prerequisites:** P2.2, P2.3, P5.2.

- [x] T038 [Plan:6.1] Create `scripts/evaluate_assessment.py` and versioned `evals/acceptance.json` covering evidence, planted risks, calculations, constraints, consistency, and unsupported cases, with explicit architect review. Evidence: nine local golden checks pass; human architect review explicitly NOT_PERFORMED, not replaced by scripted approval.
- [ ] T039 [Plan:6.1] Execute and record the full 300-VM journey, missing-data/outage/citation cases, duplicates, concurrent overrides, upload limits, cross-identity denial, and two isolated concurrent runs in `docs/acceptance.md`. Additional dependencies: T038.
- [ ] T040 [Plan:6.1] Record observed injection, safety rejection, exact four-tool allowlist, retention cleanup, and telemetry-redaction results/blockers in `docs/acceptance.md`. Additional dependencies: T039.
- [ ] T041 [Plan:6.1] Record actual draft <=30-minute and override <=5-minute results or failures, report reconciliation, planted findings, architect effort, grounding gaps, and usage costs in `docs/acceptance.md`. Additional dependencies: T039, T040.

### P6.2 - Package the demo, partner handoff, and pilot roadmap

**Requirements:** REQ-031, REQ-032, REQ-034, REQ-038.  
**Prerequisite:** P6.1; documentation drafting may begin after P1.2, but completion requires acceptance evidence.

- [ ] T042 [Plan:6.2] Complete reproducible deployment/configuration/development/recovery/cleanup/teardown guidance in `README.md` and `docs/operations.md`; document manual publication and production gaps without deleting shared data. Additional dependencies: none.
- [x] T043 [Plan:6.2] Write `docs/demo.md` covering synthetic upload, profile, risks, waves/costs, confirmed ERP override, reapproval, and same-revision Word/Excel downloads; separate recorded-demo from live-run evidence. Evidence: reproducible offline CLI/HTML demo run, browser interaction and r2 readback pass; required live journey explicitly blocked, no live recording claimed.
- [x] T044 [Plan:6.2] Write `docs/pilot-and-roadmap.md` separating the MVP from a consented one-partner, 2-3-assessment, 4-6-week pilot, manual effort baseline, commercial hypotheses, governance gates, and deferred roadmap. Evidence: handoff document distinguishes working local POC, blocked cloud MVP and consented pilot; no commercial claims asserted.

## Release Completion

- All 46 task completion checks have actual evidence.
- All [specification success criteria](spec.md#4-success-criteria), SC-001 through SC-010, pass.
- Word and Excel exports identify the same approved revision.
- Failures, incomplete costs, unknown evidence, and production limitations remain visible.
- The three-week schedule remains a target, not a capacity-validated guarantee.

## Additional requested offline POC

- [x] Connection-free 300-VM dry run, no Azure configuration or missing-connection errors.
- [x] Embedded HTML walkthrough with inventory search, risks, waves/costs and local downloads.
- [x] Illustrative synthetic pricing explicitly separate from live retail; unknown AHB/license costs retained.
- [x] ERP preview/confirmation, propagated dependency changes, approval invalidation and scripted reapproval.
- [x] Same-revision Word/Excel r2 generated, reopened and reconciled; numeric monetary workbook cells.
- [x] Network-forbidden automated demo, browser zero-resource-request check, 31 passing tests and phase commits.
- [x] Ignored `.env` created; configuration template and honest remaining-cloud-work instructions provided.

**Next gated work:** T002 authenticated Teams/Foundry feasibility, then T003 and approved T005 provisioning.
Unfinished live adapters/publication are listed in docs/operations.md; values alone do not enable them.
