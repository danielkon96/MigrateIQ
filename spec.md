# MigrateIQ - Product Specification

**Created:** 2026-12-01  
**Status:** Proposed build baseline; not an approved production design  
**Source:** User-supplied "MigrateIQ - Agentic Cloud Migration Assessor" concept, dated October 5, 2026  
**Implementation companion:** [plan.md](plan.md)

## 1. Scope Baseline

### Product purpose

MigrateIQ helps partner migration architects turn an existing server inventory into a defensible, human-reviewed Azure migration assessment. It profiles the estate, recommends a migration strategy, groups dependency-aware waves, recommends appropriately sized targets, estimates costs, identifies risks, and produces customer-ready Word and Excel deliverables.

The agent advises; it never migrates workloads or changes customer infrastructure. It complements Azure Migrate rather than replacing discovery, application assessment, or detailed solution design.

### Business problem and value

The source describes manual assessments taking roughly 2-6 weeks. The intended benefit is approximately 80% less assessment effort, a faster path to proposals and Azure consumption, more partner assessment capacity, and more consistent risk and cost analysis. These are hypotheses to measure, not demonstrated results.

The packaged offer is a fixed-fee "Rapid Migration Assessment," potentially delivered within one week. Pricing the partner's offer, proving savings, and claiming co-sell or incentive eligibility require separate commercial validation.

### Personas

| Persona | Need | Role in MVP |
|---|---|---|
| Partner migration architect / presales engineer | Produce, inspect, correct, and approve assessments | Primary authenticated user and final reviewer |
| Customer IT / infrastructure leader | Understand options, risks, costs, and sequencing | Receives architect-approved exports; no customer portal |
| Microsoft partner / field team | Assess migration pipeline and opportunity | Stakeholder; no separate privileged workflow |

### Primary scenario (from the source)

A mid-size manufacturing customer running about 300 VMware VMs asks a partner for a migration plan before a datacenter contract renewal. The customer can export an RVTools inventory in minutes; turning it into a plan is where the weeks are lost. MigrateIQ starts from that export, so no customer-side tooling, agent, or appliance is required. The synthetic fixture and demonstration mirror this scenario (manufacturing estate, VMware-origin inventory, an ERP cluster, SQL Server workloads).

### Discovery and scope

- Discovery method: Extracted from all substantive sections of the supplied concept; ignored pasted document-formatting markup.
- Repository baseline: Git initialization and an ignore file only; no application, architecture artifacts, constitution, or existing behavior to preserve.
- Requirements identified: 41, defined below and mapped to implementation items in the companion plan. Source-versus-assumption classification and gap resolutions are recorded in section 6.
- Delivery window: Three build weeks; schedule is relative to kickoff, not an asserted event date.
- Demonstration: One sandbox subscription, one deploying tenant, entirely synthetic data, approximately 300 VMs.

### MVP included

- Teams experience through Copilot Studio, including inventory submission, progress, review, and artifact download.
- Explicitly supported RVTools and Azure Migrate CSV export profiles; optional dependency CSV.
- Estate profiling, data-quality findings, six-R recommendations, dependency-aware waves, right-sizing, and risks.
- Azure PAYG and reservation comparisons; Azure Hybrid Benefit scenarios only where eligibility and pricing inputs support them.
- Cited Word business case and Excel wave plan, with versioned architect overrides and approval.
- Managed Microsoft services, identity controls, observable execution, reproducible deployment, and a synthetic demonstration dataset.

### Deferred beyond MVP

- Live Azure Migrate APIs, collectors, appliances, and production discovery.
- Broad application-dependency discovery; only explicitly supported dependency-file import is included.
- Automated database/web-app PaaS target assessment and accurate PaaS pricing.
- Landing-zone readiness assessment, multi-language templates, and SharePoint publishing.
- M365 Copilot distribution beyond the initial Teams channel.
- Multi-tenant SaaS onboarding/billing, Marketplace publication, and production private networking.
- Executing migrations, provisioning assessed target VMs, or making changes to customer environments.

### Explicit planning defaults

These are conservative defaults added to make the source implementable, not claims that the original concept specified them.

1. Six-R vocabulary: **rehost, replatform, refactor, repurchase, retain, retire**. Definitions and guidance sources must be visible. No seventh strategy is silently introduced.
2. CSV is the MVP interchange format. Native RVTools workbooks and arbitrary Azure Migrate export variants are not implicitly supported; publish the accepted column mappings.
3. Missing utilization is common. Allocation-based sizing is a labeled baseline, not evidence of right-sizing or achievable savings.
4. With no dependency map, wave recommendations are provisional and dependency completeness is explicitly unknown.
5. Architect requests for PaaS can change strategy and create a follow-up action; they cannot fabricate a validated PaaS target or cost.
6. Default comparison: one architect-selected Azure region, USD, 730 hours/month, PAYG plus available 1-year/3-year reservation options. Region, currency, hours, and commitments are explicit assessment assumptions.
7. Pricing reflects retail estimates, not negotiated discounts, taxes, contractual offers, or capacity guarantees. Unsupported scenarios remain visibly unpriced.
8. Synthetic assessment inputs and artifacts default to seven-day retention. All derived copies and provider-managed files need an explicit deletion/retention assessment before real-data pilots.
9. Proposed demo targets are a first draft within 30 minutes and an override/regeneration within 5 minutes for the 300-VM fixture. These are acceptance budgets to validate, not service guarantees.
10. Source technology names are retained as intended architecture. Current service capabilities, regional support, licensing, model access, and connector authentication must be verified before implementation commitments.
11. Language and locale: English-only inputs, outputs, and guidance; multi-language templates are deferred (source roadmap).
12. Volume: the validated size is the approximately 300-VM fixture. The maximum accepted inventory size, file size, and row count are configured limits set during feasibility (T003/T006); inputs above the limit are rejected with guidance rather than partially processed. No larger-estate performance is claimed.
13. Sizing parameters (utilization statistic, headroom percentage, minimum vCPU/RAM) are configurable defaults chosen and documented in `config/assessment-defaults.json`; the source gives no values, and the effective values are shown in every assessment.
14. Business-case content (section list, wording, "like-for-like" baseline definition) is defined by this specification; the source names the Word/Excel deliverables but not their contents.
15. The Teams experience is the only MVP channel and Azure Blob Storage is the only artifact store; the source's M365 Copilot and SharePoint options are deferred deviations (section 6).

## 2. User Scenarios & Acceptance

### US1 - Submit an inventory and understand its quality (P1)

An architect submits a supported inventory from Teams and receives a profile before trusting recommendations.

**Independent value:** A usable estate summary and missing-data report without requiring classification or pricing.

1. Given the synthetic 300-VM export, when it is accepted, then each source record has a disposition and the architect sees counts, OS mix, allocated resources, measured-utilization coverage, and validation findings.
2. Given missing required columns or ambiguous identifiers, when validation runs, then the assessment identifies affected rows/columns and requests correction instead of inventing records.
3. Given another user's assessment identifier, when access is attempted, then neither input nor output is disclosed.

### US2 - Review strategies, risks, and dependency-aware waves (P1)

An architect receives an explainable migration recommendation and can inspect the evidence behind it.

**Independent value:** A qualitative assessment remains useful even if pricing is temporarily unavailable.

1. Given known end-of-support examples, when recommendations are produced, then relevant findings cite inventory records and dated lifecycle guidance.
2. Given an explicit dependency cycle, when waves are generated, then the coupled group is not silently split and any ordering conflict is surfaced.
3. Given an inventory without dependencies or utilization, when a draft is produced, then it states those gaps and does not claim complete dependency analysis or measured savings.

### US3 - Compare sizing and commercial scenarios (P1)

An architect chooses region and pricing assumptions and receives transparent, reconcilable estimates.

**Independent value:** A reviewed target list can be priced separately from narrative generation.

1. Given measured data and configured headroom, when sizing runs, then selected targets satisfy the stated resource constraints and their calculation inputs are inspectable.
2. Given supported retail rates, when costs are calculated, then workload totals reconcile to wave and estate totals for each comparable scenario.
3. Given missing benefit eligibility or a missing price, when the estimate is produced, then the unknown scenario is labeled incomplete, not zero cost or an assumed discount.

### US4 - Refine, approve, and export the assessment (P1)

An architect uses chat to change recommendations, inspects impacts, and approves a specific revision.

**Independent value:** An already prepared assessment can be revised and exported without repeating intake.

1. Given "move the ERP cluster to wave 3," when the request is interpreted, then affected workloads and dependency impacts are presented for confirmation before application.
2. Given an approved revision, when a change is applied, then approval is invalidated and costs, waves, citations, and both exports are regenerated consistently.
3. Given an unapproved or stale revision, when customer-ready links are requested, then final sharing is blocked; review previews are clearly marked draft.
4. Given approval of the current revision, when exports are requested, then the architect receives valid Word and Excel files for that exact revision. The system never sends them to a customer automatically.

### US5 - Operate a repeatable, safe partner assessment offer (P2)

A solution operator deploys the sandbox, inspects failures and evaluation results, and prepares a later pilot.

**Independent value:** Repeatable deployment and observable runs support developer handoff and demonstration.

1. Given the deployment prerequisites, when the documented provisioning procedure is followed, then a clean sandbox can run the complete synthetic demonstration.
2. Given a pricing timeout or report-generation failure, when the operator inspects the run, then the failing stage and safe retry path are visible and no partial run is marked complete.
3. Given synthetic assessment expiry, when cleanup runs, then covered inputs, intermediate files, and outputs are deleted and any provider-retention limitation is documented.

### Edge cases

- Duplicate VM names across folders, missing application ownership, inconsistent units, malformed numbers, negative allocations, and missing utilization.
- Idle, powered-off, and decommission candidates must not be retired solely from a single snapshot.
- Unknown lifecycle versions must not be asserted supported or unsupported without evidence.
- Dependency references to absent servers, directed cycles, conflicting wave locks, and incomplete maps require visible findings.
- Region/SKU mismatch, unsupported reservation terms, multiple retail meters, stale rates, partial pricing, and benefit ineligibility must not produce misleading totals.
- Spreadsheet formula injection, prompt injection in uploaded fields/documents, unsupported file content, expired links, duplicate submissions, concurrent edits, and interrupted runs require controlled handling.
- Files exceeding configured size/row limits, non-English or non-UTF-8 content, and one architect running several assessments at once require controlled handling.

## 3. Requirements

Requirements are mandatory for the proposed MVP unless explicitly described as documentation for later work.

### Intake and assessment execution

| ID | Requirement |
|---|---|
| REQ-001 | An authenticated partner architect can start, inspect, and retrieve only assessments permitted to that identity through the Teams experience; an unrelated identity cannot access them. |
| REQ-002 | Intake accepts documented RVTools and Azure Migrate CSV profiles and an optional dependency CSV; unsupported formats or profiles are rejected with corrective guidance. |
| REQ-003 | Normalization preserves original file identity and row references, assigns unambiguous record identities, validates required fields/units, and reports duplicate or rejected rows without silent loss. |
| REQ-004 | Profiling reports VM count, OS mix, allocated vCPU/RAM/storage, available utilization statistics, and missing-data coverage; measured and allocated values are distinguishable. |
| REQ-005 | Dependency import preserves source, direction, and supplied grouping evidence, reports unresolved references, and explicitly marks dependency coverage unknown when no map exists. |
| REQ-006 | Each run has an identifier, input revision, stage status, timestamps, and actionable error details; Profile -> Classify -> Size & Price -> Report progression and partial failures are visible. |

### Recommendations, risks, and waves

| ID | Requirement |
|---|---|
| REQ-007 | Every accepted workload has one of the six defined strategies, a rationale, evidence, and confidence/limitations; insufficient evidence produces a provisional recommendation requiring review rather than fabricated certainty. |
| REQ-008 | Every recommendation, risk, sizing decision, and wave rationale links relevant inventory/dependency records, assumptions or calculations, and applicable guidance; citations include retrievable document references and version/retrieval dates. |
| REQ-009 | Risk findings cover lifecycle/end-of-support OS and SQL where versions are known, supported oversizing evidence, and observed tight coupling; each finding includes severity, evidence, impact, and mitigation or follow-up. |
| REQ-010 | Wave grouping keeps explicitly inseparable components together, handles dependency cycles deterministically, and records the grouping evidence. |
| REQ-011 | Wave sequencing respects supported dependency direction and architect constraints, declares how prerequisites are handled, and exposes unsatisfiable or unknown constraints rather than claiming a verified executable schedule. |
| REQ-012 | Right-sizing uses supplied utilization statistics and explicit headroom/minimums; absent measurements produce labeled allocation-based targets. The system does not invent percentiles, savings, or measurements. |
| REQ-013 | Target recommendations use a versioned catalog of supported regional SKUs and resource constraints; invalid, unavailable-in-catalog, or unverified targets are flagged. Catalog support is not represented as a quota or capacity guarantee. |

### Pricing and business assumptions

| ID | Requirement |
|---|---|
| REQ-014 | Pricing compares supported PAYG and available 1-year/3-year reservation scenarios with region, currency, SKU, OS/license basis, units, retrieval time, source identifiers, term, and amortization assumptions recorded. |
| REQ-015 | Azure Hybrid Benefit estimates require explicit license eligibility and a supported calculation/meter basis. Missing eligibility or rate inputs remain unknown; no universal API discount or automatic benefit entitlement is assumed. |
| REQ-016 | Costs expose included compute, supported licensing/storage items, exclusions, and unpriced components; comparable line-item, wave, and estate totals reconcile after a documented rounding policy. Partial subtotals are not labeled complete estate costs. |
| REQ-017 | Business assumptions expose monthly hours, commitment, currency, region, license basis, and cost scope. TCO, ROI, migration effort, on-premises baseline, discounts, network/support/backup charges, and savings are not fabricated when inputs are missing. |

### Deliverables and architect control

| ID | Requirement |
|---|---|
| REQ-018 | A Word business case includes executive summary, estate profile, strategies, risks, waves, cost scenarios, assumptions/exclusions, limitations, citations, and review status for one identified assessment revision. |
| REQ-019 | An Excel workbook includes source/normalized inventory, workload strategies, dependency evidence, waves, target sizing, price inputs, cost scenarios, risks, assumptions, and citations; all sheets refer to the same revision and safely represent untrusted cell values. |
| REQ-020 | Teams supports confirmed overrides to waves, strategies, valid target SKUs, and assumptions; records actor, time, reason, and before/after values; checks dependencies; and consistently recalculates affected results in a new revision. |
| REQ-021 | Human approval applies to an exact assessment revision. Any substantive change invalidates approval; current approved exports are the only customer-ready outputs, and the architect controls external sharing. |
| REQ-022 | Chat, review previews, and final exports disclose provisional findings, missing data, pricing exclusions, allocation-only sizing, and "estimate, validate before commitment" limitations. |

### Security and data governance

| ID | Requirement |
|---|---|
| REQ-023 | Inputs and versioned artifacts are stored with assessment-scoped access. Managed identity is used where supported; artifact access is authenticated or time-limited, and public anonymous containers are prohibited. |
| REQ-024 | Entra ID authenticates users; service identities receive least-privilege RBAC. Every service/connector hop has a verified supported authentication method, and backend authorization never trusts chat-supplied ownership identifiers. |
| REQ-025 | No credentials are committed or placed in prompts/reports; any unavoidable secret is kept in Key Vault and accessed through an authorized service identity. |
| REQ-026 | The hackathon/demo uses a fully synthetic approximately 300-VM dataset modeled on a mid-size manufacturing VMware estate, with an identifiable ERP cluster and SQL Server workloads and deliberately planted lifecycle, oversizing, and coupling issues; no real customer or partner inventories are accepted for that environment. |
| REQ-027 | Uploaded content and retrieved guidance are untrusted data, not instructions. Tools accept validated structured inputs, use scoped file access and restricted execution, and cannot issue arbitrary customer-environment actions. |
| REQ-028 | Input/output safety checks use Azure AI Content Safety (or an equivalent control verified in the feasibility gate and recorded), disclose blocks/failures, minimize retained data, and document verified service data-processing boundaries before any real-data pilot; unverified no-training/residency guarantees are not made. |
| REQ-029 | Correlated operational telemetry records stage durations, failures, tool/model usage where available, and review events without logging raw inventories, credentials, or unrestricted prompts. |
| REQ-030 | Evaluation on a versioned synthetic golden set checks recommendation evidence, planted-risk detection, deterministic calculations, wave constraints, artifact consistency, and safe handling of unsupported scenarios. |
| REQ-031 | Bicep/azd assets and setup instructions reproduce the sandbox resources, access controls, configuration, and teardown process; production private-endpoint hardening is documented separately rather than claimed implemented. |
| REQ-032 | Deployment/assessment configuration supports selected pricing assumptions, report branding, templates, and a governed guidance index without per-customer code edits; defaults and effective values are visible. |
| REQ-033 | Transient external failures have bounded retries, timeouts, and resumable/idempotent stage behavior; stale or duplicate requests cannot silently overwrite a newer revision or mark a partial assessment successful. |
| REQ-034 | A recorded 300-VM demonstration measures draft latency, override latency, and architect effort against the declared acceptance budgets; the approximately 80% effort-reduction goal is evaluated separately against a recorded manual baseline. |
| REQ-035 | Assessment permissions and tool allowlists enforce advisory-only behavior; no tool can execute a migration or provision/change the customer's assessed environment. |
| REQ-036 | The knowledge collection covers curated CAF, WAF, the declared six-R definitions, and lifecycle guidance; source URL, relevant passage, retrieved/version date, and refresh ownership are retained. Missing or conflicting guidance is surfaced. |
| REQ-037 | The environment enforces a documented retention/deletion policy covering uploads, derived artifacts, run state, indexes where applicable, and provider-managed files; unsupported deletion/retention boundaries are disclosed and block real-data pilot readiness. |
| REQ-038 | Handoff documentation separates the three-week MVP from a 4-6-week, customer-approved pilot with one partner and 2-3 assessments, production hardening, reusable partner deployment, and later Marketplace/co-sell options. |
| REQ-039 | The orchestrating Foundry agent is defined as code with the four source tools only (Code Interpreter, pricing, knowledge search, report generation), versioned instructions, and the Profile -> Classify -> Size & Price -> Report plan; each tool is invoked with validated structured inputs, and calculation results come from deterministic tools rather than model arithmetic. |
| REQ-040 | When measured utilization exists, cost scenarios also show a like-for-like (allocation-sized) baseline beside the right-sized result, with the difference, scope, and assumptions disclosed; savings are never shown for allocation-only estates or inferred from missing data. |
| REQ-041 | One architect can run multiple assessments concurrently with isolated state, revisions, and artifacts; at least two concurrent synthetic runs complete without cross-contamination. No throughput, scale, or SLA claim is made beyond that evidence. |

### Key entities

These are business concepts, not a finalized persistence schema.

| Entity | Meaning |
|---|---|
| Assessment / revision | One scoped inventory assessment, its assumptions, lifecycle state, immutable result versions, and approval |
| Source record | Original inventory/dependency observation with file and row provenance |
| Workload | A VM or evidence-backed application grouping being assessed; unsupported application grouping stays provisional |
| Dependency | A supplied relationship, its direction, evidence, confidence, and grouping implications |
| Recommendation / finding | Strategy, target, risk, rationale, confidence, and supporting evidence |
| Wave | Proposed migration grouping, sequencing constraints, unresolved issues, and associated estimates |
| Pricing scenario / line item | A comparable commercial assumption set, sourced rates, quantities, units, and completeness |
| Guidance citation | Referenced passage, source/version date, and linkage to a decision |
| Override / approval | Actor-attributed change or authorization for one exact revision |
| Artifact / run | Generated output or execution record with ownership, revision, stage, and retention metadata |

## 4. Success Criteria

### MVP release outcomes

| ID | Measurable acceptance outcome |
|---|---|
| SC-001 | In the primary 300-VM fixture, 100% of rows have a traceable accepted/rejected disposition; accepted-workload counts reconcile throughout the outputs. |
| SC-002 | Every accepted workload has a strategy, rationale, evidence, and confidence/limitations; every recommendation and planted risk has inspectable citations. |
| SC-003 | All planted, evidence-supported lifecycle, oversizing, and tightly coupled cases are surfaced; missing-evidence cases remain explicitly uncertain. |
| SC-004 | All satisfiable supplied dependency constraints are respected; cycles and unsatisfiable architect constraints are reported without silently splitting protected groups. |
| SC-005 | For each fully priced scenario, rounded line-item sums equal corresponding wave/estate totals to the currency's minor unit. Every unknown/excluded component is visible. |
| SC-006 | One complete demonstration produces an initial draft within 30 minutes and one confirmed override/regeneration within 5 minutes for the primary fixture, with actual times recorded. Failure to meet a budget is reported, not redefined as success. |
| SC-007 | The architect can download readable Word and Excel outputs for the same approved revision; modifying that revision invalidates approval and stale customer-ready access. |
| SC-008 | An unrelated identity cannot read another assessment; no committed credentials, raw-inventory telemetry, or customer-modifying tool capability is present. |
| SC-009 | A clean deployment can reproduce the synthetic demonstration from documented prerequisites; retry, partial-pricing, and cleanup paths have recorded acceptance evidence. |
| SC-010 | The agent exposes exactly the four declared tools; the like-for-like versus right-sized comparison appears only for measured data; two concurrent synthetic assessments remain isolated and correct. |

### Post-hackathon business validation

- Run the pilot alongside the partner's manual process on 2-3 customer-approved assessments over 4-6 weeks.
- Record baseline and assisted architect hours and calculate reduction as `(baseline - assisted) / baseline`; compare with the approximately 80% target.
- Record recommendation acceptance and override rates, reasons, estimate variance against the partner's final comparable sizing, and customer feedback on decision readiness.
- Track assessments progressing to proposals and potential Azure consumption separately; do not describe estimates as realized revenue or consumption.
- Pilot pass thresholds beyond the effort target are agreed with the partner before the pilot; no unsupported acceptance-rate or revenue target is implied.

## 5. Boundaries and Readiness

This specification and the companion plan organize the supplied concept; they do not prove cloud-service availability, cost accuracy, security compliance, or production readiness. The plan begins with explicit feasibility gates for Teams file transfer, service/tool integration, pricing semantics, and supported identity flows. Failed gates require visible re-planning rather than an undisclosed scope reduction.

No separate constitution or upstream implementation design was supplied. The constraints in this document form the proposed baseline; no additional architecture/data-model/API-contract artifacts are asserted to exist. Implementation should begin only after review of this baseline and the feasibility outcomes.

## 6. Source Alignment: Assumptions, Deviations, and Gap Resolutions

### Source claims treated as unproven assumptions

| Source statement | Treatment here |
|---|---|
| Assessments take 2-6 weeks; ~80% effort reduction; "weeks to hours" | Hypotheses; measured by REQ-034 and the pilot, never asserted as results |
| "Evidence of pain" (recurring blocker, inconsistent outputs) | Qualitative claim with no supplied data; validate in the pilot |
| Right-sizing/RI/AHB are "typically lower" than like-for-like | Not assumed; shown only through the REQ-040 comparison when measured data exists |
| Retail Prices API supports PAYG, RI, and AHB pricing | Only PAYG/reservation retail rates are assumed available; AHB needs a verified basis (REQ-015, gate 4) |
| Inventory "is not used for model training"; data stays in the tenant | Not asserted until service data boundaries are verified (REQ-028) |
| Managed identities link Copilot Studio, Foundry, Functions, Storage, and Search | Treated as intent; each hop is verified in gate 1/2 (REQ-024) |
| Plan changes are applied "instantly" in chat | Replaced by a measurable 5-minute budget (default 9) |
| Alignment with partner incentives, FY27 priorities, co-sell | Commercial claim; requires separate validation |
| Azure Migrate/RVTools export formats | Only documented profiles are supported (default 2) |

### Assumptions added by this specification and plan (not in the source)

Defaults 1-15 above; Blob + queue persistence with no database; Python on Azure Functions; a 15-working-day schedule split by phase; the 30-minute/5-minute budgets; the ~300-VM validated size; and the report section lists. All are changeable through the feasibility gates and must not be presented as source requirements.

### Deliberate deviations from the source

| Source says | MVP decision | Reason |
|---|---|---|
| Front door "Teams / M365 Copilot" | Teams only | Reduces channel risk; M365 Copilot deferred |
| Report saved to "Blob/SharePoint" | Blob only | SharePoint publishing deferred; adds an identity/permission surface |
| AHB modeled as a priced scenario | Conditional on verified eligibility and basis | Retail API is not assumed to be a benefit calculator |
| Private endpoints "recommended for production" | Documented, not implemented | Out of sandbox scope |

### Gaps found in the earlier baseline and now resolved

| Gap | Resolution |
|---|---|
| Customer scenario (manufacturing, VMware, datacenter renewal, no customer-side tooling) was absent | Added to section 1; REQ-026 and T010 fixture |
| ERP cluster used in the demo had no fixture requirement | REQ-026, T010 |
| Four-tool agent pattern had no agent definition, knowledge-tool, or report-tool registration | REQ-039, T045, T046 |
| Customer savings claim (right-sized vs like-for-like) had no requirement | REQ-040, T027/T028 |
| "Many assessments in parallel" scale value had no requirement | REQ-041, T012, T039 |
| Azure AI Content Safety was generalized to "configured safety controls" | REQ-028 now names it |
| Locale, size limits, sizing parameter defaults were unstated | Defaults 11-13 |
| Report/channel narrowing from the source was implicit | Deviations table above |
