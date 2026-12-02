import argparse

from dotenv import load_dotenv

from migrateiq import runtime as rt


def check(env=None, live: bool = False) -> tuple[list[tuple[str, str, str]], bool]:
    """Return (component, status, detail) rows and whether the selected mode is ready."""
    import os
    env = os.environ if env is None else env
    rows, ready = [], True
    try:
        mode = rt.mode_of(env)
    except rt.ConfigError as exc:
        return [("MIGRATEIQ_MODE", "INVALID", str(exc))], False
    rows.append(("Mode", mode.upper(), "no network connections are made" if mode == "synthetic"
                 else "live pricing, Entra token validation and Content Safety are used"))
    if mode == "cloud":
        for name, purpose in rt.REQUIRED.items():
            present = bool(rt.value(env, name))
            ready &= present
            rows.append((name, "SET" if present else "MISSING", purpose))
    else:
        rows.append(("MIGRATEIQ_LOCAL_TOKEN", "SET" if len(rt.value(env, "MIGRATEIQ_LOCAL_TOKEN")) >= 24
                     else "NEEDS 24+ CHARS", "only needed for the local API server"))
    for name, purpose in rt.PLANNED.items():
        status = "SET" if rt.value(env, name) else "not set"
        rows.append((name, f"{status} (not used yet)", purpose + " - adapter not implemented"))
    if live and mode == "cloud" and ready:
        rows += live_probes(env)
        ready &= all(status == "PASS" for name, status, _ in rows if name.startswith("Live:"))
    return rows, ready


def live_probes(env) -> list[tuple[str, str, str]]:
    import requests
    from azure.identity import DefaultAzureCredential
    from migrateiq.pricing.retail import RetailPrices
    from migrateiq.security import AzureSafety
    results = []

    def run(name, action):
        try:
            results.append((f"Live: {name}", "PASS", str(action())))
        except Exception as exc:  # report every probe instead of stopping at the first failure
            results.append((f"Live: {name}", "FAIL", f"{type(exc).__name__}: {exc}"))

    run("Azure Retail Prices API", lambda: "Linux D2s_v5 PAYG rate "
        + str(RetailPrices().rate("Standard_D2s_v5", "linux", "PAYG", "eastus", "USD")["rate"]))
    tenant = rt.value(env, "AZURE_TENANT_ID")

    def entra():
        response = requests.get(f"https://login.microsoftonline.com/{tenant}/discovery/v2.0/keys", timeout=15)
        response.raise_for_status()
        return f"{len(response.json()['keys'])} signing keys"

    run("Entra signing keys", entra)
    run("Azure credential", lambda: DefaultAzureCredential().get_token(
        "https://cognitiveservices.azure.com/.default") and "token acquired")

    def safety():
        AzureSafety(rt.value(env, "AZURE_CONTENT_SAFETY_ENDPOINT"), DefaultAzureCredential()).check("Hello")
        return "benign text accepted"

    run("Content Safety", safety)
    return results


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Check .env settings for the selected mode")
    parser.add_argument("--live", action="store_true", help="also test the connections (cloud mode only)")
    args = parser.parse_args()
    rows, ready = check(live=args.live)
    width = max(len(name) for name, _, _ in rows)
    for name, status, detail in rows:
        print(f"{name:<{width}}  {status:<22} {detail}")
    print("\nReady." if ready else "\nNot ready: fix the items above.")
    raise SystemExit(0 if ready else 1)


if __name__ == "__main__":
    main()
