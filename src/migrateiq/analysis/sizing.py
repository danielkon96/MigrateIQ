from decimal import Decimal

from migrateiq.models import Assumptions, Workload
from migrateiq.settings import config


def os_basis(os: str) -> str:
    lowered = os.casefold()
    if "windows" in lowered:
        return "windows"
    if "ubuntu" in lowered or "debian" in lowered:
        return "linux"
    return "unknown"


def size(workloads: list[Workload], assumptions: Assumptions, targets: dict | None = None,
         strategies: dict | None = None) -> list[dict]:
    catalog = config("sku-catalog")
    if assumptions.region != catalog["region"]:
        raise ValueError("Unsupported catalog region")
    targets, strategies = targets or {}, strategies or {}
    ids = {w.id for w in workloads}
    if set(targets) - ids or set(strategies) - ids:
        raise ValueError("Unknown workload override")
    output = []
    for w in workloads:
        measured = w.cpu_percent is not None and w.memory_percent is not None
        factor = 1 + assumptions.headroom
        cpu = max(Decimal(assumptions.minimum_vcpu),
                  Decimal(w.vcpu) * w.cpu_percent / 100 * factor if measured else Decimal(w.vcpu))
        memory = max(assumptions.minimum_memory_gib,
                     w.memory_gib * w.memory_percent / 100 * factor if measured else w.memory_gib)
        basis = os_basis(w.os)

        def select(required_cpu, required_memory):
            return next((s for s in catalog["skus"]
                         if s["vcpu"] >= required_cpu and Decimal(s["memory_gib"]) >= required_memory
                         and basis in s["os"]), None)

        selected = select(cpu, memory)
        baseline = select(w.vcpu, w.memory_gib)
        if w.id in targets:
            forced = next((s for s in catalog["skus"] if s["name"] == targets[w.id]), None)
            if forced is None:
                raise ValueError(f"Unsupported target SKU for {w.id}")
            if forced["vcpu"] < cpu or Decimal(forced["memory_gib"]) < memory or basis not in forced["os"]:
                raise ValueError(f"Target violates resource/OS constraints for {w.id}")
            selected = forced
        strategy = strategies.get(w.id, "rehost")
        unpriced = strategy in ("replatform", "refactor", "repurchase", "retain", "retire")
        output.append({
            "workload": w.id, "target_sku": selected["name"] if selected and not unpriced else None,
            "baseline_sku": baseline["name"] if baseline else None,
            "mode": "measured-supplied-average" if measured else "allocation-only",
            "os_basis": basis, "catalog_version": catalog["version"],
            "calculation": {"required_vcpu": str(cpu), "required_memory_gib": str(memory),
                            "cpu_average_percent": str(w.cpu_percent) if w.cpu_percent is not None else None,
                            "memory_average_percent": str(w.memory_percent) if w.memory_percent is not None else None,
                            "headroom": str(assumptions.headroom), "minimum_vcpu": assumptions.minimum_vcpu,
                            "minimum_memory_gib": str(assumptions.minimum_memory_gib)},
            "source": w.source.model_dump(mode="json"), "citations": ["waf-cost"],
            "limitation": "Unpriced strategy follow-up; no validated PaaS target" if unpriced else
                          ("Unsupported resource/OS requirements" if not selected else catalog["limitations"]),
        })
    return output
