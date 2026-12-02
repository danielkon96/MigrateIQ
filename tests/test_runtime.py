import pytest

from migrateiq import runtime as rt
from migrateiq.preflight import check
from migrateiq.pricing.retail import RetailPrices
from migrateiq.pricing.scenarios import IllustrativePrices
from migrateiq.security import AzureSafety, LocalSafety, Unauthenticated

TOKEN = "t" * 32
CLOUD = {"MIGRATEIQ_MODE": "cloud",
         "AZURE_TENANT_ID": "11111111-1111-1111-1111-111111111111",
         "MIGRATEIQ_API_AUDIENCE": "api://migrateiq",
         "MIGRATEIQ_ALLOWED_CLIENT_IDS": "client-a, client-b",
         "AZURE_CONTENT_SAFETY_ENDPOINT": "https://synthetic.cognitiveservices.azure.com"}


def test_default_and_legacy_values_select_synthetic_without_connections():
    for env in ({}, {"MIGRATEIQ_MODE": "local"}, {"MIGRATEIQ_MODE": " Synthetic "}):
        runtime = rt.build({**env, "MIGRATEIQ_LOCAL_TOKEN": TOKEN})
        assert runtime.mode == "synthetic"
        assert isinstance(runtime.prices, IllustrativePrices) and isinstance(runtime.safety, LocalSafety)
    assert runtime.authenticate(f"Bearer {TOKEN}").subject == "local:architect"
    for header in (None, "Bearer wrong"):
        with pytest.raises(Unauthenticated):
            runtime.authenticate(header)


def test_invalid_mode_and_missing_cloud_settings_are_explicit():
    with pytest.raises(rt.ConfigError, match="MIGRATEIQ_MODE"):
        rt.build({"MIGRATEIQ_MODE": "prod"})
    with pytest.raises(rt.ConfigError, match="AZURE_TENANT_ID.*AZURE_CONTENT_SAFETY_ENDPOINT"):
        rt.build({"MIGRATEIQ_MODE": "cloud"})
    assert rt.missing_settings({**CLOUD, "AZURE_TENANT_ID": "  "}) == ["AZURE_TENANT_ID"]


def test_cloud_mode_uses_live_pricing_entra_and_content_safety(monkeypatch):
    class Credential:
        pass

    monkeypatch.setattr("azure.identity.DefaultAzureCredential", Credential)
    runtime = rt.build(CLOUD)
    assert runtime.mode == "cloud"
    assert isinstance(runtime.prices, RetailPrices) and isinstance(runtime.safety, AzureSafety)
    for header in (None, "Basic abc"):
        with pytest.raises(Unauthenticated):
            runtime.authenticate(header)


def test_preflight_reports_each_mode():
    rows, ready = check({"MIGRATEIQ_MODE": "synthetic", "MIGRATEIQ_LOCAL_TOKEN": TOKEN})
    assert ready and rows[0][1] == "SYNTHETIC"
    rows, ready = check({"MIGRATEIQ_MODE": "cloud"})
    assert not ready
    statuses = {name: status for name, status, _ in rows}
    assert statuses["AZURE_TENANT_ID"] == "MISSING"
    assert statuses["AZURE_STORAGE_ACCOUNT_URL"].startswith("not set")
    rows, ready = check(CLOUD)
    assert ready
    assert check({"MIGRATEIQ_MODE": "nope"})[1] is False
