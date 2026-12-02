import base64
import json

from migrateiq.api import AssessmentAPI
from migrateiq.security import Principal

MIME = {"docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}


def dispatch(api: AssessmentAPI, actor: Principal, method: str, path: str, body: bytes) -> tuple[int, bytes, str]:
    if len(body) > 3 * 1048576:
        raise ValueError("Request exceeds transport size limit")
    data = json.loads(body) if body else {}
    if not isinstance(data, dict):
        raise ValueError("JSON request body must be an object")
    parts = path.strip("/").split("/")
    if parts == ["assessments"] and method == "POST":
        raw = base64.b64decode(data["inventory_base64"], validate=True)
        dep = base64.b64decode(data["dependencies_base64"], validate=True) if data.get("dependencies_base64") else None
        aid = api.start(actor, raw, data["profile"], dep, data["idempotency_key"])
        return reply(202, {"assessment_id": aid, "mode": "local-development"})
    if len(parts) != 3 or parts[0] != "assessments":
        return reply(404, {"error": "Route not found"})
    _, aid, action = parts
    if method == "POST" and action in ("preview", "approve", "download"):
        if type(data.get("revision")) is not int or data["revision"] < 1:
            raise ValueError("revision must be a positive integer")
    if action == "download" and "final" in data and type(data["final"]) is not bool:
        raise ValueError("final must be a boolean")
    if method == "GET" and action == "status":
        return reply(200, api.status(actor, aid))
    if method == "GET" and action == "review":
        return reply(200, api.review(actor, aid).model_dump(mode="json"))
    if method == "POST" and action == "run":
        revision = api.run(actor, aid)
        return reply(200, {"assessment_id": aid, "revision": revision.revision, "status": "completed"})
    if method == "POST" and action == "preview":
        return reply(200, api.preview(actor, aid, data["revision"], data["change"]))
    if method == "POST" and action == "confirm":
        return reply(202, {"revision": api.confirm(actor, aid, data["token"]), "status": "queued"})
    if method == "POST" and action == "approve":
        api.approve(actor, aid, data["revision"])
        return reply(200, {"revision": data["revision"], "status": "approved"})
    if method == "POST" and action == "download":
        return 200, api.download(actor, aid, data["revision"], data["format"], data.get("final", True)), MIME[data["format"]]
    if method == "GET" and action == "pricing":
        return reply(200, api.review(actor, aid).costs)
    return reply(405, {"error": "Unsupported method/action"})


def reply(status: int, data: dict) -> tuple[int, bytes, str]:
    return status, json.dumps(data).encode(), "application/json"
