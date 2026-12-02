import re
import time
from datetime import datetime, timezone
from decimal import Decimal
from urllib.parse import urlencode, urlparse

import requests

from migrateiq.settings import config

URL = "https://prices.azure.com/api/retail/prices"


def match_rate(items: list[dict], sku: str, os: str, scenario: str, region: str, currency: str) -> dict:
    term = {"RI1": "1 Year", "RI3": "3 Years"}.get(scenario)
    matches = []
    for item in items:
        if item.get("armSkuName") != sku or item.get("armRegionName") != region or item.get("currencyCode") != currency:
            continue
        if item.get("productName") != "Virtual Machines Dsv5 Series" + (" Windows" if os == "windows" else ""):
            continue
        if any(tag in (item.get("skuName", "") + item.get("meterName", "")).lower()
               for tag in ("spot", "low priority", "dev/test", "devtest")):
            continue
        if item.get("unitOfMeasure") != "1 Hour" or item.get("isPrimaryMeterRegion") is not True:
            continue
        if Decimal(str(item.get("tierMinimumUnits", 0))) != 0:
            continue
        if item.get("type") != ("Reservation" if term else "Consumption") or item.get("reservationTerm") != term:
            continue
        effective = datetime.fromisoformat(item["effectiveStartDate"].replace("Z", "+00:00"))
        if effective > datetime.now(timezone.utc):
            continue
        matches.append(item)
    if len(matches) > 1:
        raise ValueError(f"Ambiguous retail meters for {sku}/{os}/{scenario}; operator matching required")
    base = {"sku": sku, "os": os, "scenario": scenario, "region": region, "currency": currency,
            "retrieved": datetime.now(timezone.utc).isoformat(), "source": URL,
            "rate": None, "basis": "reservation-total" if term else "hourly",
            "term_months": {"RI1": 12, "RI3": 36}.get(scenario), "mode": "live-retail"}
    if not matches:
        return {**base, "reason": "No uniquely supported meter; unpriced"}
    item = matches[0]
    rate = Decimal(str(item["retailPrice"]))
    if not rate.is_finite() or rate < 0:
        raise ValueError("Invalid retail rate")
    return {**base, "rate": str(rate), "meter_id": item["meterId"],
            "effective": item["effectiveStartDate"], "unit": item["unitOfMeasure"], "raw": item}


class RetailPrices:
    mode = "live-retail"

    def __init__(self, session=None):
        self.session = session or requests.Session()
        self.cache: dict[tuple, list[dict]] = {}
        self.retrieved: dict[tuple, str] = {}

    def items(self, sku: str, region: str, currency: str) -> list[dict]:
        if not re.fullmatch(r"Standard_D[0-9]+s_v5", sku) or region != "eastus" or currency != "USD":
            raise ValueError("Unsupported pricing request")
        key = (sku, region, currency)
        if key in self.cache:
            age = (datetime.now(timezone.utc) - datetime.fromisoformat(self.retrieved[key])).total_seconds()
            if age < config("assessment-defaults")["price_max_age_hours"] * 3600:
                return self.cache[key]
        query = {"$filter": f"armRegionName eq '{region}' and armSkuName eq '{sku}'",
                 "currencyCode": currency, "api-version": "2023-01-01-preview"}
        url = URL + "?" + urlencode(query)
        items, visited = [], set()
        for _ in range(config("assessment-defaults")["max_price_pages"]):
            if not url:
                self.cache[key] = items
                self.retrieved[key] = datetime.now(timezone.utc).isoformat()
                return items
            parsed = urlparse(url)
            if parsed.scheme != "https" or parsed.netloc != "prices.azure.com" or parsed.path != "/api/retail/prices":
                raise ValueError("Untrusted retail pagination origin")
            if url in visited:
                raise ValueError("Retail pagination loop")
            visited.add(url)
            for attempt in range(3):
                try:
                    response = self.session.get(url, timeout=20)
                    if response.status_code == 429 or response.status_code >= 500:
                        if attempt < 2:
                            time.sleep(0.25 * 2 ** attempt)
                            continue
                    response.raise_for_status()
                    page = response.json()
                    if not isinstance(page.get("Items"), list):
                        raise ValueError("Invalid retail response shape")
                    items.extend(page["Items"])
                    url = page.get("NextPageLink")
                    break
                except (requests.Timeout, requests.ConnectionError):
                    if attempt == 2:
                        raise
                    time.sleep(0.25 * 2 ** attempt)
        raise ValueError("Retail pagination exceeded bounded limit")

    def rate(self, sku: str | None, os: str, scenario: str, region: str, currency: str) -> dict:
        if not sku or os == "unknown":
            return {"rate": None, "reason": "Unsupported target/OS"}
        if scenario == "AHB" or (os == "windows" and scenario != "PAYG"):
            return {"rate": None, "reason": "License/benefit composition not verified; unpriced"}
        matched = match_rate(self.items(sku, region, currency), sku, os, scenario, region, currency)
        matched["retrieved"] = self.retrieved[(sku, region, currency)]
        return matched
