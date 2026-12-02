from collections import Counter

from migrateiq.models import Inventory


def profile(inventory: Inventory) -> dict:
    records = inventory.workloads
    return {
        "submitted": len(inventory.dispositions),
        "accepted": len(records),
        "rejected": sum(d.status == "rejected" for d in inventory.dispositions),
        "duplicates": sum(d.status == "duplicate" for d in inventory.dispositions),
        "os_mix": dict(Counter(w.os for w in records)),
        "allocated_vcpu": sum(w.vcpu for w in records),
        "allocated_memory_gib": str(sum(w.memory_gib for w in records)),
        "allocated_storage_gib": str(sum(w.storage_gib for w in records)),
        "measured_cpu_count": sum(w.cpu_percent is not None for w in records),
        "measured_memory_count": sum(w.memory_percent is not None for w in records),
        "measured_both_count": sum(w.cpu_percent is not None and w.memory_percent is not None for w in records),
        "statistic": "supplied-average; not a percentile or a time-series guarantee",
        "findings": inventory.findings,
    }
