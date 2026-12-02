import json
import socket
from pathlib import Path

from migrateiq.agent.provision import TOOLS
from migrateiq.agent.tools import LocalToolRegistry
from migrateiq.demo import run_demo
from migrateiq.pricing.scenarios import IllustrativePrices
from migrateiq.security import Principal
from migrateiq.storage import Store


def test_full_300_vm_demo_makes_no_network_connections(tmp_path, monkeypatch):
    def forbid_network(*args, **kwargs):
        raise AssertionError("Offline POC attempted a network connection")

    monkeypatch.setattr(socket.socket, "connect", forbid_network)
    monkeypatch.setattr(socket, "create_connection", forbid_network)
    summary = run_demo(tmp_path)
    assert summary["vm_count"] == summary["rows_disposed"] == 300
    assert summary["approved_revision"] == 2
    assert summary["erp_after"]["vm-001"] == 3 and summary["erp_after"]["vm-005"] == 4
    assert summary["draft_budget_passed"] and summary["override_budget_passed"]
    assert summary["scenarios"]["AHB"]["subtotal"] is None
    directory = Path(summary["output_directory"])
    assert "OFFLINE DRY-RUN POC" in (directory / "demo.html").read_text()
    assert json.loads((directory / "summary.json").read_text())["network_connections_required"] == 0
    registry = LocalToolRegistry(Store(directory / "assessment.db"),
                                Principal("local:synthetic-demo-architect", {"architect"}), IllustrativePrices())
    reference = {"assessment_id": summary["assessment_id"], "revision": 2}
    assert set(registry.handlers()) == set(TOOLS)
    assert registry.code_interpreter(reference, "Profile")["profile"]["accepted"] == 300
    assert registry.knowledge_search(reference)
    assert registry.pricing(reference)["price_mode"] == "illustrative-synthetic"
    assert {a["format"] for a in registry.report(reference)} == {"docx", "xlsx"}
