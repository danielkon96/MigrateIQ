from migrateiq.analysis.dependencies import groups
from migrateiq.models import Dependencies


def assign_waves(ids: set[str], dependencies: Dependencies, locks: dict[str, int] | None = None) -> dict:
    locks = locks or {}
    if set(locks) - ids or any(type(v) is not int or v < 1 or v > 100 for v in locks.values()):
        raise ValueError("Wave locks require known IDs and integer waves 1..100")
    grouped = groups(ids, dependencies)
    components = grouped["groups"]
    lookup = {node: i for i, component in enumerate(components) for node in component}
    prerequisites = {i: set() for i in range(len(components))}
    for edge in dependencies.edges:
        if edge.consumer not in lookup or edge.prerequisite not in lookup:
            continue
        consumer, prerequisite = lookup[edge.consumer], lookup[edge.prerequisite]
        if consumer != prerequisite:
            prerequisites[consumer].add(prerequisite)
    assigned, conflicts, remaining = {}, [], set(prerequisites)
    while remaining:
        ready = sorted(i for i in remaining if prerequisites[i] <= set(assigned))
        if not ready:
            raise ValueError("Internal grouping error: condensation graph has a cycle")
        for i in ready:
            values = {locks[node] for node in components[i] if node in locks}
            minimum = max((assigned[p] + 1 for p in prerequisites[i]), default=1)
            if len(values) > 1:
                conflicts.append(f"Protected group {components[i]} has conflicting locks {sorted(values)}")
            wave = min(values) if values else minimum
            if wave < minimum:
                conflicts.append(f"Group {components[i]} locked to {wave} but prerequisites require >= {minimum}")
            assigned[i] = wave
            remaining.remove(i)
    assignments = {node: assigned[lookup[node]] for node in sorted(ids)}
    return {"assignments": assignments, "groups": components, "conflicts": conflicts,
            "provisional": True, "dependency_validated": dependencies.supplied and not dependencies.findings and not conflicts,
            "limitations": dependencies.findings + [
                "Supplied dependency constraints checked only; discovery completeness unverified.",
                "Same/earlier prerequisite policy; default sequencing separates dependent groups by one wave."],
            "explanations": [{"members": c, "wave": assignments[c[0]], "citations": ["waf-reliability"],
                              "rationale": "Protected dependency component; deterministic prerequisite ordering",
                              "sources": [e.model_dump(mode="json") for e in sorted(
                                  dependencies.edges, key=lambda e: (e.consumer, e.prerequisite, e.source.row))
                                          if e.consumer in c or e.prerequisite in c]} for c in components]}
