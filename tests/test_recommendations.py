import pytest

from migrateiq.agent.provision import TOOLS, definition
from migrateiq.analysis.dependencies import groups
from migrateiq.analysis.risks import risks
from migrateiq.analysis.waves import assign_waves
from migrateiq.classification import classify
from migrateiq.intake import parse_dependencies, parse_inventory
from migrateiq.knowledge import retrieve
from scripts.generate_synthetic_inventory import dependency_bytes, inventory_bytes


def fixture():
    inv = parse_inventory(inventory_bytes(), "rvtools", "synthetic.csv")
    deps = parse_dependencies(dependency_bytes(), {w.id for w in inv.workloads})
    return inv, deps


def test_strategies_cover_all_and_planted_findings_have_evidence():
    inv, deps = fixture()
    recommendations = classify(inv.workloads, retrieve())
    assert len(recommendations) == 300
    assert all(r["rationale"] and r["citations"] and r["source"] and r["provisional"] for r in recommendations)
    findings = risks(inv.workloads, deps, retrieve())
    assert {"lifecycle-os", "lifecycle-sql", "oversizing", "coupling"} <= {r["kind"] for r in findings}
    assert any(r["workload"] == "vm-004" and r["kind"] == "oversizing" for r in findings)
    assert not any(r["workload"] == "vm-300" and r["kind"] == "oversizing" for r in findings)


def test_cycles_constraints_locks_and_stable_ordering():
    inv, deps = fixture()
    ids = {w.id for w in inv.workloads}
    assert ["vm-001", "vm-002", "vm-003"] in groups(ids, deps)["groups"]
    result = assign_waves(ids, deps, {"vm-001": 3, "vm-002": 3, "vm-003": 3})
    assert result["assignments"]["vm-005"] == 4
    assert not result["conflicts"]
    conflict = assign_waves(ids, deps, {"vm-001": 3, "vm-002": 2})
    assert conflict["conflicts"]
    reverse = deps.model_copy(update={"edges": list(reversed(deps.edges))})
    assert assign_waves(ids, deps) == assign_waves(ids, reverse)


def test_no_map_provisional_unknown_refs_and_four_tool_contract():
    deps = parse_dependencies(None, {"a"})
    assert assign_waves({"a"}, deps)["provisional"] is True
    with pytest.raises(ValueError, match="Exactly four"):
        definition("deployment", set(TOOLS) | {"shell"})
    with pytest.raises(ValueError, match="Exactly four"):
        definition("deployment", set(TOOLS) - {"report"})
    assert definition("deployment", set(TOOLS))["hosted_provisioned"] is False
