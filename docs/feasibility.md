# Feasibility register - 2026-12-01

**Decision: NO-GO for live deployment/channel acceptance. GO for explicitly local synthetic development only under the user's fallback.**

No resources were provisioned. An Azure CLI login exists; that does not establish approval, sandbox ownership, model access, licenses, quotas, or spending authority. No subscription identifiers are published here.

| Gate | Actual evidence | Decision / remaining operator evidence |
|---|---|---|
| Runtime | Local Python 3.11.9; Functions v4/v2 programming model proposed. [Runtime support](https://learn.microsoft.com/azure/azure-functions/supported-languages), consulted 2026-12-01 | Local GO; verify selected Linux hosting SKU support before provisioning |
| Teams and identity | No Copilot environment, published agent, licensed test user, API audience, or consented connector supplied | BLOCKED: prove Entra caller -> action -> backend ownership checks, authenticated synthetic upload, polling and binary downloads |
| Foundry/interpreter | No project/model endpoint, approved API generation or hosted file-transfer proof | BLOCKED: verify region/model quota, deployment, four-tool binding, structured results, staged files, timeout, deletion and safety |
| Search / safety | No index/endpoint, role grants or policy supplied | BLOCKED: prove retrieval/version retention and input/output Content Safety rejection/failure |
| CSV | Local explicit RVTools-compatible and Azure-Migrate-compatible profiles selected; generator validation performed in Phase 2 | Local only; operator must verify mappings against chosen vendor exports without real data |
| Retail API | Public GET for eastus Standard_D2s_v5 succeeded; Linux Consumption 0.096 USD/hour, effective 2021-11-01, meter 36cc2454-47d7-517f-884f-be4d6b7efa55. Spot/Low Priority also returned, illustrating required filtering | Public endpoint GO; reservation/Windows/license composition verified by adapter evaluation, not a universal quote |
| Regional targets | Dsv5 catalog is a constrained development baseline | BLOCKED: verify region SKU API, subscription restrictions and capacity; catalog is not capacity assurance |
| AHB | Eligibility and supported license basis not supplied | NO-GO for priced AHB; unknown explicitly retained |
| Costs/licenses/quotas | No approved budget, hosting SKU quotation, Copilot licenses or model quota evidence | BLOCKED; obtain operator monthly envelope and alert threshold before deployment |

## Boundaries and permissions

Advisory only. Never grant target-subscription Contributor, VM write, migration execution, arbitrary shell/network tools or customer messaging permissions. Backend identity should access only its assessment container/queue and selected AI/Search services. Caller and service tokens are independently validated.

Blob authorization does not imply hosted interpreter access. A future adapter must stage only revision-authorized bytes through the chosen Foundry file API, retain provider file IDs, and delete them on expiry. No public blob handoff.

Seven-day synthetic expiry covers local artifacts and revisions; provider-managed files/traces require explicit deletion and verified service retention. No no-training, tenant-only processing or residency promise is made. Real-data pilots are prohibited until operator governance review.

## Live activation prerequisites

Populate ignored `.env` using `.env.example`, then follow setup and operations guidance. Supplying values alone does not implement or validate missing cloud integrations. Record tenant licenses, region/model access and quota, selected supported API versions, sandbox budget and approval, service RBAC, data-processing terms, authenticated Teams file/status/download proof, interpreter file cleanup and Content Safety evidence here before changing the NO-GO.
