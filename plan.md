# MigrateIQ - Three-Week Implementation Plan

**Created:** 2026-12-01  
**Status:** Baseline plan retained below. Local implementation and offline POC are now available; live feasibility, provisioning and managed-service acceptance remain blocked. See task.md and docs/acceptance.md for authoritative execution evidence.  
**Specification:** [spec.md](spec.md)  
**Task status checklist:** [task.md](task.md)  
**Input design:** Architecture and reference flow in the supplied MigrateIQ concept

## Summary

Deliver an advisory-only, Teams-accessible migration assessor for a synthetic 300-VM estate. The vertical slice is:

**Teams / Copilot Studio -> authenticated intake -> Blob Storage -> Foundry orchestration -> Profile -> Classify -> Size & Price -> Report -> architect review / override -> revision-specific approval -> Word and Excel downloads.**

Use the supplied managed-service architecture, keep calculations deterministic, and preserve evidence from source rows through the final documents. The critical risks are supported Teams/Foundry integration, identity/file-transfer boundaries, incomplete inventory evidence, and correct commercial-price interpretation.

This is a greenfield planning deliverable, not an instruction to migrate an existing application. No deployment, service provisioning, real-data upload, or application implementation is authorized by creation of these documents.

## Technical Context

| Area | Proposed implementation direction |
|---|---|
| Language/runtime | Python for Functions, deterministic analysis helpers, and reports. Pin a Python minor version supported by the selected Functions hosting plan and compatible dependencies during feasibility work; no unverified version claim is made here. |
| Agent | Azure AI Foundry Agent Service and an available Azure OpenAI model, with the supplied four-tool pattern: Code Interpreter, pricing, knowledge search, report generation |
| Front door | Copilot Studio agent published to Teams; authenticated actions submit jobs, inspect status, propose/confirm overrides, approve revisions, and retrieve exports |
| Hosting | Azure Functions HTTP actions plus bounded background stages using the deployed Storage account's queue capability, avoiding a long-running synchronous Teams request (an added assumption, not in the source) |
| Persistence | Blob Storage for raw input, normalized data, run/revision documents, evidence, and artifacts; conditional updates/ETags for concurrency; no relational database required for MVP (added assumption; revisit in feasibility if volume or query needs demand it) |
| Analysis | Versioned Python helpers for normalization, profiling, dependency graph calculations, sizing, and decimal cost arithmetic; execute supported helpers through Code Interpreter and validate structured tool results at the service boundary |
| Pricing | Dedicated Function adapter for Azure Retail Prices API; versioned SKU inputs, explicit eligible-meter matching, bounded pagination/retries, and effective-rate evidence |
| Knowledge | Azure AI Search over a small curated CAF/WAF/six-R/lifecycle collection, not an unrestricted web crawler |
| Reports | python-docx and openpyxl, using one validated assessment revision as the common source |
| Identity/security | Entra ID, service managed identities where supported, scoped RBAC, Key Vault only for unavoidable secrets, Azure safety controls |
| Operations | Application Insights, Foundry tracing/evaluation where supported, safe structured telemetry, retention cleanup |
| Deployment | Bicep and azd configuration; Copilot Studio publication/configuration steps documented if not supported by the selected deployment automation |
| Scope/configuration | One sandbox subscription and tenant; region/model availability, Teams/Copilot licenses, role assignments, and cost envelope verified before provisioning |
| Proposed acceptance budgets | Primary synthetic 300-VM draft <=30 minutes; confirmed override to revised outputs <=5 minutes; no production concurrency/SLA claim |

### Feasibility gates before implementation commitment

Record evidence and a go/no-go decision in the future `docs/feasibility.md`.

1. **Channel and identity:** Demonstrate supported file submission or an explicitly approved secure upload handoff from Teams, caller identity propagation, status retrieval, and export access. Do not promise that Copilot Studio, Foundry, and every connector directly support the same managed-identity flow.
2. **Agent/tool integration:** Confirm selected service/API versions, model/region access, Code Interpreter availability and limits, file staging, structured tool calls, safety controls, and private-data processing boundaries. Blob access by the backend does not imply the hosted interpreter can read Blob with that identity.
3. **Input compatibility:** Select and document one supported RVTools CSV profile and one Azure Migrate CSV profile. Verify how measured utilization and optional dependencies are represented; allocated-only input must remain valid but limited.
4. **Pricing:** Fetch representative Linux/Windows PAYG and available reservation rates, establish license/benefit treatment, and prove that meters and units can be compared correctly. The public retail endpoint is not assumed to be a complete Hybrid Benefit calculator.
5. **Deployment economics:** Verify quotas, licenses, available hosting options, required identities, and a sandbox operating-cost estimate before resource creation.

A failed gate blocks its dependent feature. Document the failure and obtain approval before changing required services, the upload experience, commercial comparisons, or MVP scope. Do not silently substitute mock behavior for a successful live integration.

## Principles / Constitution Check

No separate constitution was supplied. These checks are derived from the source and specification.

| Principle | Planning disposition | Implementation completion evidence |
|---|---|---|
| Advisory only, architect in control | Preserved | Restricted tool permissions, confirmed overrides, revision-bound approval |
| Synthetic-only hackathon | Preserved | Synthetic fixture and sandbox intake policy |
| Evidence before claims | Preserved | Source-row/document citations, limitations, unpriced-state handling |
| Deterministic calculations | Preserved | Versioned analysis helpers and reconcilable costs |
| Least privilege and no secrets in code | Preserved | Authenticated actions, RBAC, scoped storage, secret references |
| Repeatability and visibility | Preserved | Deployment assets, stage state, telemetry, runbook, evaluation evidence |
| Three-week scope | At risk until feasibility passes | Day-2 gate review and weekly exit criteria; roadmap is not silently added |

## Applied Guidelines

The available migration-rule directories cover Spring Boot scaffolding and Struts-to-Spring transformations; neither applies to this greenfield Python/Azure plan. No framework-conversion rule is assumed. The supplied architecture and specification are the design inputs; external service-specific capabilities remain subject to the feasibility gates.

## Implementation Steps and Inline Tasks

Task IDs are execution references, not effort estimates; they are not in numeric order where later gap-resolution tasks (T045, T046) were added to an earlier plan item. `[Plan:X.Y]` links a task to its plan item. No topology groups exist. No `[P]` markers are used because safe parallel execution depends on the selected team's ownership and confirmed shared contracts. The day numbers below assume 15 working days over the source's three-week window and an unknown team size; they are a planning assumption, not a capacity estimate.

### Phase 1 - Setup and feasibility (Week 1, days 1-2)

#### P1.1 - Verify platform, channel, and pricing feasibility

**Requirements:** REQ-001, REQ-002, REQ-013, REQ-014, REQ-015, REQ-024, REQ-028, REQ-035  
**Design inputs:** Source architecture, security section, and reference flow; specification defaults  
**Prerequisites:** Sandbox access, authorized operator, relevant licenses and subscription permissions

- [ ] T001 [Plan:1.1] Record service/API/runtime choices, region/model access, quotas, licenses, sandbox costs, and advisory-only permissions in `docs/feasibility.md`.
- [ ] T002 [Plan:1.1] Demonstrate authenticated Teams submission/status/download and Foundry/Code Interpreter file/tool integration; record supported identity hops and limitations in `docs/feasibility.md`.
- [ ] T003 [Plan:1.1] Validate sample export profiles and representative regional SKU/PAYG/reservation/AHB inputs; record meter evidence, unsupported cases, and the go/no-go decision in `docs/feasibility.md`.

**Exit:** Required integrations have evidence, and no required capability is represented by an undisclosed placeholder.

#### P1.2 - Establish the reproducible, synthetic-only sandbox

**Requirements:** REQ-023, REQ-024, REQ-025, REQ-026, REQ-031, REQ-032, REQ-035, REQ-037  
**Design inputs:** Source managed services and deployment approach  
**Prerequisite:** P1.1

- [ ] T004 [Plan:1.2] Create the Functions application entry point in `function_app.py`, pinned dependency manifest `pyproject.toml`, `host.json`, and non-secret settings example `local.settings.example.json`; extend `.gitignore` for local secret settings and generated assessment files.
- [ ] T005 [Plan:1.2] Define Functions, Storage, Foundry/model resources supported by the chosen API, Search, Key Vault, safety resources as needed, telemetry, identities, RBAC, and lifecycle settings in `infra/main.bicep`; connect deployment in `azure.yaml`.
- [ ] T006 [Plan:1.2] Define documented defaults for pricing, sizing (utilization statistic, headroom, minimums), input size/row limits, English-only locale, retention, safety, report branding, and the synthetic-only sandbox policy in `config/assessment-defaults.json` and `docs/setup.md`.

**Exit:** A provisioned sandbox can authenticate the backend and access only its intended resources. Provisioning requires operator approval; a checked-in template is not proof of deployment.

### Phase 2 - Foundational intake, execution, and grounding (Week 1, days 3-5)

#### P2.1 - Normalize inputs and profile the estate

**Requirements:** REQ-002, REQ-003, REQ-004, REQ-005, REQ-026  
**Design inputs:** Source inventory/profile flow; supported export profiles selected in P1.1  
**Prerequisite:** P1.2

- [ ] T007 [Plan:2.1] Define validated assessment, inventory, dependency, result, citation, and artifact structures in `src/migrateiq/models.py`, preserving row/file provenance, units, completeness, revision, and unknown states.
- [ ] T008 [Plan:2.1] Implement the two explicit CSV adapters, unit handling, size/row-limit and encoding rejection, duplicate/required-field findings, and optional dependency-map validation in `src/migrateiq/intake.py`; publish accepted columns in `docs/input-formats.md`.
- [ ] T009 [Plan:2.1] Implement deterministic estate summaries and measured-versus-allocated coverage reporting in `src/migrateiq/analysis/profile.py`.
- [ ] T010 [Plan:2.1] Create a repeatable synthetic generator in `scripts/generate_synthetic_inventory.py` and planted-case/expected-finding manifest in `data/synthetic/golden-manifest.json`; include the 300-VM primary fixture modeled on a mid-size manufacturing VMware estate with an identifiable ERP cluster and SQL Server workloads, plus malformed/missing-evidence variants.

**Exit:** Every submitted row has an explicit disposition; accepted counts and resource totals reconcile. Synthetic labels and missing-data limitations survive normalization.

#### P2.2 - Persist versioned runs and orchestrate resumable stages

**Requirements:** REQ-006, REQ-023, REQ-029, REQ-033, REQ-037, REQ-041  
**Design inputs:** Source four-stage flow, Blob storage, and observability  
**Prerequisites:** P1.2, P2.1

- [ ] T011 [Plan:2.2] Implement assessment-scoped Blob operations, immutable revision locations, authorized file staging, conditional state updates, and artifact metadata in `src/migrateiq/storage.py`.
- [ ] T012 [Plan:2.2] Implement stage state, idempotency keys, queue dispatch/resumption, bounded retries/timeouts, assessment-scoped isolation so one architect can run several assessments concurrently, and structured progress/errors in `src/migrateiq/orchestration.py`; register HTTP/queue entry points in `function_app.py`.
- [ ] T013 [Plan:2.2] Add correlated, redacted operational events in `src/migrateiq/telemetry.py` and run/derived-file retention cleanup in `src/migrateiq/retention.py`, including provider-managed artifacts that require explicit API deletion.

**Exit:** Duplicate requests do not create conflicting results; a failed stage remains failed/incomplete and can be safely resumed without replacing a newer revision.

#### P2.3 - Curate guidance and secure agent boundaries

**Requirements:** REQ-008, REQ-024, REQ-025, REQ-027, REQ-028, REQ-036, REQ-039  
**Design inputs:** Source Search grounding, lifecycle data, and responsible-AI controls  
**Prerequisites:** P1.2, P2.1; runs use P2.2

- [ ] T014 [Plan:2.3] Create curated CAF/WAF/six-R/lifecycle source records in `config/knowledge-sources.json` and an ingestion/refresh script in `scripts/index_guidance.py`, retaining passages, canonical links, and retrieval/version metadata.
- [ ] T015 [Plan:2.3] Implement evidence retrieval and citation validation in `src/migrateiq/knowledge.py`; retain the retrieved evidence associated with each assessment revision.
- [ ] T016 [Plan:2.3] Implement caller/service authorization and Azure AI Content Safety wrappers in `src/migrateiq/security.py`; define the tool allowlist, untrusted-content rules, structured-output requirements, and interpreter file/execution boundaries in `src/migrateiq/agent/instructions.md`.
- [ ] T045 [Plan:2.3] Define the Foundry agent as code in `src/migrateiq/agent/provision.py`: model deployment reference, versioned instructions, the four-step Profile -> Classify -> Size & Price -> Report plan, and exactly four tools (Code Interpreter, pricing, knowledge search, report); fail provisioning if any other tool is attached.

**Exit:** Retrieved text cannot grant tool privileges; nonexistent citations and blocked/failed safety checks are explicit failures or review findings.

### Phase 3 - US2: Cited strategies, risks, and waves (Week 2, days 6-7)

#### P3.1 - Produce evidence-backed recommendations and findings

**Requirements:** REQ-007, REQ-008, REQ-009, REQ-022, REQ-036  
**Design inputs:** Source Classify step and risk examples; specification six-R vocabulary  
**Prerequisites:** P2.1, P2.2, P2.3

- [ ] T017 [US2] [Plan:3.1] Implement structured six-R recommendation generation and validation in `src/migrateiq/classification.py`, preserving confidence, evidence gaps, and workload coverage.
- [ ] T018 [US2] [Plan:3.1] Implement lifecycle-version matching, measured oversizing findings, coupling findings, severities, and mitigations in `src/migrateiq/analysis/risks.py`; missing evidence must produce uncertainty.
- [ ] T019 [US2] [Plan:3.1] Connect profile/classify tools, the knowledge-search tool, and validated evidence outputs to the Foundry agent in `src/migrateiq/agent/tools.py`, using the governed instructions and explicit revision context.

**Exit:** The primary fixture receives complete recommendation coverage and supported planted-risk findings; every recommendation has valid citations or is visibly rejected for correction.

#### P3.2 - Build dependency-aware migration waves

**Requirements:** REQ-005, REQ-008, REQ-010, REQ-011  
**Design inputs:** Source dependency clustering/waves and architect control  
**Prerequisites:** P2.1, P3.1

- [ ] T020 [US2] [Plan:3.2] Implement documented dependency-edge semantics, cycle/strongly coupled grouping, stable ordering, and provenance in `src/migrateiq/analysis/dependencies.py`.
- [ ] T021 [US2] [Plan:3.2] Implement wave assignment, prerequisite constraints, locked-wave checks, and explicit unresolved/conflict findings in `src/migrateiq/analysis/waves.py`.
- [ ] T022 [US2] [Plan:3.2] Integrate wave tool outputs and reviewable explanations in `src/migrateiq/agent/tools.py`; disclose provisional grouping when dependency evidence is absent.

**Exit:** Protected groups remain intact; known prerequisites are respected or a conflict is reported. No-map output is never described as dependency-validated.

### Phase 4 - US3: Deterministic sizing and defensible pricing (Week 2, days 8-10)

#### P4.1 - Recommend constrained regional targets

**Requirements:** REQ-008, REQ-012, REQ-013, REQ-017  
**Design inputs:** Source Size & Price step, allocation caveat, and P1.1 SKU evidence  
**Prerequisites:** P2.1, P2.3; end-to-end integration also uses P3.2

- [ ] T023 [US3] [Plan:4.1] Create a versioned catalog of supported target SKUs/resource constraints in `config/sku-catalog.json` with source date, supported regions, OS assumptions, and documented refresh procedure.
- [ ] T024 [US3] [Plan:4.1] Implement sizing rules, supplied-statistic handling, explicit headroom/minimums, resource-limit checks, and allocation-only mode in `src/migrateiq/analysis/sizing.py`.
- [ ] T025 [US3] [Plan:4.1] Integrate sizing inputs/results and assumption validation in `src/migrateiq/agent/tools.py`; reject unsupported targets and keep PaaS requests as unpriced follow-up recommendations.

**Exit:** Each priced target is supported by the catalog and sizing inputs. Allocation-only estates do not receive invented utilization-derived savings.

#### P4.2 - Price comparable scenarios and reconcile totals

**Requirements:** REQ-014, REQ-015, REQ-016, REQ-017, REQ-032, REQ-033, REQ-040  
**Design inputs:** Source pricing Function and commercial scenarios; P1.1 verified meter semantics  
**Prerequisites:** P2.2, P4.1

- [ ] T026 [US3] [Plan:4.2] Implement the public retail-pricing adapter in `src/migrateiq/pricing/retail.py`, including pagination, bounded retries, effective-date/currency/unit/region/product matching, duplicate-meter rejection, and timestamped raw rate evidence.
- [ ] T027 [US3] [Plan:4.2] Implement PAYG/reservation comparison, explicitly eligible AHB calculations, and the like-for-like (allocation-sized) versus right-sized comparison, shown only when measured utilization exists, in `src/migrateiq/pricing/scenarios.py`; expose unsupported license or rate cases without applying an invented percentage discount.
- [ ] T028 [US3] [Plan:4.2] Implement decimal quantity/rate arithmetic, reservation amortization, license/storage inclusion rules, subtotal completeness, and consistent rounding in `src/migrateiq/pricing/totals.py`.
- [ ] T029 [US3] [Plan:4.2] Register the pricing tool/action in `function_app.py` and `src/migrateiq/agent/tools.py`; persist rate evidence, cost-scope exclusions, and effective assumptions in the assessment revision.

**Exit:** Line, wave, and estate totals reconcile for complete scenarios. Unknown costs are not zero, retail estimates are not contractual quotes, and missing AHB eligibility is visible.

### Phase 5 - US4: Reports, Teams review, and approval (Week 3, days 11-13)

#### P5.1 - Generate revision-consistent business deliverables

**Requirements:** REQ-008, REQ-016, REQ-018, REQ-019, REQ-022, REQ-023, REQ-032, REQ-039, REQ-040  
**Design inputs:** Source Word business case, Excel wave plan, and human-review flow  
**Prerequisites:** P3.1, P3.2, P4.2

- [ ] T030 [US4] [Plan:5.1] Create brandable report content/format settings in `config/report-branding.json` and a shared validated export view in `src/migrateiq/reports/view.py`, fixing assessment/revision identity and rounding across formats.
- [ ] T031 [US4] [Plan:5.1] Implement the Word business case sections, cited evidence appendix, disclaimers, completeness labels, and draft/approved marker in `src/migrateiq/reports/word.py`.
- [ ] T032 [US4] [Plan:5.1] Implement the required workbook sheets, row-level provenance, cost reconciliation, readable formatting, and untrusted-string/formula protection in `src/migrateiq/reports/excel.py`.
- [ ] T033 [US4] [Plan:5.1] Implement revision-scoped artifact publication, authenticated or short-lived download access, and expired/stale link handling in `src/migrateiq/reports/publish.py`.
- [ ] T046 [US4] [Plan:5.1] Register the report-generation tool (Word, Excel, publication) with the Foundry agent in `src/migrateiq/agent/tools.py`, accepting only a validated revision reference; include the like-for-like versus right-sized comparison and its disclosures in both report formats.

**Exit:** Both formats open successfully and match the same result revision. Incomplete scenarios and draft status remain visible outside chat.

#### P5.2 - Complete Teams review, overrides, and final approval

**Requirements:** REQ-001, REQ-020, REQ-021, REQ-022, REQ-024, REQ-033, REQ-035  
**Design inputs:** Source conversational iteration and architect-controlled sharing  
**Prerequisites:** P2.2, P2.3, P3.2, P4.2, P5.1

- [ ] T034 [US4] [Plan:5.2] Implement authorized start/status/review/override/approval/download actions in `src/migrateiq/api.py`, enforcing ownership and revision checks independently of agent instructions.
- [ ] T035 [US4] [Plan:5.2] Implement proposed-change confirmation, actor-attributed before/after audit, optimistic concurrency, dependency checks, downstream invalidation, and revision-bound approval in `src/migrateiq/review.py`.
- [ ] T036 [US4] [Plan:5.2] Configure/export Copilot Studio topics and action definitions under `copilot/`; document Teams installation/publication in `copilot/README.md` and implement upload, progress, evidence inspection, override confirmation, approval, and download conversations.
- [ ] T037 [US4] [Plan:5.2] Connect confirmed changes to stage recalculation and export regeneration in `src/migrateiq/orchestration.py`; revoke or gate customer-ready access for superseded approvals and never auto-message a customer.

**Exit:** "Move the ERP cluster to wave 3" either produces an explainable conflict or a confirmed new revision, recalculated outputs, and a fresh approval requirement.

### Phase 6 - Operational acceptance and handoff (Week 3, days 14-15)

#### P6.1 - Evaluate the synthetic release candidate

**Requirements:** REQ-026, REQ-027, REQ-028, REQ-029, REQ-030, REQ-034, REQ-035, REQ-037, REQ-039, REQ-041  
**Design inputs:** Source golden evaluations, observability, safety, and demo scenario  
**Prerequisites:** P2.2, P2.3, P5.2

- [ ] T038 [Plan:6.1] Create the golden evaluation runner in `scripts/evaluate_assessment.py` and explicit pass criteria in `evals/acceptance.json`, using deterministic checks for arithmetic/constraints plus architect-reviewed recommendation/citation quality.
- [ ] T039 [Plan:6.1] Document and execute the full 300-VM journey, absent-utilization/dependency variants, pricing outage, citation failure, duplicate request, concurrent override, two simultaneous assessments by one architect, oversize-file rejection, and cross-identity denial checks in `docs/acceptance.md`.
- [ ] T040 [Plan:6.1] Exercise prompt/spreadsheet injection, Content Safety rejection, verification that the deployed agent exposes exactly the four allowed tools, retention cleanup, and telemetry redaction; record actual evidence and any blockers in `docs/acceptance.md`.
- [ ] T041 [Plan:6.1] Record initial-draft and override timing, report reconciliation, planted-issue results, grounding gaps, and operator/model/tool usage costs in `docs/acceptance.md`; do not mark failed criteria passed.

**Exit:** All MVP success criteria have recorded evidence. A scripted success with mocked cloud integrations is not equivalent to the required live sandbox demonstration.

#### P6.2 - Package the demo, partner handoff, and pilot roadmap

**Requirements:** REQ-031, REQ-032, REQ-034, REQ-038  
**Design inputs:** Source reusable IP, GTM, pilot, and roadmap sections  
**Prerequisites:** P6.1; documentation drafting can start after P1.2

- [ ] T042 [Plan:6.2] Complete deployment/prerequisite, configuration, local-development, retry/recovery, cost-awareness, cleanup, and teardown instructions in `README.md` and `docs/operations.md`; document manual Copilot publication steps and production hardening gaps.
- [ ] T043 [Plan:6.2] Write `docs/demo.md` covering synthetic upload, estate profile, planted risks, waves/costs, confirmed ERP override, reapproval, and Word/Excel download, with an explicit distinction between recorded-demo and live-run evidence.
- [ ] T044 [Plan:6.2] Write `docs/pilot-and-roadmap.md` with the one-partner/2-3-assessment/4-6-week pilot, customer consent and data-governance prerequisites, manual-baseline metrics, fixed-fee offer hypothesis, tenant-deployed reusable IP, and deferred PaaS/Migrate/landing-zone/language/Marketplace features.

**Exit:** Another authorized operator can follow the documentation, reproduce the demonstration, and distinguish implemented features from planned production capabilities.

## Task Execution Checklist

The 46 checkboxes above describe the planned work; track execution status in [task.md](task.md). All tasks remain pending. Preserve their existing IDs because the specification and checkpoints reference them, including T045 and T046. Execute in document order, not numeric ID order.

For each task, read its parent plan item's requirements and design inputs, then use the exact output paths in its checkbox. Its prerequisites are **both** the parent plan item's prerequisites and the additional task dependencies below. A parent prerequisite is complete only when its tasks and exit criteria are satisfied. Feasibility decisions and approved provisioning are gates, not permission implied by this backlog. No implementation or cloud deployment is performed by creating these tasks.

The completion checks below are acceptance evidence, not a requirement to add a new automated test suite. Record actual evidence before checking a task complete; unavailable services, missing permissions, or failed checks leave the task blocked rather than complete. Shared-file edits, especially agent tools and the Functions entry point, must be serialized even when dependency branches are independent.

| Task | Additional task dependencies | Completion check |
|---|---|---|
| T001 | None | Runtime/API versions, availability, licenses, quotas, sandbox cost envelope, data-processing boundaries, and advisory-only permissions have dated evidence and explicit unresolved items. |
| T002 | T001 | An authenticated synthetic file completes the supported Teams-to-backend/interpreter handoff, status lookup, and protected download; every identity hop and provider-file cleanup boundary is recorded. |
| T003 | T002 | Both CSV profiles, configured file/row limits, representative regional SKUs and commercial meters, and conditional AHB basis are documented; each feasibility gate has an explicit go/no-go decision. |
| T004 | None | The selected Functions runtime loads the application with pinned compatible dependencies; local settings and generated inventories cannot be accidentally committed. |
| T005 | T004 | An authorized operator provisions the sandbox from Bicep/azd after approval; resource access, non-public storage, and least-privilege service identities work as documented. Templates alone do not satisfy this task. |
| T006 | T005 | Effective pricing, sizing, locale, upload limits, seven-day synthetic retention, branding, and synthetic-only policy are documented and configurable without customer-specific code edits. |
| T007 | None | Structures represent provenance, ownership, revision, row dispositions, missing measurements, incomplete prices, evidence, and artifact identity without conflating unknown values with zero. |
| T008 | T007 | Both supported CSV profiles and optional dependency input normalize traceably; malformed, duplicate, non-UTF-8, unsupported, or oversized inputs return corrective findings without silent row loss. |
| T009 | T008 | Accepted-record counts and allocated totals reconcile; measured utilization and missing-data coverage are separately visible. |
| T010 | T007, T008, T009 | A repeatable, versioned approximately 300-VM manufacturing fixture contains ERP, SQL, and planted issues; malformed and missing-evidence variants have explicit expected dispositions/findings. |
| T011 | None | Assessment-scoped raw files, immutable revisions, conditional updates, staged files, and artifact metadata are isolated; stale writes cannot replace newer state. |
| T012 | T011 | Profile -> Classify -> Size & Price -> Report state includes identifiers, input revision, timestamps, actionable errors, bounded retries, safe resumption, duplicate handling, and separate concurrent-assessment state. |
| T013 | T011, T012 | Correlated events omit raw inventories and secrets; expiry deletes covered uploads, revisions, derived data, and provider files, with unsupported retention boundaries explicitly disclosed. |
| T014 | None | CAF, WAF, six-R, and lifecycle sources retain passages, canonical references, retrieval/version dates, and refresh ownership in the governed index. |
| T015 | T014 | Returned citations resolve to retained revision-specific evidence; missing, stale, or conflicting guidance is surfaced rather than invented. |
| T016 | T015 | Caller identity is independently verified; safety blocks/failures are explicit; structured inputs, file scopes, untrusted-content rules, and advisory-only tool permissions are enforced. |
| T045 | T016 | Agent provisioning uses versioned instructions and the four declared tool definitions only; undeclared tools fail validation, and pending implementations are not exposed as working tools. |
| T017 | None | Every accepted workload has one declared six-R strategy, rationale, evidence, and confidence/limitations; insufficient evidence yields provisional review rather than certainty. |
| T018 | T017 | Supported lifecycle, measured oversizing, and observed coupling findings carry severity, evidence, impact, and follow-up; unknown versions and snapshot-only idle states do not imply unsupported status or retirement. |
| T019 | T017, T018 | Profile/classify computation is reached through the declared Code Interpreter tool and grounding through knowledge search, with validated revision-bound results; no extra top-level agent tools are introduced. |
| T020 | None | Documented edge direction, inseparable groups, cycles, deterministic grouping, and source evidence survive normalization; absent references remain findings. |
| T021 | T020 | Wave order respects satisfiable prerequisites and locks; cycles, conflicting constraints, and unknown dependency completeness remain visible without splitting protected groups. |
| T022 | T021 | Agent-visible wave results retain grouping evidence and explanations and label no-map schedules provisional without expanding the four-tool surface. |
| T023 | None | Catalog entries retain version/date, region, resource constraints, OS basis, and refresh guidance; catalog presence is not described as quota or capacity assurance. |
| T024 | T023 | Supplied statistics, effective headroom/minimums, and resource constraints determine targets; missing measurements use explicitly allocation-based sizing with no invented percentiles. |
| T025 | T024 | Structured sizing results reject unsupported targets and expose effective assumptions; PaaS requests remain strategy changes/follow-up, not fabricated validated targets or prices. |
| T026 | None | Representative live rates retain source/time/unit/currency/region/product evidence; pagination, stale/ambiguous meters, timeouts, and bounded retry outcomes are explicit. |
| T027 | T026 | Supported PAYG and reservation terms use verified rate/license semantics; AHB requires eligibility and basis; measured data alone enables like-for-like versus right-sized comparisons. |
| T028 | T027 | Rounded line items reconcile to wave and estate totals to the currency minor unit; reservation amortization, included licensing/storage, exclusions, and incomplete subtotals are explicit. |
| T029 | T028 | The declared pricing tool validates inputs and persists sourced rates, assumptions, and completeness in the correct revision; unavailable prices are never zero-filled. |
| T030 | None | One validated export view fixes revision identity, assumptions, citation references, rounding, comparison scope, and brandable presentation for both formats. |
| T031 | T030 | The Word document opens and contains every required business-case section, citations, limitations, cost completeness, and exact revision/review status. |
| T032 | T030 | The workbook opens with every required sheet and consistent revision/totals; untrusted formula-like cell content remains inert. |
| T033 | T031, T032 | Artifacts are scoped to identity and revision; expired or stale access fails explicitly, drafts remain marked, and final access requires current revision approval. |
| T046 | T033 | The declared report tool accepts only a validated revision reference and produces both published formats with consistent comparisons/disclosures; all four declared tools are now implemented. |
| T034 | None | Start, status, review, override, approval, and download actions independently enforce authenticated ownership and revision checks, including unrelated-identity denial. |
| T035 | T034 | Changes require an impact preview and confirmation, retain actor/time/reason/before/after audit, detect concurrency/dependency conflicts, create a new revision, and invalidate previous approval. |
| T036 | T035 | Exported Copilot configuration and publication instructions reproduce Teams upload, progress, evidence inspection, confirmed override, approval, and protected downloads against real actions. |
| T037 | T035, T036 | A confirmed ERP-wave change recalculates affected results and both exports; stale customer-ready access is gated immediately, fresh approval is required, and no customer is auto-messaged. |
| T038 | None | Versioned golden acceptance criteria cover evidence, planted risks, calculations, constraints, consistency, and unsupported cases; architect judgment remains distinct from deterministic checks. |
| T039 | T038 | Actual evidence covers the complete synthetic journey, missing-data and outage cases, duplicates, concurrent edits, upload limits, cross-identity denial, and two isolated concurrent runs by one architect. |
| T040 | T039 | Injection, safety-failure, four-tool allowlist, telemetry-redaction, and retention/deletion checks have observed results and disclosed blockers, not assumed passes. |
| T041 | T039, T040 | Acceptance evidence records 300-VM draft <=30 minutes and override/regeneration <=5 minutes or reports failure, plus report reconciliation, planted findings, architect effort, and observed usage costs. |
| T042 | None | Another authorized operator follows setup, deployment, recovery, cleanup, and teardown without deleting shared data; manual publication steps and production-hardening gaps are explicit. |
| T043 | T042 | The demo walkthrough reproduces upload through ERP override, reapproval, and readable same-revision Word/Excel downloads; recorded evidence is distinguished from a live run. |
| T044 | T043 | The roadmap separates the three-week synthetic MVP from a consented one-partner, 2-3-assessment, 4-6-week pilot, manual effort baseline, commercial hypotheses, governance gates, and deferred features. |

**Initial ready task:** T001, subject to the sandbox access and operator prerequisites of P1.1. T002 and T003 follow in order. All implementation tasks remain gated on the relevant feasibility outcomes; none is marked complete by this planning update.

## Dependency and Schedule Summary

| Timebox | Critical outputs | Exit decision |
|---|---|---|
| Week 1 | Platform gates, sandbox, identity, supported CSV profiles, run state, synthetic data, curated grounding | Can a real authenticated Teams action submit and inspect a traceable synthetic assessment? |
| Week 2 | Evidence-backed recommendations/risks, dependency constraints, constrained sizing, sourced commercial scenarios | Are claims defensible and calculations reproducible, including incomplete-input cases? |
| Week 3 | Consistent exports, override/reapproval loop, live acceptance evidence, deployment/demo/pilot handoff | Can an architect complete the full approved-output journey safely within the measured budgets? |

Critical chain: **P1.1 -> P1.2 -> P2.1/P2.2/P2.3 -> P3.1/P3.2 and P4.1/P4.2 -> P5.1/P5.2 -> P6.1 -> P6.2**. The prerequisite fields above are authoritative; this shorthand is not permission to run dependent work concurrently.

No team size or effort capacity was supplied, so three weeks is the source's target rather than a guaranteed estimate. Do not add roadmap features to compensate for a blocked core integration. If gates or capacity threaten delivery, present the failed requirement and an explicit re-plan for approval.

## Proposed Project Structure

Only the specification, plan, and traceability checkpoints are created by this documentation task. The following is the intended future implementation layout, not a claim that files already exist.

```text
HackToBuild\
  spec.md
  plan.md
  checkpoints\
    spec-to-plan.yaml
    plan-to-tasks.yaml
  README.md
  pyproject.toml
  function_app.py
  host.json
  local.settings.example.json
  azure.yaml
  infra\
    main.bicep
  config\
    assessment-defaults.json
    knowledge-sources.json
    sku-catalog.json
    report-branding.json
  src\migrateiq\
    models.py
    api.py
    security.py
    intake.py
    storage.py
    orchestration.py
    telemetry.py
    retention.py
    knowledge.py
    classification.py
    review.py
    agent\
      instructions.md
      provision.py
      tools.py
    analysis\
      profile.py
      risks.py
      dependencies.py
      waves.py
      sizing.py
    pricing\
      retail.py
      scenarios.py
      totals.py
    reports\
      view.py
      word.py
      excel.py
      publish.py
  scripts\
    generate_synthetic_inventory.py
    index_guidance.py
    evaluate_assessment.py
  data\synthetic\
    golden-manifest.json
  evals\
    acceptance.json
  copilot\
    README.md
  docs\
    feasibility.md
    setup.md
    input-formats.md
    acceptance.md
    operations.md
    demo.md
    pilot-and-roadmap.md
```

## Acceptance and Validation Strategy

- **Application type:** Teams conversational client, authenticated asynchronous backend, managed agent/tools, and downloadable documents.
- **Critical journeys:** US1 intake/profile; US2 grounded classification/waves; US3 complete and incomplete cost scenarios; US4 override/reapproval/exports; US5 deployment/recovery/cleanup.
- **Primary environment:** Actual sandbox services and Teams/Copilot channel, with the versioned synthetic dataset and golden expected outcomes.
- **Local capability:** Run pure normalization, grouping, sizing, decimal pricing, and document-generation helpers against synthetic inputs. Local success does not prove managed identity, hosted Code Interpreter, Teams, cloud safety, or model behavior.
- **External outage behavior:** Preserve rate/source timestamps and mark partial/error states. A recorded response can support development/evaluation only if labeled; it cannot masquerade as live pricing or satisfy a live-integration gate.
- **Evidence:** Record assessment/revision identifiers, fixture versions, actual stage timing, sourced rates, evaluation results, approval audit, and readable exports without publishing access tokens or sensitive payloads.
- **Data isolation/cleanup:** Synthetic-only assessment namespaces and scoped generated files; remove assessment-derived data through the documented cleanup flow. Do not delete shared resources or other users' data.
- **Pass definition:** All SC-001 through SC-010 pass with inspectable evidence. Recommendation quality requires architect review as well as deterministic checks; an LLM grader alone is insufficient.
- **Known gaps:** No real-data certification, production load/SLA, exhaustive export-format support, inferred dependency completeness, license/legal entitlement validation, negotiated quotes, or production private-network validation.

This plan does not create an additional automated unit/integration test suite. The golden evaluation and acceptance work are included because the supplied concept explicitly calls for evaluation and a demonstration; implementation-specific test tooling can be selected during the build without claiming it already exists.

## Main Delivery Risks

| Risk | Treatment and stop condition |
|---|---|
| Teams upload or identity forwarding differs from assumptions | Day-2 proof; do not silently replace the required Teams experience with a standalone web UI |
| Managed interpreter cannot access the intended files/tools | Prove supported staging and cleanup; do not assume shared managed identity or expose public blobs |
| Raw inventory lacks utilization/application relationships | Show allocation-only sizing, provisional workload grouping, and missing-dependency findings |
| AHB/reservation meters are incomplete or not comparable | Verify commercial inputs; show unpriced/incomplete states instead of a fabricated discount |
| Guidance is stale, conflicting, or uncited | Curate and date sources; block unsupported definitive claims |
| LLM produces plausible but invalid calculations/citations | Validate outputs and use deterministic computation; reject unverifiable references |
| Conflicting overrides/stale approvals | Conditional updates, immutable revisions, explicit impact preview, and reapproval |
| Three-week capacity or licenses are insufficient | Gate early, record the affected requirement, and seek an approved re-plan |
| Production privacy/security claims exceed verified services | Synthetic-only demo; require service-data and retention review before the pilot |

## Requirement Mapping

Implementation evidence below is planned, not proof of completed code.

| REQ ID | Description | Plan Items | Implementation Evidence |
|---|---|---|---|
| REQ-001 | Authenticated Teams use and isolation | P1.1, P5.2 | `docs/feasibility.md`, `api.py`, `copilot/` |
| REQ-002 | Supported inventory/dependency formats | P1.1, P2.1 | `intake.py`, `docs/input-formats.md` |
| REQ-003 | Provenance, identity, validation | P2.1 | `models.py`, `intake.py` |
| REQ-004 | Estate profile and data coverage | P2.1 | `analysis/profile.py` |
| REQ-005 | Dependency import and limitations | P2.1, P3.2 | `intake.py`, `analysis/dependencies.py` |
| REQ-006 | Run state and visible stages/errors | P2.2 | `orchestration.py`, `function_app.py` |
| REQ-007 | Explained six-R recommendations | P3.1 | `classification.py` |
| REQ-008 | Record/guidance/calculation citations | P2.3, P3.1, P3.2, P4.1, P5.1 | `knowledge.py`, analysis modules, report exports |
| REQ-009 | Lifecycle, oversizing, coupling risks | P3.1 | `analysis/risks.py` |
| REQ-010 | Deterministic protected grouping | P3.2 | `analysis/dependencies.py` |
| REQ-011 | Wave ordering and conflicts | P3.2 | `analysis/waves.py` |
| REQ-012 | Measured sizing and allocation fallback | P4.1 | `analysis/sizing.py` |
| REQ-013 | Supported regional targets | P1.1, P4.1 | `config/sku-catalog.json`, `analysis/sizing.py` |
| REQ-014 | Sourced PAYG/reservation scenarios | P1.1, P4.2 | `pricing/retail.py`, `pricing/scenarios.py` |
| REQ-015 | Explicit AHB eligibility/basis | P1.1, P4.2 | `docs/feasibility.md`, `pricing/scenarios.py` |
| REQ-016 | Complete/partial costs and reconciliation | P4.2, P5.1 | `pricing/totals.py`, shared report view |
| REQ-017 | Assumptions and no invented ROI | P4.1, P4.2 | sizing/scenario results, effective assumptions |
| REQ-018 | Word business case | P5.1 | `reports/word.py` |
| REQ-019 | Safe, consistent Excel workbook | P5.1 | `reports/excel.py` |
| REQ-020 | Confirmed, audited overrides | P5.2 | `review.py`, Copilot topics/actions |
| REQ-021 | Revision-bound approval/sharing | P5.2 | `review.py`, `api.py`, publication authorization |
| REQ-022 | Limitations and disclaimers | P3.1, P5.1, P5.2 | recommendation results, reports, review conversation |
| REQ-023 | Scoped storage and artifact access | P1.2, P2.2, P5.1 | `infra/main.bicep`, `storage.py`, `reports/publish.py` |
| REQ-024 | Entra, supported identities, least privilege | P1.1, P1.2, P2.3, P5.2 | feasibility evidence, RBAC, `security.py`, `api.py` |
| REQ-025 | Secret handling | P1.2, P2.3 | ignored local settings, Key Vault references, `security.py` |
| REQ-026 | Synthetic 300-VM planted cases | P1.2, P2.1, P6.1 | generator, golden manifest, acceptance evidence |
| REQ-027 | Untrusted content and constrained tools | P2.3, P6.1 | agent instructions, security wrappers, injection evidence |
| REQ-028 | Safety and verified data boundaries | P1.1, P2.3, P6.1 | feasibility decisions, safety wrappers, acceptance evidence |
| REQ-029 | Correlated, redacted observability | P2.2, P6.1 | `telemetry.py`, acceptance evidence |
| REQ-030 | Golden evaluation | P6.1 | evaluation runner, `evals/acceptance.json` |
| REQ-031 | Repeatable deployment and teardown | P1.2, P6.2 | Bicep/azd assets, setup/operations documentation |
| REQ-032 | Reusable configuration and branding | P1.2, P4.2, P5.1, P6.2 | defaults, scenario assumptions, branding, runbook |
| REQ-033 | Bounded retries/idempotency/concurrency | P2.2, P4.2, P5.2 | orchestration, pricing adapter, conditional review updates |
| REQ-034 | Measured latency and effort goals | P6.1, P6.2 | acceptance timings, demo and pilot metrics |
| REQ-035 | Advisory-only permissions | P1.1, P1.2, P5.2, P6.1 | feasibility/RBAC, tool allowlist, acceptance evidence |
| REQ-036 | Curated, dated guidance | P2.3, P3.1 | source config, index script, `knowledge.py` |
| REQ-037 | Retention and deletion boundaries | P1.2, P2.2, P6.1 | lifecycle config, `retention.py`, cleanup evidence |
| REQ-038 | Pilot, GTM, roadmap separation | P6.2 | `docs/pilot-and-roadmap.md` |
| REQ-039 | Four-tool agent defined as code | P2.3, P3.1, P5.1, P6.1 | `agent/provision.py`, `agent/tools.py`, tool-allowlist evidence |
| REQ-040 | Like-for-like versus right-sized comparison | P4.2, P5.1 | `pricing/scenarios.py`, reports |
| REQ-041 | Concurrent isolated assessments | P2.2, P6.1 | `orchestration.py`, concurrency acceptance evidence |

## Planning Coverage

- 41 requirements mapped to 13 plan items.
- 46 implementation tasks embedded above.
- All 46 tasks have explicit task-level dependencies and observable completion checks in the Task Execution Checklist.
- All plan items have prerequisites, requirement references, and observable exit criteria.
- Missing requirement coverage: none.
- Service capabilities and production readiness remain unproven until their explicit gates are executed; traceability coverage does not mean implemented functionality.
