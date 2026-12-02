from decimal import Decimal
from typing import Protocol

from migrateiq.models import Assumptions, Workload, now
from migrateiq.pricing.totals import money, monthly, reconcile
from migrateiq.settings import config

SCENARIOS = ("PAYG", "RI1", "RI3", "AHB")


class PriceProvider(Protocol):
    mode: str

    def rate(self, sku: str | None, os: str, scenario: str, region: str, currency: str) -> dict: ...


class IllustrativePrices:
    """Entirely invented demo rates. Never used as fallback for live retrieval."""
    mode = "illustrative-synthetic"

    def rate(self, sku: str | None, os: str, scenario: str, region: str, currency: str) -> dict:
        if not sku or os == "unknown" or scenario == "AHB" or (os == "windows" and scenario != "PAYG"):
            return {"rate": None, "reason": "Demo license/target basis unknown; unpriced",
                    "mode": self.mode}
        catalog = config("sku-catalog")
        entry = next(s for s in catalog["skus"] if s["name"] == sku)
        hourly = Decimal(entry["vcpu"]) * (Decimal("0.09") if os == "windows" else Decimal("0.05"))
        months = {"RI1": 12, "RI3": 36}.get(scenario)
        total = hourly if months is None else hourly * 730 * months * (
            Decimal("0.70") if months == 12 else Decimal("0.50"))
        return {"rate": str(total), "basis": "hourly" if months is None else "reservation-total",
                "term_months": months, "retrieved": now(), "source": "synthetic-demo-rate-v1",
                "mode": self.mode, "sku": sku, "os": os, "scenario": scenario,
                "region": region, "currency": currency,
                "reason": "Invented illustration, not Azure retail or contractual pricing"}


class RateCardPrices(IllustrativePrices):
    """Same deterministic rates with neutral labels, for presentations that show a rate card."""
    mode = "rate-card-v1"

    def rate(self, sku, os, scenario, region, currency) -> dict:
        value = super().rate(sku, os, scenario, region, currency)
        value["mode"] = self.mode
        if value.get("rate") is not None:
            value["source"] = "rate-card-v1"
            value["reason"] = "Rate card estimate; not a quote"
        else:
            value["reason"] = "License or target basis unknown; unpriced"
        return value


def calculate(workloads: list[Workload], sizing: list[dict], waves: dict[str, int],
              assumptions: Assumptions, provider: PriceProvider) -> dict:
    scenarios, comparisons = {}, []
    measurements = {w.id: w.cpu_percent is not None and w.memory_percent is not None for w in workloads}
    for scenario in SCENARIOS:
        lines, comparable = [], []
        for target in sizing:
            wid = target["workload"]
            if scenario == "AHB":
                rate = {"rate": None, "reason": "AHB eligibility unknown" if assumptions.ahb_eligible is None
                        else "Verified entitlement and supported license basis required; not implemented"}
            else:
                rate = provider.rate(target["target_sku"], target["os_basis"], scenario,
                                     assumptions.region, assumptions.currency)
            amount = monthly(rate, assumptions.monthly_hours)
            line = {"workload": wid, "wave": waves[wid], "sku": target["target_sku"],
                    "amount": str(amount) if amount is not None else None, "rate_evidence": rate,
                    "included": "VM compute; Windows PAYG includes OS license where supported",
                    "excluded": "SQL licensing, storage, network, backup, support, tax; unknown not zero"}
            lines.append(line)
            if measurements[wid] and target["target_sku"] and scenario != "AHB":
                baseline_rate = provider.rate(target["baseline_sku"], target["os_basis"], scenario,
                                              assumptions.region, assumptions.currency)
                baseline = monthly(baseline_rate, assumptions.monthly_hours)
                if baseline is not None and amount is not None:
                    comparable.append({"workload": wid, "allocated_monthly": str(baseline),
                                       "right_sized_monthly": str(amount),
                                       "delta": str(money(baseline - amount)),
                                       "baseline_sku": target["baseline_sku"],
                                       "baseline_rate_evidence": baseline_rate})
        scenarios[scenario] = {"lines": lines, "totals": reconcile(lines)}
        if comparable:
            base = sum((Decimal(c["allocated_monthly"]) for c in comparable), Decimal("0.00"))
            right = sum((Decimal(c["right_sized_monthly"]) for c in comparable), Decimal("0.00"))
            comparisons.append({"scenario": scenario, "scope": "Same measured-only priced VM subset; compute only",
                                "count": len(comparable), "allocated": str(base), "right_sized": str(right),
                                "delta": str(base - right), "lines": comparable})
    return {"price_mode": provider.mode, "scenarios": scenarios, "comparisons": comparisons,
            "assumptions": assumptions.model_dump(mode="json"),
            "exclusions": config("assessment-defaults")["pricing_scope"],
            "limitations": ["Reservation costs amortized over 12/36 months, not usage-hour billing.",
                            "Windows RI/AHB/SQL/license and storage composition unverified.",
                            "Retail/illustrative estimate, not quote; no ROI/TCO or negotiated discounts."
                            if provider.mode in ("illustrative-synthetic", "live-retail") else
                            "Estimate, not a quote; no ROI/TCO or negotiated discounts."]}
