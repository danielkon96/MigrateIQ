from decimal import Decimal

from migrateiq.knowledge import validate_citations
from migrateiq.models import Revision
from migrateiq.pricing.totals import reconcile
from migrateiq.settings import config


def export_view(revision: Revision, status: str, branding: dict | None = None) -> dict:
    if status not in ("draft", "approved"):
        raise ValueError("Invalid report review status")
    ids = {w.id for w in revision.inventory.workloads}
    for collection in (revision.recommendations, revision.sizing):
        if len(collection) != len(ids) or {r["workload"] for r in collection} != ids:
            raise ValueError("Incomplete or duplicate recommendation/sizing coverage")
    if revision.waves.get("conflicts"):
        raise ValueError("Cannot publish with unsatisfied wave constraints")
    if set(revision.waves.get("assignments", {})) != ids:
        raise ValueError("Incomplete wave coverage")
    for item in revision.recommendations + revision.risks + revision.sizing:
        validate_citations(item["citations"], revision.evidence)
    for item in revision.waves["explanations"]:
        validate_citations(item["citations"], revision.evidence)
    for scenario in revision.costs["scenarios"].values():
        if len(scenario["lines"]) != len(ids) or {r["workload"] for r in scenario["lines"]} != ids:
            raise ValueError("Cost line coverage mismatch")
        if reconcile(scenario["lines"]) != scenario["totals"]:
            raise ValueError("Cost reconciliation mismatch")
        amounts = [Decimal(r["amount"]) for r in scenario["lines"] if r["amount"] is not None]
        if amounts and sum(amounts) != Decimal(scenario["totals"]["subtotal"]):
            raise ValueError("Minor-unit reconciliation failed")
    return {"revision": revision.model_dump(mode="json"), "status": status,
            "branding": {**config("report-branding"), **(branding or {})}, "rounding": "ROUND_HALF_UP per line to USD cents"}
