import json
import os

import azure.functions as func

from migrateiq.http import dispatch
from migrateiq.runtime import ConfigError, build
from migrateiq.security import Unauthenticated
from migrateiq.storage import Conflict

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


@app.route(route="health", methods=["GET"])
def health(req: func.HttpRequest) -> func.HttpResponse:
    return func.HttpResponse(
        json.dumps({"status": "development", "mode": os.getenv("MIGRATEIQ_MODE", "synthetic"),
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
    try:
        runtime = build()
        principal = runtime.authenticate(req.headers.get("Authorization"))
        path = "assessments" + ("/" + req.route_params["rest"] if req.route_params.get("rest") else "")
        status, data, mime = dispatch(runtime.api(), principal, req.method, path, req.get_body())
        return func.HttpResponse(data, status_code=status, mimetype=mime)
    except ConfigError as exc:
        return func.HttpResponse(f"Configuration problem: {exc}", status_code=503)
    except Unauthenticated as exc:
        return func.HttpResponse(str(exc), status_code=401)
    except PermissionError as exc:
        return func.HttpResponse(str(exc), status_code=403)
    except Conflict as exc:
        return func.HttpResponse(str(exc), status_code=409)
    except KeyError:
        return func.HttpResponse("Resource/required field not found", status_code=404)
    except (ValueError, TypeError) as exc:
        return func.HttpResponse(str(exc), status_code=400)
