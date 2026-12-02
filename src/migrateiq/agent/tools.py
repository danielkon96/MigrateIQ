from migrateiq.analysis.profile import profile
from migrateiq.analysis.risks import risks
from migrateiq.analysis.waves import assign_waves
from migrateiq.analysis.sizing import size
from migrateiq.classification import classify
from migrateiq.knowledge import retrieve
from migrateiq.models import Revision
from migrateiq.pricing.scenarios import PriceProvider, calculate
from migrateiq.security import Principal, authorize
from migrateiq.storage import Store


def local_profile(revision: Revision) -> Revision:
    revision.profile = profile(revision.inventory)
    revision.evidence = retrieve()
    return revision


def local_classify(revision: Revision) -> Revision:
    revision.recommendations = classify(revision.inventory.workloads, revision.evidence,
                                        revision.overrides.get("strategies"))
    revision.risks = risks(revision.inventory.workloads, revision.dependencies, revision.evidence)
    revision.waves = assign_waves({w.id for w in revision.inventory.workloads}, revision.dependencies,
                                  revision.overrides.get("waves"))
    return revision


def validate_tool_result(reference: dict, result: Revision) -> Revision:
    if set(reference) != {"assessment_id", "revision"}:
        raise ValueError("Tool reference accepts assessment_id and revision only")
    if (result.assessment_id, result.revision) != (reference["assessment_id"], reference["revision"]):
        raise ValueError("Tool returned wrong assessment/revision")
    return Revision.model_validate(result.model_dump())


def local_price(revision: Revision, provider: PriceProvider) -> Revision:
    revision.sizing = size(revision.inventory.workloads, revision.assumptions,
                           revision.overrides.get("targets"), revision.overrides.get("strategies"))
    revision.costs = calculate(revision.inventory.workloads, revision.sizing, revision.waves["assignments"],
                               revision.assumptions, provider)
    return revision


class LocalToolRegistry:
    """Four locally implemented handlers; not a hosted Code Interpreter integration."""

    def __init__(self, store: Store, actor: Principal, provider: PriceProvider):
        authorize(actor, "architect")
        self.store, self.actor, self.provider = store, actor, provider

    def _revision(self, reference: dict) -> Revision:
        if set(reference) != {"assessment_id", "revision"} or type(reference["revision"]) is not int:
            raise ValueError("Only a validated revision reference is accepted")
        from migrateiq.orchestration import result
        revision = result(self.store, reference["assessment_id"], self.actor.subject)
        return validate_tool_result(reference, revision)

    def code_interpreter(self, reference: dict, stage: str) -> dict:
        revision = self._revision(reference)
        if stage not in ("Profile", "Classify"):
            raise ValueError("Only versioned local profile/classify helpers allowed; no code/path input")
        output = local_profile(revision) if stage == "Profile" else local_classify(revision)
        return {"assessment_id": output.assessment_id, "revision": output.revision,
                "mode": "local-helper-not-hosted-interpreter",
                "profile": output.profile, "recommendations": output.recommendations}

    def pricing(self, reference: dict) -> dict:
        return local_price(self._revision(reference), self.provider).costs

    def knowledge_search(self, reference: dict) -> list[dict]:
        return [c.model_dump(mode="json") for c in self._revision(reference).evidence]

    def report(self, reference: dict) -> list[dict]:
        from migrateiq.reports.publish import publish
        return [a.model_dump(mode="json") for a in publish(self.store, self._revision(reference))]

    def handlers(self) -> dict:
        return {name: getattr(self, name) for name in ("code_interpreter", "pricing", "knowledge_search", "report")}
