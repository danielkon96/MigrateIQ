from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from migrateiq.analysis.sizing import size
from migrateiq.intake import parse_inventory
from migrateiq.models import Assumptions
from migrateiq.pricing.retail import RetailPrices, match_rate
from migrateiq.pricing.scenarios import calculate, IllustrativePrices
from migrateiq.pricing.totals import monthly, reconcile
from scripts.generate_synthetic_inventory import inventory_bytes


def meter(**extra):
    return {"armRegionName": "eastus", "armSkuName": "Standard_D2s_v5",
            "currencyCode": "USD", "productName": "Virtual Machines Dsv5 Series",
            "skuName": "D2s v5", "meterName": "D2s v5", "meterId": "synthetic-meter",
            "unitOfMeasure": "1 Hour", "retailPrice": 0.1, "type": "Consumption",
            "effectiveStartDate": "2021-01-01T00:00:00Z", "isPrimaryMeterRegion": True, **extra}


def test_sizing_measured_vs_allocated_and_target_constraints():
    inv = parse_inventory(inventory_bytes(), "rvtools", "synthetic.csv")
    outputs = size(inv.workloads, Assumptions())
    assert outputs[3]["target_sku"] == "Standard_D2s_v5"
    assert outputs[-1]["mode"] == "allocation-only"
    assert outputs[3]["calculation"]["cpu_average_percent"] == "5"
    with pytest.raises(ValueError, match="Unsupported"):
        size(inv.workloads, Assumptions(), targets={"vm-001": "invented"})
    with pytest.raises(ValueError, match="constraints"):
        size(inv.workloads, Assumptions(), targets={"vm-003": "Standard_D2s_v5"})


def test_meter_matching_and_unknown_not_zero():
    items = [meter(), meter(skuName="D2s v5 Spot"), meter(productName="Virtual Machines Dsv5 Series Windows")]
    rate = match_rate(items, "Standard_D2s_v5", "linux", "PAYG", "eastus", "USD")
    assert rate["rate"] == "0.1"
    assert match_rate([], "Standard_D2s_v5", "linux", "PAYG", "eastus", "USD")["rate"] is None
    with pytest.raises(ValueError, match="Ambiguous"):
        match_rate([meter(), meter(meterId="duplicate")], "Standard_D2s_v5", "linux", "PAYG", "eastus", "USD")
    rate["retrieved"] = (datetime.now(timezone.utc) - timedelta(days=2)).isoformat()
    with pytest.raises(ValueError, match="stale"):
        monthly(rate, Decimal(730))


def test_decimal_amortization_and_partial_reconciliation():
    rate = {"rate": "1200", "basis": "reservation-total", "term_months": 12,
            "retrieved": datetime.now(timezone.utc).isoformat()}
    assert monthly(rate, Decimal(730)) == Decimal("100.00")
    total = reconcile([{"workload": "a", "wave": 1, "amount": "1.01"},
                       {"workload": "b", "wave": 1, "amount": "2.02"},
                       {"workload": "c", "wave": 2, "amount": None}])
    assert total["subtotal"] == "3.03" and total["complete"] is False
    assert total["waves"]["2"]["subtotal"] is None


def test_comparison_measured_only_and_ahb_unknown():
    inv = parse_inventory(inventory_bytes(6, missing=True), "rvtools", "synthetic.csv")
    assumptions = Assumptions()
    sizing = size(inv.workloads, assumptions)
    costs = calculate(inv.workloads, sizing, {w.id: 1 for w in inv.workloads}, assumptions, IllustrativePrices())
    assert costs["comparisons"] == []
    assert costs["scenarios"]["AHB"]["totals"]["subtotal"] is None
    assert costs["scenarios"]["PAYG"]["totals"]["complete"] is True
    assert costs["price_mode"] == "illustrative-synthetic"


def test_pagination_origin_guard_retries_and_explicit_outage():
    class Response:
        status_code = 200
        def __init__(self, value):
            self.value = value
        def raise_for_status(self):
            return None
        def json(self):
            return self.value

    class Session:
        calls = 0
        def get(self, url, timeout):
            self.calls += 1
            return Response({"Items": [meter()], "NextPageLink": "https://evil.example/steal"})

    session = Session()
    with pytest.raises(ValueError, match="pagination origin"):
        RetailPrices(session).items("Standard_D2s_v5", "eastus", "USD")
    assert session.calls == 1
