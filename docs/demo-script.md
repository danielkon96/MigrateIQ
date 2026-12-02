# MigrateIQ demo recording script

Target length: about 4 minutes. A 2-minute cut is at the end.

## Before you record

1. In PowerShell, from the repo folder, run:
   `.\.venv\Scripts\python.exe -m migrateiq.showcase`
2. Open the `demo.html` path it prints. Set browser zoom to 110-125%.
3. From the same output folder, open `MigrateIQ-approved-r2.docx` and `MigrateIQ-approved-r2.xlsx` in separate windows so they are ready to switch to.
4. Turn off notifications. Keep the terminal output visible for the opening shot.

## Script

### 0:00 - 0:25 | Terminal with the command output

Say: "Partners spend weeks turning a server inventory export into a migration plan. MigrateIQ does that in seconds, and the architect stays in control. Here is a 300-VM manufacturing estate from a VMware export. One command profiles it, classifies it, sizes and prices it, and builds the reports."

### 0:25 - 1:00 | Tab 1, Inventory

Do: type `erp` in the search box, then `vm-004`, then `allocation-only`.

Say: "All 300 records were accepted, and every source row has a disposition, so nothing is silently dropped. 299 VMs have measured utilization. VM-300 has none, so it is sized from allocation and labeled that way. We never invent measurements. Every row traces back to its source record."

### 1:00 - 1:45 | Tab 2, Strategies and risks

Do: point at the findings table, then expand the guidance references at the bottom.

Say: "Every workload gets a six-R strategy with a rationale, evidence and confidence. They are marked provisional because we only have inventory data. The planted risks are all caught: Windows Server 2012 R2 past support, SQL Server 2014 past support, a measured oversized VM, and three tightly coupled ERP servers. Each finding has a severity, impact and mitigation, and cites dated guidance."

### 1:45 - 2:30 | Tab 3, Waves and costs

Say: "Waves respect dependencies. The ERP cluster has a dependency cycle, so those three servers stay together and are never split. Costs are monthly estimates. Pay-as-you-go prices all 300 VMs. Reservations price only the Linux VMs, so they show as incomplete. Hybrid Benefit has no eligibility information, so it stays unpriced rather than guessed. Unknown is never zero. The comparison below uses only the 299 measured VMs: allocated sizing against right-sized."

### 2:30 - 3:20 | Tab 4, Review and downloads

Do: point at the Before and After table.

Say: "Now the architect's control point. The request is: move the ERP cluster to wave 3. The system expands it to the whole protected group, shows that the dependent VM-005 must move from wave 2 to wave 4, and waits for confirmation. Confirming creates revision 2, which invalidates the earlier approval instantly. Waves, costs, citations and both reports regenerate, and the architect approves that exact revision. ERP moves from wave 1 to 3, and VM-005 from 2 to 4."

### 3:20 - 4:00 | Word and Excel files

Do: switch to the Word window and scroll through the summary, risks, cost table, limitations and citations. Then switch to Excel and show the Waves, Cost Scenarios, Totals and Review Audit sheets.

Say: "The Word business case has the executive summary, risks, waves, cost scenarios, limitations and citations. The Excel plan has row-level provenance and totals that reconcile to the cent. Both files carry the same revision number, and the audit sheet records who changed what, when and why. Nothing goes to a customer automatically. The architect decides what to share."

Optional close (10 seconds): "Under the hood the calculations are deterministic and tested, so the numbers can be defended in front of a customer."

## 2-minute cut

- Skip the search demo in tab 1 and read the 300 and 299 figures straight off the cards.
- Combine tabs 2 and 3 into about 40 seconds.
- Keep all of tab 4, and show only the Word cost table and the Excel audit sheet.
- Use the opening and the optional close.

## Things to avoid saying

- Do not call the prices live Azure prices. "Estimated cost" is accurate.
- Do not say the approval is clicked interactively. The page shows the review workflow that ran.
