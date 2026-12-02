from datetime import date
from urllib.parse import urlparse

from migrateiq.models import Citation
from migrateiq.settings import config


def retrieve() -> list[Citation]:
    return [Citation.model_validate(item) for item in config("knowledge-sources")["sources"]]


def validate_citations(ids: list[str], evidence: list[Citation]):
    records = {c.id: c for c in evidence}
    if len(records) != len(evidence):
        raise ValueError("Conflicting duplicate guidance identifiers")
    for key in ids:
        if key not in records:
            raise ValueError(f"Guidance citation missing: {key}")
        citation = records[key]
        if urlparse(citation.url).hostname != "learn.microsoft.com":
            raise ValueError("Unapproved guidance origin")
        age = (date.today() - date.fromisoformat(citation.retrieved)).days
        if age > 45 or age < 0:
            raise ValueError(f"Guidance stale/future dated: {key}; refresh before assessment")
