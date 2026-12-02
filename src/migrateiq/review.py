import json
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from migrateiq.agent.tools import local_classify
from migrateiq.analysis.dependencies import groups
from migrateiq.analysis.sizing import size
from migrateiq.models import Assumptions, Revision, Strategy, now
from migrateiq.orchestration import result
from migrateiq.storage import Conflict, Store


def changed_revision(revision: Revision, change: dict) -> tuple[Revision, list[str], dict]:
    if set(change) != {"kind", "workloads", "value", "reason"}:
        raise ValueError("Change requires kind,workloads,value,reason only")
    if not isinstance(change["reason"], str) or not change["reason"].strip():
        raise ValueError("An architect reason is required")
    kind, workloads, value = change["kind"], change["workloads"], change["value"]
    ids = {w.id for w in revision.inventory.workloads}
    if not isinstance(workloads, list) or not all(isinstance(w, str) for w in workloads):
        raise ValueError("workloads must be an identifier array")
    if set(workloads) - ids:
        raise ValueError("Unknown workload identifiers")
    proposed = revision.model_copy(deep=True)
    before = {}
    if kind == "assumptions":
        if workloads or not isinstance(value, dict):
            raise ValueError("Assumption changes use an empty workload list and object value")
        before = revision.assumptions.model_dump(mode="json")
        proposed.assumptions = Assumptions.model_validate({**before, **value})
        affected = sorted(ids)
    elif kind in ("wave", "strategy", "target"):
        if not workloads:
            raise ValueError("At least one workload is required")
        affected = set(workloads)
        if kind == "wave":
            for component in groups(ids, revision.dependencies)["groups"]:
                if affected.intersection(component):
                    affected.update(component)
            if type(value) is not int or value < 1 or value > 100:
                raise ValueError("Wave must be an integer 1..100")
        elif kind == "strategy":
            value = Strategy(value).value
        elif not isinstance(value, str):
            raise ValueError("Target must be a supported SKU name")
        key = {"wave": "waves", "strategy": "strategies", "target": "targets"}[kind]
        actual = (revision.waves["assignments"] if kind == "wave" else
                  {r["workload"]: r["strategy"] for r in revision.recommendations} if kind == "strategy" else
                  {s["workload"]: s["target_sku"] for s in revision.sizing})
        before = {wid: actual[wid] for wid in sorted(affected)}
        proposed.overrides.setdefault(key, {}).update({wid: value for wid in affected})
        affected = sorted(affected)
    else:
        raise ValueError("Unsupported change kind")
    local_classify(proposed)
    if proposed.waves["conflicts"]:
        raise ValueError("Unsatisfiable constraints: " + "; ".join(proposed.waves["conflicts"]))
    size(proposed.inventory.workloads, proposed.assumptions,
         proposed.overrides.get("targets"), proposed.overrides.get("strategies"))
    affected = sorted(set(affected) | {wid for wid in ids if
                      proposed.waves["assignments"].get(wid) != revision.waves["assignments"].get(wid)})
    if kind == "wave":
        before = {wid: revision.waves["assignments"][wid] for wid in affected}
    return proposed, affected, before


def preview(store: Store, aid: str, owner: str, version: int, change: dict) -> dict:
    current = result(store, aid, owner)
    if current.revision != version:
        raise Conflict("Stale revision: refresh review")
    proposed, affected, before = changed_revision(current, change)
    token = uuid4().hex
    payload = {"change": change, "before": before, "affected": affected}
    expires = (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()
    with store.connect() as db:
        row = store._row(db, aid, owner)
        if row["current"] != version:
            raise Conflict("Revision changed during preview")
        db.execute("INSERT INTO previews VALUES (?,?,?,?,?,?,0)",
                   (token, aid, version, owner, json.dumps(payload), expires))
    return {"token": token, "revision": version, "affected": affected, "before": before,
            "after": {wid: proposed.waves["assignments"][wid] for wid in affected}
                     if change["kind"] == "wave" else change["value"],
            "wave_assignments": {wid: proposed.waves["assignments"][wid] for wid in affected},
            "impact": "New revision; approval invalidated immediately on confirmation; prices and reports regenerate",
            "expires": expires, "requires_confirmation": True}


def confirm(store: Store, aid: str, owner: str, token: str) -> int:
    with store.connect() as db:
        store._row(db, aid, owner)
        row = db.execute("SELECT * FROM previews WHERE token=?", (token,)).fetchone()
        if row is None or row["used"] or row["expires"] <= now():
            raise Conflict("Preview expired/already used; preview again")
        if row["id"] != aid or row["owner"] != owner:
            raise PermissionError("Preview ownership mismatch")
        version, payload = row["revision"], json.loads(row["payload"])
    current = result(store, aid, owner)
    if current.revision != version:
        raise Conflict("Concurrent override: refresh and preview again")
    proposed, affected, before = changed_revision(current, payload["change"])
    proposed.revision += 1
    proposed.created = now()
    proposed.audit.append({"actor": owner, "time": now(), "reason": payload["change"]["reason"],
                           "kind": payload["change"]["kind"], "affected": payload["affected"],
                           "before": before,
                           "after": {wid: proposed.waves["assignments"][wid] for wid in affected}
                                    if payload["change"]["kind"] == "wave" else payload["change"]["value"]})
    proposed.profile, proposed.recommendations, proposed.risks = {}, [], []
    proposed.waves, proposed.sizing, proposed.costs = {}, [], {}
    store.append(proposed, version, token)
    return proposed.revision
