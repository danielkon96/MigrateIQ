from conftest import submission


def test_preview_confirmation_reapproval_and_binary_download(http_api):
    session, base = http_api
    aid = session.post(base + "/assessments", json=submission(), timeout=5).json()["assessment_id"]
    url = f"{base}/assessments/{aid}"
    assert session.post(url + "/run", timeout=30).status_code == 200
    assert session.post(url + "/approve", json={"revision": True}, timeout=5).status_code == 400
    assert session.post(url + "/approve", json={"revision": 1}, timeout=30).status_code == 200
    change = {"kind": "wave", "workloads": ["vm-001"], "value": 3, "reason": "ERP demo"}
    preview = session.post(url + "/preview", json={"revision": 1, "change": change}, timeout=5).json()
    assert preview["requires_confirmation"]
    assert session.post(url + "/confirm", json={"token": preview["token"]}, timeout=5).status_code == 202
    assert session.post(url + "/download", json={"revision": 1, "format": "docx"}, timeout=5).status_code == 409
    assert session.post(url + "/run", timeout=30).status_code == 200
    assert session.post(url + "/approve", json={"revision": 2}, timeout=30).status_code == 200
    for kind in ("docx", "xlsx"):
        artifact = session.post(url + "/download", json={"revision": 2, "format": kind}, timeout=5)
        assert artifact.status_code == 200 and artifact.content[:2] == b"PK"
    session.headers["Authorization"] = "Bearer invalid"
    assert session.get(url + "/review", timeout=5).status_code == 401
