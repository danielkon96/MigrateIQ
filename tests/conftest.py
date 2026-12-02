import base64
import secrets
from threading import Thread

import pytest
import requests

from migrateiq.server import create_server
from migrateiq.storage import Store
from scripts.generate_synthetic_inventory import dependency_bytes, inventory_bytes


@pytest.fixture
def http_api(tmp_path):
    token = secrets.token_urlsafe(32)
    server = create_server(Store(tmp_path / "http.db"), token)
    thread = Thread(target=server.serve_forever)
    thread.start()
    session = requests.Session()
    session.headers["Authorization"] = f"Bearer {token}"
    base = f"http://127.0.0.1:{server.server_port}"
    ready = session.get(base + "/health", timeout=5)
    assert ready.status_code == 200 and ready.json()["status"] == "ready"
    try:
        yield session, base
    finally:
        session.close()
        server.shutdown()
        thread.join(timeout=10)
        server.server_close()


def submission(count=3, key="http-test"):
    return {"inventory_base64": base64.b64encode(inventory_bytes(count)).decode(),
            "dependencies_base64": base64.b64encode(dependency_bytes()).decode(),
            "profile": "rvtools", "idempotency_key": key}
