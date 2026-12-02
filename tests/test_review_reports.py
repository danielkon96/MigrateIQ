import io
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest
from docx import Document
from openpyxl import load_workbook

from migrateiq.api import AssessmentAPI
from migrateiq.reports.publish import download
from migrateiq.security import Principal
from migrateiq.storage import Conflict, Store
from scripts.generate_synthetic_inventory import dependency_bytes, inventory_bytes


def create_api(tmp_path):
    api = AssessmentAPI(Store(tmp_path / "store.db"))
    actor = Principal("local:architect", {"architect"})
    aid = api.start(actor, inventory_bytes(), "rvtools", dependency_bytes(), "journey")
    api.run(actor, aid)
    return api, actor, aid


def test_full_review_approval_override_and_consistent_reports(tmp_path):
    api, actor, aid = create_api(tmp_path)
    with pytest.raises(PermissionError):
        api.download(actor, aid, 1, "docx")
    api.approve(actor, aid, 1)
    doc = Document(io.BytesIO(api.download(actor, aid, 1, "docx")))
    assert "APPROVED" in doc.paragraphs[0].text
    workbook = load_workbook(io.BytesIO(api.download(actor, aid, 1, "xlsx")))
    assert workbook["Overview"]["B2"].value == 1
    assert len(workbook.sheetnames) >= 11
    amounts = [row[3].value for row in workbook["Cost Scenarios"].iter_rows(min_row=3)
               if row[0].value == "PAYG"]
    assert all(isinstance(amount, (int, float)) for amount in amounts)
    assert sum(Decimal(str(amount)) for amount in amounts) == Decimal(str(workbook["Totals"]["B3"].value))
    preview = api.preview(actor, aid, 1, {"kind": "wave", "workloads": ["vm-001"],
                                        "value": 3, "reason": "ERP maintenance window"})
    assert set(preview["affected"]) >= {"vm-001", "vm-002", "vm-003", "vm-005"}
    api.confirm(actor, aid, preview["token"])
    with pytest.raises(Conflict):
        api.download(actor, aid, 1, "docx")
    with pytest.raises(PermissionError):
        api.download(actor, aid, 2, "xlsx")
    api.run(actor, aid)
    revised = api.review(actor, aid)
    assert revised.waves["assignments"]["vm-001"] == 3
    assert revised.waves["assignments"]["vm-005"] == 4
    assert revised.audit[-1]["actor"] == actor.subject
    assert revised.audit[-1]["before"]["vm-001"] == 1
    assert revised.audit[-1]["after"]["vm-001"] == 3
    assert revised.audit[-1]["before"]["vm-005"] == 2
    assert revised.audit[-1]["after"]["vm-005"] == 4
    api.approve(actor, aid, 2)
    wb2 = load_workbook(io.BytesIO(api.download(actor, aid, 2, "xlsx")))
    assert wb2["Overview"]["B2"].value == 2
    assert wb2["Overview"]["B3"].value == "approved"
    with pytest.raises(PermissionError):
        api.status(Principal("local:other", {"architect"}), aid)


def test_concurrent_confirmation_and_conflicting_group_locks(tmp_path):
    api, actor, aid = create_api(tmp_path)
    preview = api.preview(actor, aid, 1, {"kind": "wave", "workloads": ["vm-001"],
                                        "value": 3, "reason": "ERP change"})
    with ThreadPoolExecutor(2) as pool:
        futures = [pool.submit(api.confirm, actor, aid, preview["token"]) for _ in range(2)]
    assert sum(f.exception() is None for f in futures) == 1
    assert sum(isinstance(f.exception(), Conflict) for f in futures) == 1


def test_formula_injection_inert_and_artifact_owner_checked(tmp_path):
    api = AssessmentAPI(Store(tmp_path / "store.db"))
    actor = Principal("local:architect", {"architect"})
    raw = inventory_bytes(3).replace(b"Ubuntu 22.04", b"=1+1")
    aid = api.start(actor, raw, "rvtools", None, "formula")
    api.run(actor, aid)
    api.approve(actor, aid, 1)
    wb = load_workbook(io.BytesIO(api.download(actor, aid, 1, "xlsx")))
    assert all(c.data_type != "f" for sheet in wb for row in sheet for c in row)
    with pytest.raises(PermissionError):
        download(api.store, aid, "intruder", 1, "xlsx", final=True)
