from decimal import Decimal

from migrateiq.knowledge import validate_citations
from migrateiq.models import Citation, Dependencies, Workload


def risks(workloads: list[Workload], dependencies: Dependencies, evidence: list[Citation]) -> list[dict]:
    findings = []

    def add(w, kind, severity, impact, mitigation, citation, calculation=None):
        validate_citations([citation], evidence)
        findings.append({"workload": w.id, "kind": kind, "severity": severity, "impact": impact,
                         "mitigation": mitigation, "citations": [citation],
                         "source": w.source.model_dump(mode="json"), "calculation": calculation})

    for w in workloads:
        if w.os.casefold() == "windows server 2012 r2":
            add(w, "lifecycle-os", "high", "Standard extended support ended; ESU coverage unknown",
                "Validate ESU and plan tested OS upgrade", "windows-2012")
        if (w.sql_version or "").casefold() == "sql server 2014":
            add(w, "lifecycle-sql", "high", "SQL standard extended support ended; entitlement unknown",
                "Validate ESU, licensing and tested database upgrade", "sql-2014")
        if w.cpu_percent is not None and w.memory_percent is not None:
            if w.cpu_percent <= Decimal("10") and w.memory_percent <= Decimal("20"):
                add(w, "oversizing", "medium", "Supplied average shows low measured demand, not peak coverage",
                    "Collect representative peaks and load-test before downsizing", "waf-cost",
                    {"cpu_average_percent": str(w.cpu_percent), "memory_average_percent": str(w.memory_percent)})
        if any(e.inseparable and w.id in (e.consumer, e.prerequisite) for e in dependencies.edges):
            add(w, "coupling", "high", "Supplied dependency evidence declares inseparable components",
                "Keep protected group together; validate coordinated cutover", "waf-reliability")
    return findings
