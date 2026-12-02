import json

import azure.functions as func

from function_app import health
from migrateiq.settings import config


def test_health_discloses_development():
    response = health(func.HttpRequest(method="GET", url="http://localhost/api/health", body=b""))
    assert response.status_code == 200
    assert json.loads(response.get_body())["cloud_verified"] is False
    assert config("assessment-defaults")["synthetic_only"] is True
