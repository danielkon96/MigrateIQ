from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP

from migrateiq.settings import config

CENT = Decimal("0.01")


def money(amount: Decimal) -> Decimal:
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


def monthly(rate: dict, hours: Decimal) -> Decimal | None:
    if rate.get("rate") is None:
        return None
    retrieved = datetime.fromisoformat(rate["retrieved"])
    age = (datetime.now(timezone.utc) - retrieved).total_seconds()
    if age < -60 or age > config("assessment-defaults")["price_max_age_hours"] * 3600:
        raise ValueError("Rate evidence stale/future; retrieve again")
    value = Decimal(rate["rate"])
    if not value.is_finite() or value < 0:
        raise ValueError("Invalid rate")
    if rate["basis"] == "hourly":
        return money(value * hours)
    if rate["basis"] == "reservation-total" and rate["term_months"] in (12, 36):
        return money(value / Decimal(rate["term_months"]))
    raise ValueError("Unsupported rate unit/term")


def reconcile(lines: list[dict]) -> dict:
    priced = [Decimal(line["amount"]) for line in lines if line["amount"] is not None]
    waves = {}
    for wave in sorted({line["wave"] for line in lines}):
        wave_lines = [line for line in lines if line["wave"] == wave]
        amounts = [Decimal(line["amount"]) for line in wave_lines if line["amount"] is not None]
        waves[str(wave)] = {"subtotal": str(sum(amounts, Decimal("0.00"))) if amounts else None,
                            "priced": len(amounts), "unpriced": len(wave_lines) - len(amounts)}
    return {"subtotal": str(sum(priced, Decimal("0.00"))) if priced else None,
            "complete": len(priced) == len(lines) and bool(lines),
            "priced": len(priced), "unpriced": len(lines) - len(priced),
            "waves": waves, "rounding": "USD cents ROUND_HALF_UP per line; sum rounded lines",
            "scope": "compute-only subtotal; excluded components unknown, not zero"}
