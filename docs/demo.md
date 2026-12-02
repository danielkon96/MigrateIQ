# Two separate demonstrations

## A. Working connection-free POC

After installing dependencies (README), disconnect the network if desired:

```powershell
.\.venv\Scripts\python.exe -m migrateiq.demo
```

No `.env`, Azure login, server, credentials or Docker required. This is a scripted dry run,
not a Teams session or an LLM conversation. It prints a unique `demo.html` path; double-click
that file. All CSS, JavaScript and data are embedded; no CDN, fetch or external asset.

1. **Inventory:** 300 generated manufacturing VMs, RVTools-compatible profile, 300 row
   dispositions and reconcilable allocations. 299 measured; VM-300 remains allocation-only.
   Search the table for `ERP`, `vm-004` or `allocation-only`.
2. **Strategies and risks:** 300 low-confidence conservative rehost recommendations.
   See Windows Server 2012 R2 standard-support expiry (ESU unknown), SQL Server 2014,
   measured oversizing on VM-004, and three coupled ERP VMs. Citations are retained summaries.
3. **Waves and costs:** supplied cycle keeps ERP together. Displayed prices are invented
   synthetic illustrations. PAYG has all 300 compute lines; Linux reservation subsets are
   partial. AHB is unpriced. SQL/storage/network/etc. remain excluded, not zero.
   Comparisons use the same measured-only subset.
4. **Review and downloads:** the runner first simulates approval of r1, previews "ERP to
   wave 3", explicitly confirms the preview token, invalidates r1, regenerates r2 and
   simulates reapproval. ERP VMs 001-003 move 1 -> 3; consumer VM-005 moves 2 -> 4.
   Download Word and Excel r2 from the local page. Both were reopened and checked.

Outputs alongside HTML: `sample-inventory.csv`, `sample-dependencies.csv`, `summary.json`,
`assessment-r2.json`, local synthetic database, approved Word and Excel. Do not treat
scripted local approval as human architect sign-off.

For manual API-driven confirmation instead of the scripted path, use the loopback server
and request shapes in operations. Real human interaction can independently preview,
confirm, run and approve. The offline walkthrough itself never calls any service.

## B. Required live product demonstration - not yet available

Follow feasibility/setup/operations and Copilot publication instructions after approved
resource provisioning and integration work. Run the same synthetic journey from Teams,
prove Entra caller ownership, hosted Code Interpreter staging and four-tool execution,
Search citations, Content Safety, real storage/queues and provider deletion. Use live
retail mode explicitly and record actual model/tool costs and end-to-end timings.

The public pricing adapter was independently probed successfully. That is not evidence
that the full Teams/Foundry product works. No recording of a live demonstration exists.

## Recorded local evidence

Golden evaluation on 2026-12-02 UTC: 300/300 rows, six planted findings (1 OS, 1 SQL,
1 oversizing, 3 coupling); ERP/dependent movements as above; draft 2.687 seconds,
override through revised approved exports 3.937 seconds. Final CLI demo: 2.844/3.906 seconds.
These are local timings, not cloud SLA or live SC-006 acceptance.
