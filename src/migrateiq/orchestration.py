from time import monotonic
from typing import Callable

from migrateiq.models import Revision, now
from migrateiq.settings import config
from migrateiq.storage import Store
from migrateiq.telemetry import event

STAGES = ("Profile", "Classify", "Size & Price", "Report")


def run_stages(store: Store, aid: str, owner: str, handlers: dict[str, Callable[[Revision], Revision]]) -> Revision:
    version = store.claim(aid, owner)
    revision = store.get(aid, owner, version)
    state = store.state(aid, owner)
    limits = config("assessment-defaults")
    try:
        for stage, handler in handlers.items():
            checkpoint = store.latest_checkpoint(aid, owner, stage)
            if checkpoint is not None and state["stages"].get(stage, {}).get("status") == "completed":
                revision = checkpoint
                continue
            previous = state["stages"].get(stage, {})
            attempts = previous.get("attempts", 0) + 1
            if attempts > limits["max_stage_attempts"]:
                raise ValueError(f"{stage}: retry budget exhausted; operator correction/new run required")
            started = monotonic()
            state.update(status="running", updated=now())
            state["stages"][stage] = {"status": "running", "attempts": attempts, "started": now()}
            store.checkpoint(aid, owner, version, stage, revision, state)
            try:
                result = handler(revision.model_copy(deep=True))
                if monotonic() - started > limits["stage_timeout_seconds"]:
                    raise TimeoutError(f"{stage}: stage exceeded development time budget")
                if (result.assessment_id, result.revision, result.owner) != (aid, version, owner):
                    raise ValueError("Stage returned mismatched assessment/revision/owner")
                revision = result
            except Exception as exc:
                # Persist failure, then propagate. Never turn partial computation into success.
                state.update(status="failed", updated=now())
                state["stages"][stage].update(status="failed", error_type=type(exc).__name__,
                                               action="Inspect local failure; correct inputs/provider and retry",
                                               duration_seconds=round(monotonic() - started, 4))
                store.checkpoint(aid, owner, version, stage, revision, state)
                event("stage_failed", aid, stage=stage, error_type=type(exc).__name__)
                raise
            state["stages"][stage].update(status="completed", finished=now(),
                                           duration_seconds=round(monotonic() - started, 4))
            state.update(updated=now())
            store.checkpoint(aid, owner, version, stage, revision, state)
            event("stage_completed", aid, stage=stage,
                  duration_seconds=state["stages"][stage]["duration_seconds"])
        state.update(status="completed", updated=now())
        store.checkpoint(aid, owner, version, "Result", revision, state)
        return revision
    finally:
        store.release(aid, owner, version)


def result(store: Store, aid: str, owner: str) -> Revision:
    revision = store.latest_checkpoint(aid, owner, "Result")
    if revision is None:
        raise ValueError("Assessment incomplete; inspect status and resume")
    return revision
