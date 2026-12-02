from migrateiq.orchestration import STAGES

TOOLS = ("code_interpreter", "pricing", "knowledge_search", "report")


def definition(model_deployment: str, implemented: set[str]) -> dict:
    if not model_deployment:
        raise ValueError("A verified Foundry model deployment is required")
    if implemented != set(TOOLS):
        raise ValueError("Exactly four implemented tools are required; pending/extra tools prohibited")
    return {"version": "migrateiq-agent-v1", "model": model_deployment,
            "stages": list(STAGES), "tools": list(TOOLS),
            "hosted_provisioned": False,
            "limitation": "Logical contract only; selected Foundry API generation and staging adapter unverified"}
