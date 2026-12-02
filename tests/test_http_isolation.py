from concurrent.futures import ThreadPoolExecutor

from conftest import submission


def test_isolated_concurrent_assessments_and_rejected_upload(http_api):
    session, base = http_api
    aids = [session.post(base + "/assessments", json=submission(key=f"isolated-{i}"),
                         timeout=5).json()["assessment_id"] for i in range(2)]
    with ThreadPoolExecutor(2) as pool:
        completed = list(pool.map(lambda aid: session.post(f"{base}/assessments/{aid}/run", timeout=30).status_code, aids))
    assert completed == [200, 200]
    for aid in aids:
        reviewed = session.get(f"{base}/assessments/{aid}/review", timeout=5).json()
        assert reviewed["assessment_id"] == aid and reviewed["profile"]["accepted"] == 3
    invalid = submission()
    invalid["inventory_base64"] = "not valid base64"
    assert session.post(base + "/assessments", json=invalid, timeout=5).status_code == 400
    session.headers.pop("Authorization")
    assert session.get(f"{base}/assessments/{aids[0]}/status", timeout=5).status_code == 401
