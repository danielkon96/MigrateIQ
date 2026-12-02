import requests

from conftest import submission


def test_authenticated_intake_run_and_persisted_status(http_api):
    session, base = http_api
    assert requests.post(base + "/assessments", json=submission(), timeout=5).status_code == 401
    created = session.post(base + "/assessments", json=submission(), timeout=5)
    assert created.status_code == 202
    aid = created.json()["assessment_id"]
    repeated = session.post(base + "/assessments", json=submission(), timeout=5)
    assert repeated.json()["assessment_id"] == aid
    assert session.get(f"{base}/assessments/{aid}/status", timeout=5).json()["status"] == "queued"
    assert session.post(f"{base}/assessments/{aid}/run", timeout=30).status_code == 200
    state = session.get(f"{base}/assessments/{aid}/status", timeout=5).json()
    assert state["status"] == "completed" and len(state["stages"]) == 4
    assert session.get(f"{base}/assessments/{aid}/pricing", timeout=5).json()["price_mode"] == "illustrative-synthetic"
