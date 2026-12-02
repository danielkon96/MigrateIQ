from migrateiq.analysis.profile import profile
from migrateiq.analysis.risks import risks
from migrateiq.analysis.waves import assign_waves
from migrateiq.analysis.sizing import size
from migrateiq.classification import classify
from migrateiq.knowledge import retrieve
from migrateiq.models import Revision
from migrateiq.pricing.scenarios import PriceProvider, calculate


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
