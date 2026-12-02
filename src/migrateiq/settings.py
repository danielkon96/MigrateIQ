import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def config(name: str) -> dict:
    return json.loads((ROOT / "config" / f"{name}.json").read_text(encoding="utf-8"))
