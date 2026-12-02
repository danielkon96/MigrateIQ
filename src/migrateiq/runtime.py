"""Selects synthetic (no connections) or cloud providers from environment settings."""
import os
import secrets
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Mapping

from migrateiq.api import AssessmentAPI
from migrateiq.pricing.retail import RetailPrices
from migrateiq.pricing.scenarios import IllustrativePrices
from migrateiq.security import AzureSafety, LocalSafety, Principal, Unauthenticated, verify_entra
from migrateiq.storage import Store

MODES = ("synthetic", "cloud")

# Needed by the cloud components that are implemented today.
REQUIRED = {
    "AZURE_TENANT_ID": "Entra tenant that issues caller tokens",
    "MIGRATEIQ_API_AUDIENCE": "Application ID URI or client ID of the protected backend API",
    "MIGRATEIQ_ALLOWED_CLIENT_IDS": "Comma-separated client IDs allowed to call the API (Copilot connector)",
    "AZURE_CONTENT_SAFETY_ENDPOINT": "https://<resource>.cognitiveservices.azure.com",
}

# Recognised, but their adapters are not built yet, so values are recorded and not used.
PLANNED = {
    "AZURE_STORAGE_ACCOUNT_URL": "Blob storage state and artifacts",
    "AZURE_STORAGE_QUEUE_URL": "Stage queue",
    "AZURE_AI_PROJECT_ENDPOINT": "Foundry agent project",
    "AZURE_AI_MODEL_DEPLOYMENT": "Foundry model deployment",
    "AZURE_AI_SEARCH_ENDPOINT": "Guidance index",
    "AZURE_AI_SEARCH_INDEX": "Guidance index name",
    "APPLICATIONINSIGHTS_CONNECTION_STRING": "Telemetry export",
}


class ConfigError(ValueError):
    pass


def value(env: Mapping[str, str], name: str) -> str:
    return (env.get(name) or "").strip()


def mode_of(env: Mapping[str, str]) -> str:
    chosen = (value(env, "MIGRATEIQ_MODE") or "synthetic").lower()
    chosen = "synthetic" if chosen == "local" else chosen
    if chosen not in MODES:
        raise ConfigError(f"MIGRATEIQ_MODE must be one of {', '.join(MODES)}; found '{chosen}'")
    return chosen


def missing_settings(env: Mapping[str, str]) -> list[str]:
    needed = list(REQUIRED) if mode_of(env) == "cloud" else []
    return [name for name in needed if not value(env, name)]


@dataclass
class Runtime:
    mode: str
    store_path: Path
    prices: object
    safety: object
    authenticate: Callable[[str | None], Principal]

    def api(self) -> AssessmentAPI:
        return AssessmentAPI(Store(self.store_path), self.prices, self.safety)


def build(env: Mapping[str, str] | None = None) -> Runtime:
    env = os.environ if env is None else env
    mode = mode_of(env)
    store = Path(value(env, "MIGRATEIQ_STORE") or ".migrateiq/assessments.db")
    if mode == "synthetic":
        token = value(env, "MIGRATEIQ_LOCAL_TOKEN")

        def authenticate(header: str | None) -> Principal:
            if len(token) < 24:
                raise ConfigError("Set MIGRATEIQ_LOCAL_TOKEN to at least 24 characters")
            if header is None or not secrets.compare_digest(header, f"Bearer {token}"):
                raise Unauthenticated("Valid local bearer token required")
            return Principal("local:architect", {"architect"})

        return Runtime(mode, store, IllustrativePrices(), LocalSafety(), authenticate)
    gaps = missing_settings(env)
    if gaps:
        raise ConfigError("Cloud mode needs: " + ", ".join(gaps))
    from azure.identity import DefaultAzureCredential
    tenant, audience = value(env, "AZURE_TENANT_ID"), value(env, "MIGRATEIQ_API_AUDIENCE")
    clients = {c.strip() for c in value(env, "MIGRATEIQ_ALLOWED_CLIENT_IDS").split(",") if c.strip()}

    def authenticate(header: str | None) -> Principal:
        if not header or not header.startswith("Bearer "):
            raise Unauthenticated("Bearer token required")
        return verify_entra(header[7:], tenant, audience, clients)

    safety = AzureSafety(value(env, "AZURE_CONTENT_SAFETY_ENDPOINT"), DefaultAzureCredential())
    return Runtime(mode, store, RetailPrices(), safety, authenticate)
