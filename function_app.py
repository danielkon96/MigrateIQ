import json
import os
import secrets
from pathlib import Path

import azure.functions as func

from migrateiq.api import AssessmentAPI
from migrateiq.http import dispatch
from migrateiq.security import Principal
from migrateiq.storage import Conflict, Store

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


@app.route(route="health", methods=["GET"])
def health(req: func.HttpRequest) -> func.HttpResponse:
    return func.HttpResponse(
        json.dumps({"status": "development", "mode": os.getenv("MIGRATEIQ_MODE", "local"),
                    "cloud_verified": False}),
        mimetype="application/json",
    )


@app.route(route="assessments", methods=["POST"])
def assessment_start(req: func.HttpRequest) -> func.HttpResponse:
    return _assessment_action(req)


@app.route(route="assessments/{*rest}", methods=["GET", "POST"])
def assessment_action(req: func.HttpRequest) -> func.HttpResponse:
    return _assessment_action(req)


def _assessment_action(req: func.HttpRequest) -> func.HttpResponse:
    if os.getenv("MIGRATEIQ_MODE", "local") != "local":
        return func.HttpResponse("Cloud activation gated: see feasibility register", status_code=503)
    token = os.getenv("MIGRATEIQ_LOCAL_TOKEN", "")
    if len(token) < 24 or not secrets.compare_digest(req.headers.get("Authorization", ""), f"Bearer {token}"):
        return func.HttpResponse("Local bearer authentication required", status_code=401)
    try:
        api = AssessmentAPI(Store(Path(os.getenv("MIGRATEIQ_STORE", ".migrateiq/assessments.db"))))
        path = "assessments" + ("/" + req.route_params["rest"] if req.route_params.get("rest") else "")
        status, data, mime = dispatch(api, Principal("local:architect", {"architect"}), req.method, path, req.get_body())
        return func.HttpResponse(data, status_code=status, mimetype=mime)
    except PermissionError as exc:
        return func.HttpResponse(str(exc), status_code=403)
    except Conflict as exc:
        return func.HttpResponse(str(exc), status_code=409)
    except KeyError:
        return func.HttpResponse("Resource/required field not found", status_code=404)
    except (ValueError, TypeError) as exc:
        return func.HttpResponse(str(exc), status_code=400)
