import argparse
import json
from pathlib import Path

from migrateiq.demo import run_demo
from migrateiq.knowledge import validate_citations
from migrateiq.models import Revision
from migrateiq.pricing.totals import reconcile
from migrateiq.settings import ROOT


def evaluate(output: Path) -> dict:
    summary = run_demo(output)
    criteria = json.loads((ROOT / "evals" / "acceptance.json").read_text())["local"]
    manifest = json.loads((ROOT / "data" / "synthetic" / "golden-manifest.json").read_text())
    directory = Path(summary["output_directory"])
    revision = Revision.model_validate_json((directory / "assessment-r2.json").read_text())
    checks = {
        "SC-001-local": summary["vm_count"] == criteria["accepted"] and summary["rows_disposed"] == criteria["dispositions"],
        "SC-002-local": len(revision.recommendations) == criteria["strategy_coverage"] and
                        all(r["rationale"] and r["confidence"] and r["source"] and r["citations"]
                            for r in revision.recommendations),
        "SC-003-local": all(any(r["workload"] == wid and r["kind"] == kind for r in revision.risks)
                           for kind, field in (("lifecycle-os", "lifecycle_os"), ("lifecycle-sql", "lifecycle_sql"),
                                               ("oversizing", "measured_oversizing"))
                           for wid in manifest[field]) and
                        any(r["kind"] == "coupling" for r in revision.risks),
        "SC-004-local": not revision.waves["conflicts"] and all(
            revision.waves["assignments"][e.prerequisite] <= revision.waves["assignments"][e.consumer]
            for e in revision.dependencies.edges) and
            len({revision.waves["assignments"][wid] for wid in manifest["erp_group"]}) == 1,
        "SC-005-local": all(reconcile(s["lines"]) == s["totals"] for s in revision.costs["scenarios"].values()),
        "SC-006-local": summary["draft_budget_passed"] and summary["override_budget_passed"],
        "SC-007-local": summary["document_readback"] == "PASS" and
                       all(a["revision"] == criteria["approved_revision"] for a in summary["artifacts"].values()),
        "unknown-ahb": revision.costs["scenarios"]["AHB"]["totals"]["subtotal"] is None,
        "measured-only-comparison": all(c["count"] <= criteria["measured_both"] for c in revision.costs["comparisons"]),
    }
    for r in revision.recommendations + revision.risks + revision.sizing:
        validate_citations(r["citations"], revision.evidence)
    result = {"status": "LOCAL_PASS" if all(checks.values()) else "LOCAL_FAIL", "checks": checks,
              "cloud_release": "BLOCKED", "human_architect_review": "NOT_PERFORMED",
              "summary": summary}
    (directory / "evaluation.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    if not all(checks.values()):
        raise AssertionError("Local golden evaluation failed: " + str([k for k, v in checks.items() if not v]))
    return result


def main():
    parser = argparse.ArgumentParser(description="Evaluate the offline synthetic golden journey")
    parser.add_argument("--output", type=Path, default=Path("artifacts") / "evaluation")
    args = parser.parse_args()
    result = evaluate(args.output)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
