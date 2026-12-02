import json
import logging

FIELDS = {"stage", "duration_seconds", "error_type", "revision", "status", "tool", "count"}


def event(name: str, assessment_id: str, **fields):
    safe = {key: value for key, value in fields.items() if key in FIELDS}
    logging.getLogger("migrateiq").info(json.dumps({"event": name, "assessment_id": assessment_id, **safe}))
