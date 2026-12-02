# Teams/Copilot publication - blocked live gate

These are action/topic **contracts**, not an exported deployable Copilot Studio solution.
No live Teams session or connector is claimed. Do not point Teams to the local POC
server: its token identity is a single local test architect, not delegated Entra auth.

After feasibility approval:

1. Select the licensed sandbox Copilot Studio environment and publish only to Teams.
2. Register the backend API audience and `Assessment.Access` delegated scope in Entra.
   Allowlist the connector client, tenant and architect identities. Prove caller identity
   reaches the backend independently of model-supplied fields.
3. Implement/validate cloud Blob/Queue, Foundry staging, Search and Content Safety adapters.
   Cloud activation currently fails closed; environment values alone do not enable it.
4. Build a custom OAuth connector from the action contract. Replace placeholders with
   verified tenant/audience/backend URLs. Split generic review actions into strongly
   typed connector operations and binary response schemas in the designer.
5. Implement the topic flow contract. Verify Teams supports the chosen file handoff;
   if direct upload/download does not work, obtain explicit approval for a protected
   upload handoff. No public container, anonymous link, chat-supplied owner or function key.
6. Publish and record synthetic start/status/evidence, ERP preview/confirmation,
   reapproval, and Word/Excel downloads from a licensed test user. Verify unrelated
   caller denial, stale approval denial, retention and interpreter-file cleanup.

Until that evidence exists, T002/T036 and live release acceptance remain blocked.
