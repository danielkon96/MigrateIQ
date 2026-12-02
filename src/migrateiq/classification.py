from migrateiq.knowledge import validate_citations
from migrateiq.models import Citation, Strategy, Workload


def classify(workloads: list[Workload], evidence: list[Citation], overrides: dict | None = None) -> list[dict]:
    validate_citations(["caf-six-r"], evidence)
    overrides = overrides or {}
    return [{
        "workload": w.id,
        "strategy": Strategy(overrides.get(w.id, "rehost")).value,
        "rationale": "Conservative VM-level starting point; no application modernization evidence supplied."
                     if w.id not in overrides else "Architect-confirmed advisory strategy; validate target feasibility.",
        "confidence": "low",
        "provisional": True,
        "limitations": "Application assessment, owner confirmation and license review required."
                        + (" PaaS target and price unvalidated; follow-up only."
                           if overrides.get(w.id) in ("replatform", "refactor", "repurchase") else ""),
        "source": w.source.model_dump(mode="json"),
        "citations": ["caf-six-r"],
    } for w in workloads]
