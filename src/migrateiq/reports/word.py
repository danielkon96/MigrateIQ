import io
from collections import Counter

from docx import Document
from docx.shared import Inches, Pt


def table(document, headers: list[str], rows):
    out = document.add_table(rows=1, cols=len(headers))
    out.style = "Light Shading Accent 1"
    for cell, value in zip(out.rows[0].cells, headers):
        cell.text = value
    for row in rows:
        for cell, value in zip(out.add_row().cells, row):
            cell.text = "Unknown / unpriced" if value is None else str(value)
    return out


def render(view: dict) -> bytes:
    rev, status, brand = view["revision"], view["status"], view["branding"]
    doc = Document()
    doc.styles["Normal"].font.size = Pt(9)
    doc.add_paragraph(status.upper())
    doc.add_heading(brand["title"], 0)
    doc.add_paragraph(brand["partner_name"])
    doc.add_paragraph(f"Assessment {rev['assessment_id']} | Revision {rev['revision']} | {status.upper()}")
    if rev["costs"]["price_mode"] == "illustrative-synthetic":
        doc.add_paragraph(brand["offline_label"], style="Subtitle")
    doc.add_heading("Executive summary", 1)
    kind = "" if brand.get("presentation") else "synthetic "
    doc.add_paragraph(f"{len(rev['inventory']['workloads'])} {kind}workloads assessed. "
                      "Provisional VM-level recommendations require architect validation; no migrations executed.")
    doc.add_heading("Estate profile", 1)
    table(doc, ["Measure", "Value"], [(k, v) for k, v in rev["profile"].items() if not isinstance(v, (list, dict))])
    doc.add_paragraph(f"OS mix: {rev['profile']['os_mix']}")
    doc.add_heading("Strategies", 1)
    doc.add_paragraph(str(dict(Counter(r["strategy"] for r in rev["recommendations"]))))
    table(doc, ["VM", "Strategy", "Confidence", "Evidence / rationale"],
          [(r["workload"], r["strategy"], r["confidence"],
            f"{r['source']['file']} record {r['source']['row']}; {', '.join(r['citations'])}. {r['rationale']}")
           for r in rev["recommendations"]])
    doc.add_heading("Risks", 1)
    for risk in rev["risks"]:
        doc.add_paragraph(f"{risk['severity'].upper()} {risk['workload']} {risk['kind']}: {risk['impact']}. "
                          f"Mitigation: {risk['mitigation']}. "
                          f"Evidence: record {risk['source']['row']}; {', '.join(risk['citations'])}.")
    doc.add_heading("Waves", 1)
    counts = Counter(rev["waves"]["assignments"].values())
    table(doc, ["Wave", "VM count"], sorted(counts.items()))
    doc.add_paragraph("ERP and cycle/explicitly inseparable groups remain protected. Supplied dependencies only; "
                      "discovery completeness unknown. Citation: waf-reliability. Full record-level plan in Excel.")
    doc.add_heading("Cost scenarios", 1)
    table(doc, ["Scenario", "Compute subtotal USD/month", "Priced / unpriced", "Completeness"],
          [(name, item["totals"]["subtotal"],
            f"{item['totals']['priced']} / {item['totals']['unpriced']}",
            "Complete compute subset" if item["totals"]["complete"] else "Incomplete subtotal")
           for name, item in rev["costs"]["scenarios"].items()])
    if rev["costs"]["comparisons"]:
        doc.add_heading("Measured-only like-for-like comparison", 2)
        table(doc, ["Scenario / matched VMs", "Allocated", "Right-sized", "Delta USD/month"],
              [(f"{c['scenario']} / {c['count']}", c["allocated"], c["right_sized"], c["delta"])
               for c in rev["costs"]["comparisons"]])
    else:
        doc.add_paragraph("No measured comparable subset; no utilization-derived savings claim.")
    doc.add_heading("Assumptions and exclusions", 1)
    for key, value in rev["assumptions"].items():
        doc.add_paragraph(f"{key}: {value if value is not None else 'Unknown'}")
    doc.add_paragraph(rev["costs"]["exclusions"])
    doc.add_paragraph(view["rounding"])
    doc.add_heading("Limitations", 1)
    for text in rev["limitations"] + rev["inventory"]["findings"] + rev["waves"]["limitations"] + rev["costs"]["limitations"]:
        doc.add_paragraph(text, style="List Bullet")
    doc.add_heading("Citations and evidence", 1)
    for c in rev["evidence"]:
        doc.add_paragraph(f"[{c['id']}] {c['title']} | {c['url']} | version {c['version']} | "
                          f"retrieved {c['retrieved']} | owner {c['owner']}. {c['passage']}")
    doc.add_heading("Review status and audit", 1)
    if brand.get("presentation"):
        doc.add_paragraph(f"{status.upper()} revision {rev['revision']}. Approval applies to this exact revision. "
                          "The architect controls external sharing; no workload migration is performed.")
    else:
        doc.add_paragraph(f"{status.upper()} revision {rev['revision']}. Approval is a local POC workflow event, "
                          "not external architect sign-off or approval to migrate. Architect controls sharing.")
    for audit in rev["audit"]:
        doc.add_paragraph(str(audit))
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.footer.paragraphs[0].text = brand["footer"] + f" | r{rev['revision']} {status.upper()}"
    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()
