import csv
import io

import pytest

from migrateiq.intake import parse_dependencies, parse_inventory
from migrateiq.analysis.profile import profile
from scripts.generate_synthetic_inventory import inventory_bytes
from migrateiq.synthetic import malformed_bytes


def test_golden_profiles_reconcile():
    for kind in ("rvtools", "azure-migrate"):
        result = parse_inventory(inventory_bytes(kind=kind), kind, "synthetic.csv")
        summary = profile(result)
        assert len(result.dispositions) == summary["accepted"] == 300
        assert summary["allocated_vcpu"] == sum(w.vcpu for w in result.workloads)
        assert summary["measured_cpu_count"] == 299
        assert result.workloads[0].source.row == 2


def test_explicit_rejections_duplicates_and_missing_measurements():
    raw = inventory_bytes()
    rows = list(csv.reader(io.StringIO(raw.decode())))
    rows += [rows[1], [*rows[2]]]
    rows[-1][2] = "-1"
    out = io.StringIO()
    csv.writer(out).writerows(rows)
    result = parse_inventory(out.getvalue().encode(), "rvtools", "synthetic.csv")
    assert len(result.dispositions) == 302
    assert [d.status for d in result.dispositions][-2:] == ["duplicate", "rejected"]
    assert result.workloads[-1].cpu_percent is None


@pytest.mark.parametrize("data", [b"\xff", b"x" * 1048577, b"VM,CPUs\nx,2", b"VM,VM\nx,x"],
                         ids=["encoding", "oversize", "missing-header", "duplicate-header"])
def test_bad_files_fail_explicitly(data):
    with pytest.raises(ValueError):
        parse_inventory(data, "rvtools", "synthetic.csv")


def test_dependency_direction_and_unknown_references():
    result = parse_dependencies(b"consumer,prerequisite,inseparable\nvm-001,absent,false\n", {"vm-001"})
    assert result.edges[0].consumer == "vm-001"
    assert result.findings and "absent" in result.findings[0]


def test_generated_malformed_variant_matches_manifest():
    result = parse_inventory(malformed_bytes(), "rvtools", "synthetic-malformed.csv")
    assert len(result.workloads) == 300
    assert len(result.dispositions) == 301
    assert result.dispositions[-1].status == "rejected"
