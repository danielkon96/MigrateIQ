from migrateiq.models import Dependencies


def groups(ids: set[str], dependencies: Dependencies) -> dict:
    adjacency = {key: set() for key in ids}
    reverse = {key: set() for key in ids}
    for edge in dependencies.edges:
        if edge.consumer not in ids or edge.prerequisite not in ids:
            continue
        adjacency[edge.consumer].add(edge.prerequisite)
        reverse[edge.prerequisite].add(edge.consumer)
        if edge.inseparable:
            adjacency[edge.prerequisite].add(edge.consumer)
            reverse[edge.consumer].add(edge.prerequisite)
    order, seen = [], set()
    for root in sorted(ids):
        stack = [(root, False)]
        while stack:
            node, finished = stack.pop()
            if finished:
                order.append(node)
            elif node not in seen:
                seen.add(node)
                stack.append((node, True))
                stack.extend((child, False) for child in sorted(adjacency[node], reverse=True) if child not in seen)
    components, seen = [], set()
    for root in reversed(order):
        if root in seen:
            continue
        component, stack = [], [root]
        while stack:
            node = stack.pop()
            if node in seen:
                continue
            seen.add(node)
            component.append(node)
            stack.extend(sorted(reverse[node] - seen, reverse=True))
        components.append(sorted(component))
    components.sort(key=lambda c: c[0])
    return {"groups": components, "semantics": "consumer depends on prerequisite; cycles/inseparable edges grouped",
            "provenance": [e.model_dump(mode="json") for e in sorted(
                dependencies.edges, key=lambda e: (e.consumer, e.prerequisite, e.source.row))],
            "findings": dependencies.findings}
