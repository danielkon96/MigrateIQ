import io
import json
from decimal import Decimal

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill


def inert(value):
    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=True)
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@", "\t", "\r", "\n")):
        return "'" + value
    return value


def numeric(value):
    return Decimal(value) if value is not None else None


def sheet(workbook, name, headers, rows, revision):
    ws = workbook.create_sheet(name)
    ws.append(["Assessment", revision["assessment_id"], "Revision", revision["revision"]])
    ws.append(headers)
    for row in rows:
        ws.append([inert(v) for v in row])
    ws.freeze_panes = "A3"
    ws.auto_filter.ref = f"A2:{ws.cell(ws.max_row, len(headers)).coordinate}"
    for cell in ws[2]:
        cell.font = Font(color="FFFFFF", bold=True)
        cell.fill = PatternFill("solid", fgColor="17365D")
    for column in ws.columns:
        letter = column[0].column_letter
        ws.column_dimensions[letter].width = min(60, max(14, max(len(str(c.value or "")) for c in column) + 2))
    money_columns = {"Cost Scenarios": (4,), "Totals": (2,), "Measured Comparison": (3, 4, 5)}
    for row in ws.iter_rows(min_row=3):
        for column in money_columns.get(name, ()):
            row[column - 1].number_format = '#,##0.00'
    return ws


def render(view: dict) -> bytes:
    rev = view["revision"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Overview"
    ws.append(["Assessment", rev["assessment_id"]])
    ws.append(["Revision", rev["revision"]])
    ws.append(["Status", view["status"]])
    ws.append(["Price mode", rev["costs"]["price_mode"]])
    mode = rev["costs"]["price_mode"]
    ws.append(["Notice", view["branding"]["offline_label"] if mode == "illustrative-synthetic"
               else "Retail estimate, not quote" if mode == "live-retail"
               else "Estimate - validate before commitment"])
    ws.column_dimensions["A"].width = 20
    ws.column_dimensions["B"].width = 80
    records = rev["inventory"]["workloads"]
    hidden = {"Synthetic"} if view["branding"].get("presentation") else set()
    raw_rows = {r["record"]: {k: v for k, v in r["values"].items() if k not in hidden}
                for r in rev["inventory"]["source_rows"]}
    sheet(wb, "Source Inventory", ["ID", "File", "SHA256", "Record", "Disposition", "Original fields"],
          [(d["record_id"], records[0]["source"]["file"] if records else "inventory",
            rev["inventory"]["file_sha256"], d["row"], d["status"] + ": " + d["message"], raw_rows.get(d["row"]))
           for d in rev["inventory"]["dispositions"]], rev)
    sheet(wb, "Normalized Inventory", ["ID", "Name", "vCPU", "RAM GiB", "Storage GiB", "OS", "Application",
                                      "SQL Version", "CPU Avg %", "RAM Avg %", "Source"],
          [(w["id"], w["name"], w["vcpu"], w["memory_gib"], w["storage_gib"], w["os"], w["application"],
            w["sql_version"], w["cpu_percent"], w["memory_percent"], w["source"]) for w in records], rev)
    sheet(wb, "Strategies", ["VM", "Strategy", "Rationale", "Confidence", "Provisional", "Limitations", "Citations", "Source"],
          [(r["workload"], r["strategy"], r["rationale"], r["confidence"], r["provisional"],
            r["limitations"], r["citations"], r["source"]) for r in rev["recommendations"]], rev)
    sheet(wb, "Dependency Evidence", ["Consumer", "Prerequisite", "Inseparable", "Source"],
          [(e["consumer"], e["prerequisite"], e["inseparable"], e["source"]) for e in rev["dependencies"]["edges"]], rev)
    sheet(wb, "Waves", ["VM", "Wave", "Group", "Rationale", "Citations", "Source"],
          [(vm, group["wave"], group["members"], group["rationale"], group["citations"], group["sources"])
           for group in rev["waves"]["explanations"] for vm in group["members"]], rev)
    sheet(wb, "Target Sizing", ["VM", "Target", "Baseline", "Mode", "Calculation", "Catalog", "Limitations", "Source"],
          [(s["workload"], s["target_sku"], s["baseline_sku"], s["mode"], s["calculation"],
            s["catalog_version"], s["limitation"], s["source"]) for s in rev["sizing"]], rev)
    all_lines = [(name, line) for name, scenario in rev["costs"]["scenarios"].items() for line in scenario["lines"]]
    sheet(wb, "Price Inputs", ["Scenario", "VM", "SKU", "Rate evidence", "Included", "Excluded"],
          [(name, line["workload"], line["sku"], line["rate_evidence"], line["included"], line["excluded"])
           for name, line in all_lines], rev)
    sheet(wb, "Cost Scenarios", ["Scenario", "VM", "Wave", "Compute USD per month", "Price state"],
          [(name, line["workload"], line["wave"], numeric(line["amount"]),
            "priced" if line["amount"] is not None else "unknown - not zero") for name, line in all_lines], rev)
    sheet(wb, "Totals", ["Scenario", "Compute subtotal USD", "Complete compute scope", "Priced", "Unpriced", "Wave subtotals"],
          [(name, numeric(scenario["totals"]["subtotal"]), scenario["totals"]["complete"],
            scenario["totals"]["priced"], scenario["totals"]["unpriced"], scenario["totals"]["waves"])
           for name, scenario in rev["costs"]["scenarios"].items()], rev)
    if rev["costs"]["comparisons"]:
        sheet(wb, "Measured Comparison", ["Scenario", "VMs", "Allocated USD", "Right-sized USD", "Delta USD", "Scope"],
              [(c["scenario"], c["count"], numeric(c["allocated"]), numeric(c["right_sized"]), numeric(c["delta"]), c["scope"])
               for c in rev["costs"]["comparisons"]], rev)
    sheet(wb, "Risks", ["VM", "Kind", "Severity", "Impact", "Mitigation", "Citations", "Source"],
          [(r["workload"], r["kind"], r["severity"], r["impact"], r["mitigation"], r["citations"], r["source"])
           for r in rev["risks"]], rev)
    sheet(wb, "Assumptions", ["Key", "Value"], list(rev["assumptions"].items()) +
          [("rounding", view["rounding"]), ("exclusions", rev["costs"]["exclusions"])] +
          [("limitation", text) for text in rev["limitations"] + rev["waves"]["limitations"] + rev["costs"]["limitations"]], rev)
    sheet(wb, "Citations", ["ID", "Title", "URL", "Version", "Retrieved", "Owner", "Passage"],
          [(c["id"], c["title"], c["url"], c["version"], c["retrieved"], c["owner"], c["passage"])
           for c in rev["evidence"]], rev)
    sheet(wb, "Review Audit", ["Actor", "Time", "Reason", "Before", "After"],
          [(a["actor"], a["time"], a["reason"], a["before"], a["after"]) for a in rev["audit"]], rev)
    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
