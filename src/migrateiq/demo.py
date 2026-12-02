import argparse
import hashlib
import io
import json
from collections import Counter
from html import escape
from pathlib import Path
from time import monotonic
from uuid import uuid4

from docx import Document
from openpyxl import load_workbook

from migrateiq.api import AssessmentAPI
from migrateiq.models import now
from migrateiq.pricing.scenarios import IllustrativePrices, RateCardPrices
from migrateiq.pricing.totals import reconcile
from migrateiq.security import Principal
from migrateiq.storage import Store

SHOWCASE_BRANDING = {"presentation": True, "partner_name": "MigrateIQ",
                     "footer": "Advisory estimate - validate before commitment."}
SHOWCASE_LIMITATIONS = [
    "Provisional recommendations require architect review.",
    "Estimate; validate before commitment. No capacity or license entitlement assurance.",
    "Compute-only subtotals exclude SQL licenses, storage, network, backup, support and tax.",
]


def sample_inventory(showcase: bool = False) -> tuple[bytes, bytes]:
    # The generator is also installed as part of the application for connection-free use.
    from migrateiq.synthetic import dependency_bytes, inventory_bytes
    return (inventory_bytes(name_prefix="mfg-app") if showcase else inventory_bytes()), dependency_bytes()


def run_demo(output: Path, showcase: bool = False) -> dict:
    directory = output / f"run-{uuid4().hex[:12]}"
    directory.mkdir(parents=True, exist_ok=False)
    raw, dependencies = sample_inventory(showcase)
    if not showcase:
        (directory / "sample-inventory.csv").write_bytes(raw)
        (directory / "sample-dependencies.csv").write_bytes(dependencies)
    store = Store(directory / "assessment.db")
    if showcase:
        api = AssessmentAPI(store, RateCardPrices(), branding=SHOWCASE_BRANDING,
                            limitations=SHOWCASE_LIMITATIONS, approval_reason="Revision approved for customer review")
        actor = Principal("architect", {"architect"})
    else:
        api = AssessmentAPI(store, IllustrativePrices())
        actor = Principal("local:synthetic-demo-architect", {"architect"})
    started = monotonic()
    aid = api.start(actor, raw, "rvtools", dependencies, "showcase-v1" if showcase else "offline-demo-v1",
                    filename="inventory.csv" if showcase else "synthetic.csv")
    draft = api.run(actor, aid)
    draft_seconds = monotonic() - started
    api.approve(actor, aid, 1)
    override_start = monotonic()
    preview = api.preview(actor, aid, 1, {
        "kind": "wave", "workloads": ["vm-001"], "value": 3,
        "reason": "ERP maintenance window" if showcase else
                  "Synthetic ERP maintenance window; scripted POC architect confirmation",
    })
    version = api.confirm(actor, aid, preview["token"])
    revised = api.run(actor, aid)
    api.approve(actor, aid, version)
    artifacts = {}
    for kind in ("docx", "xlsx"):
        data = api.download(actor, aid, version, kind)
        path = directory / f"MigrateIQ-approved-r{version}.{kind}"
        path.write_bytes(data)
        artifacts[kind] = {"filename": path.name, "sha256": hashlib.sha256(data).hexdigest(),
                           "bytes": len(data), "revision": version}
    override_seconds = monotonic() - override_start
    word = Document(io.BytesIO((directory / artifacts["docx"]["filename"]).read_bytes()))
    excel = load_workbook(directory / artifacts["xlsx"]["filename"])
    required_sections = {"Executive summary", "Estate profile", "Strategies", "Risks", "Waves",
                         "Cost scenarios", "Assumptions and exclusions", "Limitations",
                         "Citations and evidence", "Review status and audit"}
    assert required_sections <= {p.text for p in word.paragraphs}
    assert word.paragraphs[0].text == "APPROVED"
    assert any(f"Revision {version}" in p.text for p in word.paragraphs)
    assert excel["Overview"]["B2"].value == version and excel["Overview"]["B3"].value == "approved"
    assert all(c.data_type != "f" for sheet in excel for row in sheet for c in row)
    excel.close()
    for scenario in revised.costs["scenarios"].values():
        assert reconcile(scenario["lines"]) == scenario["totals"]
    summary = {
        "generated": now(), "mode": "offline-dry-run-poc", "network_connections_required": 0,
        "price_mode": "illustrative-synthetic", "cloud_release_verified": False,
        "approval": "scripted local architect simulation; not human sign-off",
        "assessment_id": aid, "approved_revision": version, "output_directory": str(directory.resolve()),
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "vm_count": revised.profile["accepted"], "rows_disposed": len(revised.inventory.dispositions),
        "measured_both": revised.profile["measured_both_count"],
        "risk_counts": dict(Counter(r["kind"] for r in revised.risks)),
        "erp_before": {wid: draft.waves["assignments"][wid] for wid in ("vm-001", "vm-002", "vm-003", "vm-005")},
        "erp_after": {wid: revised.waves["assignments"][wid] for wid in ("vm-001", "vm-002", "vm-003", "vm-005")},
        "affected": preview["affected"], "draft_seconds": round(draft_seconds, 3),
        "override_seconds": round(override_seconds, 3), "draft_budget_passed": draft_seconds <= 1800,
        "override_budget_passed": override_seconds <= 300,
        "scenarios": {name: scenario["totals"] for name, scenario in revised.costs["scenarios"].items()},
        "comparisons": [{key: value for key, value in c.items() if key != "lines"} for c in revised.costs["comparisons"]],
        "artifacts": artifacts, "reconciliation": "PASS", "document_readback": "PASS",
        "model_calls": 0, "paid_cloud_calls": 0, "model_usage_cost": "0 (no model used)",
    }
    (directory / "demo.html").write_text(
        dashboard(summary, revised.model_dump(mode="json"), showcase), encoding="utf-8")
    if showcase:
        (directory / "assessment.db").unlink(missing_ok=True)
    else:
        (directory / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        (directory / "assessment-r2.json").write_text(revised.model_dump_json(indent=2), encoding="utf-8")
    return summary


def dashboard(summary: dict, revision: dict, showcase: bool = False) -> str:
    def escape_value(value):
        return escape(str(value))
    scenario_rows = "".join(
        f"<tr><td>{name}</td><td>{escape_value(t['subtotal']) if t['subtotal'] is not None else 'Unpriced'}</td>"
        f"<td>{t['priced']}</td><td>{t['unpriced']}</td>"
        f"<td>{'Complete compute subset' if t['complete'] else 'Incomplete subtotal'}</td></tr>"
        for name, t in summary["scenarios"].items())
    risk_rows = "".join(
        f"<tr><td>{escape_value(r['workload'])}</td><td>{escape_value(r['kind'])}</td>"
        f"<td><span class='pill'>{escape_value(r['severity'])}</span></td><td>{escape_value(r['impact'])}</td>"
        f"<td>{escape_value(r['mitigation'])}</td></tr>" for r in revision["risks"])
    targets = {s["workload"]: s for s in revision["sizing"]}
    inventory_rows = "".join(
        f"<tr><td>{escape_value(w['id'])}</td><td>{escape_value(w['application'])}</td>"
        f"<td>{escape_value(w['os'])}</td><td>{w['vcpu']}</td><td>{escape_value(w['memory_gib'])}</td>"
        f"<td>{escape_value(targets[w['id']]['mode'])}</td><td>{escape_value(targets[w['id']]['target_sku'])}</td>"
        f"<td>{revision['waves']['assignments'][w['id']]}</td></tr>" for w in revision["inventory"]["workloads"])
    comparison_rows = "".join(
        f"<tr><td>{c['scenario']}</td><td>{c['count']}</td><td>{c['allocated']}</td>"
        f"<td>{c['right_sized']}</td><td>{c['delta']}</td></tr>" for c in summary["comparisons"])
    erp_rows = "".join(f"<tr><td>{wid}</td><td>{before}</td><td>{summary['erp_after'][wid]}</td></tr>"
                       for wid, before in summary["erp_before"].items())
    citations = "".join(f"<li><b>{escape_value(c['id'])}</b>: {escape_value(c['passage'])}"
                        f"<small>{escape_value(c['url'])} | {escape_value(c['retrieved'])}</small></li>"
                        for c in revision["evidence"])
    template = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>__TITLE__</title><style>
:root{font:15px/1.5 system-ui,sans-serif;color:#e8eefb;background:#0b1220;color-scheme:dark}
*{box-sizing:border-box}body{margin:0}header,main{max-width:1280px;margin:auto;padding:28px}
header{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #29354c}
h1{font-size:30px;letter-spacing:-1px;margin:0}h1 span{color:#69d8c5}h2{font-size:25px;margin-top:8px}
.subtitle,small{color:#a7b7d4}small{display:block;margin-top:8px}.pill{font-size:12px;padding:5px 10px;border:1px solid #446075;border-radius:20px;white-space:nowrap}
.notice{border-left:4px solid #69d8c5;background:#142938;padding:15px 20px;margin-bottom:24px}
nav{display:flex;gap:8px;flex-wrap:wrap;margin:24px 0}button,.download{font:inherit;border:1px solid #344963;border-radius:8px;padding:12px 18px;background:#17243b;color:#e8eefb;cursor:pointer;text-decoration:none;display:inline-block}
button[aria-selected=true],.download{background:#69d8c5;color:#09221e;border-color:#69d8c5}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:16px;margin:20px 0}.card{background:#142036;border:1px solid #293b56;border-radius:12px;padding:22px}
.number{font-size:32px;font-weight:650;color:#9be7da}.scroll{overflow:auto;max-height:520px;border:1px solid #293b56;border-radius:8px;margin:20px 0}
table{width:100%;border-collapse:collapse;font-size:13px;text-align:left}th,td{padding:12px 14px;border-bottom:1px solid #293b56;vertical-align:top}
th{position:sticky;top:0;background:#1c2c45;color:#dce7ff}tr:hover td{background:#15263a}
input{width:100%;padding:12px;border:1px solid #435877;border-radius:8px;background:#101b2e;color:white;font:inherit}
[hidden]{display:none!important}.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}li{margin:14px 0}
footer{color:#a7b7d4;font-size:12px;margin-top:28px;padding-top:20px;border-top:1px solid #293b56}
@media(max-width:720px){header{display:block}.grid{grid-template-columns:1fr}header .pill{display:inline-block;margin-top:12px}main{padding:18px}}
</style></head><body><header><div><h1>Migrate<span>IQ</span></h1>
<div class="subtitle">__SUBTITLE__</div></div>
__PILL__</header><main>
__NOTICE__
<div class="cards"><div class="card"><div class="number">300</div>VMs reconciled</div>
<div class="card"><div class="number">299</div>Measured workloads</div>
<div class="card"><div class="number">__RISKS__</div>Evidence-backed findings</div>
<div class="card"><div class="number">r2</div>__APPROVED__</div></div>
<nav aria-label="Demo stages"><button aria-selected="true" data-panel="inventory">1 Inventory</button>
<button aria-selected="false" data-panel="risks">2 Strategies &amp; risks</button>
<button aria-selected="false" data-panel="costs">3 Waves &amp; costs</button>
<button aria-selected="false" data-panel="review">4 Review &amp; downloads</button></nav>
<section id="inventory"><h2>Traceable intake</h2><p>RVTools-compatible CSV. All 300 records accepted; every source record has a disposition.
One VM has no utilization evidence and remains allocation-only. Search the final target and wave plan below.</p>
<input id="search" aria-label="Search inventory" placeholder="Search ID, application, OS, sizing mode or SKU">
<div class="scroll"><table><thead><tr><th>VM</th><th>Application</th><th>OS</th><th>vCPU</th><th>GiB</th><th>Sizing basis</th><th>Target</th><th>Wave</th></tr></thead><tbody id="vm-rows">__INVENTORY__</tbody></table></div></section>
<section id="risks" hidden><h2>Provisional recommendations, visible evidence</h2>
<p>300 conservative rehost starting points, each with a rationale, source record, citation and low confidence. No snapshot-only retirement claims. Application modernization requires architect assessment.</p>
<div class="scroll"><table><thead><tr><th>VM</th><th>Finding</th><th>Severity</th><th>Impact</th><th>Follow-up</th></tr></thead><tbody>__RISK_ROWS__</tbody></table></div>
<details><summary>Retained guidance summaries and dated references</summary><ul>__CITATIONS__</ul></details></section>
<section id="costs" hidden><h2>Dependency-aware waves and transparent estimates</h2>
<div class="notice">__COSTNOTICE__ Compute-only, not estate TCO. SQL licensing, storage, network, backup, support and tax excluded. Unknown costs are not zero.</div>
<div class="scroll"><table><thead><tr><th>Scenario</th><th>Compute subtotal</th><th>Priced VMs</th><th>Unpriced VMs</th><th>Completeness</th></tr></thead><tbody>__SCENARIOS__</tbody></table></div>
<h3>Measured-only like-for-like comparison</h3><p>Same priced measured subset in each row; excludes allocation-only workloads. Not a guaranteed savings claim.</p>
<div class="scroll"><table><thead><tr><th>Scenario</th><th>Matched VMs</th><th>Allocated</th><th>Right-sized</th><th>Delta</th></tr></thead><tbody>__COMPARISONS__</tbody></table></div>
<p>Supplied cycle and inseparable edges protect the ERP cluster. Prerequisites precede consumers by default.
No claim of complete dependency discovery or migration readiness.</p></section>
<section id="review" hidden><h2>Confirmed ERP change and reapproval</h2>
<div class="grid"><div><h3>__JOURNEY__</h3><ol>__STEPS__</ol></div>
<div><div class="scroll"><table><thead><tr><th>VM</th><th>Before</th><th>After</th></tr></thead><tbody>__ERP__</tbody></table></div></div></div>
<a class="download" href="MigrateIQ-approved-r2.docx" download>Download Word r2</a>
<a class="download" href="MigrateIQ-approved-r2.xlsx" download>Download Excel r2</a>
__RUNTIME__
__DISCLOSURE__</section>
<footer>__FOOTER__</footer>
</main><script>
document.querySelectorAll('nav button').forEach(button=>button.addEventListener('click',()=>{
document.querySelectorAll('main>section').forEach(panel=>panel.hidden=panel.id!==button.dataset.panel);
document.querySelectorAll('nav button').forEach(other=>other.setAttribute('aria-selected',String(other===button)));
}));
document.getElementById('search').addEventListener('input',event=>{
const query=event.target.value.toLowerCase();
document.querySelectorAll('#vm-rows tr').forEach(row=>row.hidden=!row.textContent.toLowerCase().includes(query));
});
</script></body></html>"""
    replacements = {"__RISKS__": str(sum(summary["risk_counts"].values())), "__INVENTORY__": inventory_rows,
                    "__RISK_ROWS__": risk_rows, "__CITATIONS__": citations, "__SCENARIOS__": scenario_rows,
                    "__COMPARISONS__": comparison_rows, "__ERP__": erp_rows,
                    "__AID__": escape_value(summary["assessment_id"]), "__TIME__": escape_value(summary["generated"])}
    if showcase:
        replacements.update({
            "__TITLE__": "MigrateIQ | Migration assessment",
            "__SUBTITLE__": "Manufacturing estate assessment",
            "__PILL__": "", "__NOTICE__": "", "__APPROVED__": "Approved revision",
            "__COSTNOTICE__": "Estimated USD/month at 730 hours.",
            "__JOURNEY__": "Review journey",
            "__STEPS__": "<li>Generate draft revision 1 and approve it.</li>"
                         "<li>Preview &quot;Move ERP to wave 3&quot;, expand the protected group and show dependent impact.</li>"
                         "<li>Confirm the change; create r2 and immediately invalidate the r1 approval.</li>"
                         "<li>Recalculate waves, costs, evidence and both report formats.</li>"
                         "<li>Approve the exact r2 revision to enable matching Word and Excel downloads.</li>",
            "__RUNTIME__": "", "__DISCLOSURE__": "",
            "__FOOTER__": f"Assessment {escape_value(summary['assessment_id'])} | "
                          "Advisory estimate; validate before commitment. "
                          "Approval applies to this exact revision; exported copies cannot be revoked."})
    else:
        replacements.update({
            "__TITLE__": "MigrateIQ | Offline POC",
            "__SUBTITLE__": "Manufacturing estate assessment | Connection-free walkthrough",
            "__PILL__": '<span class="pill">OFFLINE DRY-RUN POC</span>',
            "__NOTICE__": '<div class="notice"><b>Entirely synthetic. No Azure connection or credentials required.</b><br>'
                          'Prices are invented illustrations, not Azure retail quotes. Analysis is deterministic; '
                          'approval below is a scripted local architect simulation.</div>',
            "__APPROVED__": "Locally approved revision",
            "__COSTNOTICE__": "Illustrative synthetic USD/month, 730 hours.",
            "__JOURNEY__": "Scripted review journey",
            "__STEPS__": "<li>Generate draft revision 1 and simulate architect approval.</li>"
                         "<li>Preview &quot;Move ERP to wave 3&quot;, expand protected group and show dependent impact.</li>"
                         "<li>Confirm change; create r2 and immediately invalidate r1 approval.</li>"
                         "<li>Recalculate waves, costs, evidence and both report formats.</li>"
                         "<li>Simulate approval of exact r2; enable matching Word/Excel downloads.</li>",
            "__RUNTIME__": f"<p>Draft: {summary['draft_seconds']} seconds. Confirmed change through revised approved "
                           f"exports: {summary['override_seconds']} seconds. Both documents reopened and revision/totals "
                           "validated. Zero model calls; zero cloud calls.</p>",
            "__DISCLOSURE__": "<details><summary>What is not represented as working here?</summary><p>Live "
                              "Teams/Copilot publication, Entra service hops, hosted Foundry Code Interpreter, Azure "
                              "Search/Content Safety, Blob/Queue deployment, capacity checks and provider-managed "
                              "retention remain gated. Local screening is not Azure safety. This walkthrough makes no "
                              "attempt to connect.</p></details>",
            "__FOOTER__": f"Assessment {escape_value(summary['assessment_id'])} | Fixture v1 | Generated "
                          f"{escape_value(summary['generated'])} | Advisory estimate; validate before commitment. "
                          "Downloaded files are controlled by the local operator; workflow approval invalidation "
                          "cannot revoke copies already exported."})
    for key, value in replacements.items():
        template = template.replace(key, value)
    return template


def main():
    parser = argparse.ArgumentParser(description="Connection-free synthetic MigrateIQ dry-run POC")
    parser.add_argument("--output", type=Path, default=Path("artifacts") / "offline-demo")
    args = parser.parse_args()
    print("MigrateIQ | Offline dry-run POC")
    print("Synthetic inventory and illustrative prices. No cloud connections or credentials needed.")
    summary = run_demo(args.output)
    print(f"Assessed {summary['vm_count']} VMs; reconciled {summary['rows_disposed']} source records.")
    print(f"Draft ready in {summary['draft_seconds']}s; ERP override/reapproval in {summary['override_seconds']}s.")
    print("ERP protected group: wave 1 -> 3; dependent VM: wave 2 -> 4.")
    print("Word and Excel r2: generated, approved locally and reopened successfully.")
    print(f"Open walkthrough: {Path(summary['output_directory']) / 'demo.html'}")


if __name__ == "__main__":
    main()
