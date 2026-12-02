# Implementation assumptions

1. The latest request authorizes implementation and local synthetic evaluation, not billable resource provisioning. No Azure resource will be created without explicit operator approval.
2. The fallback instruction authorizes an **offline development path** while live feasibility gates remain blocked. It does not waive those gates or certify the required Teams experience. Tasks with unmet live prerequisites remain unchecked, even when local implementation exists.
3. Python 3.11 (observed locally: 3.11.9), Functions v4/Python programming model v2 is the development baseline. Reconfirm hosting support before deployment.
4. Supported CSVs are explicitly defined interchange profiles, not certification of every RVTools or Azure Migrate export. A VM is the initial workload unit; application labels do not establish discovered dependencies.
5. Local execution uses a private, file-backed SQLite store as a development substitute for Blob/Queue. No local identity is an Entra credential. Cloud activation fails closed until adapters/integration are validated.
6. Synthetic tags are required on every row; they are an operator attestation, not a detector of real data. Only the provided generator is authorized for the demo.
7. Default region eastus, USD, 730 hours/month, 25% headroom, minimum 2 vCPU/8 GiB, maximum 1 MiB/1,000 inventory rows, UTF-8 English labels, seven-day retention. Limits exceed the validated 300-VM fixture, not a performance claim.
8. Local guidance consists of versioned editorial summaries linked to official references, not copied source passages or a verified Azure AI Search index. Local rule-based recommendations are provisional, not Foundry output.
9. No AHB entitlement, SQL licensing, storage, network, backup, support, ROI, or on-premises baseline is inferred. Unknown prices remain null. Windows reservations are unpriced until license composition is verified.
10. Tests and report readers establish structural document validity, not human architect acceptance. Live timing/model cost, Teams, cloud safety, hosted interpreter, resource access and deployment remain separate acceptance work.
11. The user's follow-up explicitly requests an additional connection-free dry-run POC. Its default pricing is deterministic **illustrative synthetic rates**, not cached/live Azure prices; all outputs label that distinction. Expected absence of cloud settings is not an error in offline mode. Live mode remains separate and never falls back to illustrative prices.
