from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock

import pytest
import requests

from migrateiq.api import AssessmentAPI
from migrateiq.intake import parse_inventory
from migrateiq.models import Dependencies
from migrateiq.security import AzureSafety, Principal
from migrateiq.storage import Conflict, Store
from migrateiq.synthetic import inventory_bytes


def test_missing_evidence_and_outage_resumption(tmp_path):
    store = Store(tmp_path / "store.db")
    actor = Principal("local:a", {"architect"})
    api = AssessmentAPI(store)
    aid = api.start(actor, inventory_bytes(3, missing=True), "rvtools", None, "missing")
    result = api.run(actor, aid)
    assert result.costs["comparisons"] == [] and result.waves["provisional"]
    assert all(s["mode"] == "allocation-only" for s in result.sizing)
    second = api.start(actor, inventory_bytes(4), "rvtools", None, "outage")
    api.prices = Mock(mode="live-retail")
    api.prices.rate.side_effect = requests.Timeout("Provider unavailable")
    with pytest.raises(requests.Timeout):
        api.run(actor, second)
    assert api.status(actor, second)["status"] == "failed"
    assert api.status(actor, second)["stages"]["Size & Price"]["status"] == "failed"
    with pytest.raises(ValueError, match="incomplete"):
        api.approve(actor, second, 1)
    from migrateiq.pricing.scenarios import IllustrativePrices
    api.prices = IllustrativePrices()
    assert api.run(actor, second).costs["price_mode"] == "illustrative-synthetic"


def test_retention_and_stale_preview_and_input_limits(tmp_path):
    store = Store(tmp_path / "store.db")
    actor = Principal("local:a", {"architect"})
    api = AssessmentAPI(store)
    with pytest.raises(ValueError, match="1000-row"):
        parse_inventory(inventory_bytes(1001), "rvtools", "synthetic.csv")
    with pytest.raises(ValueError, match="Synthetic-only"):
        parse_inventory(inventory_bytes(3).replace(b"true", b"false"), "rvtools", "synthetic.csv")
    aid = api.start(actor, inventory_bytes(3), "rvtools", None, "preview")
    api.run(actor, aid)
    preview = api.preview(actor, aid, 1, {"kind": "strategy", "workloads": ["vm-001"],
                                        "value": "replatform", "reason": "PaaS follow-up"})
    with store.connect() as db:
        db.execute("UPDATE previews SET expires=? WHERE token=?",
                   ((datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat(), preview["token"]))
    with pytest.raises(Conflict, match="expired"):
        api.confirm(actor, aid, preview["token"])
    with store.connect() as db:
        db.execute("UPDATE assessments SET expires=? WHERE id=?",
                   ((datetime.now(timezone.utc) - timedelta(days=1)).isoformat(), aid))
    with pytest.raises(ValueError, match="expired"):
        api.status(actor, aid)


def test_safety_service_failure_is_not_success(monkeypatch):
    credential = Mock()
    credential.get_token.return_value.token = "synthetic-test-token"
    safety = AzureSafety("https://synthetic.cognitiveservices.azure.com", credential)
    response = Mock()
    response.json.return_value = {"categoriesAnalysis": [{"severity": 4}]}
    monkeypatch.setattr(requests, "post", Mock(return_value=response))
    with pytest.raises(ValueError, match="blocked"):
        safety.check("synthetic harmful-text test")
    requests.post.side_effect = requests.Timeout("service unavailable")
    with pytest.raises(requests.Timeout):
        safety.check("synthetic text")


def test_two_300_vm_runs_are_isolated(tmp_path):
    api = AssessmentAPI(Store(tmp_path / "concurrent.db"))
    actor = Principal("local:a", {"architect"})
    ids = [api.start(actor, inventory_bytes(), "rvtools", None, f"concurrent-{i}") for i in range(2)]
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(lambda aid: api.run(actor, aid), ids))
    assert {r.assessment_id for r in results} == set(ids)
    assert all(r.profile["accepted"] == 300 and r.dependencies == Dependencies(
        findings=["No map: dependency completeness unknown; waves provisional"]) for r in results)
