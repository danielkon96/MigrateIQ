from datetime import datetime, timezone
from decimal import Decimal
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Strategy(StrEnum):
    REHOST = "rehost"
    REPLATFORM = "replatform"
    REFACTOR = "refactor"
    REPURCHASE = "repurchase"
    RETAIN = "retain"
    RETIRE = "retire"


class Source(Model):
    file: str
    sha256: str
    row: int = Field(ge=2)


class Workload(Model):
    id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$")
    name: str
    vcpu: int = Field(gt=0, le=1024)
    memory_gib: Decimal = Field(gt=0)
    storage_gib: Decimal = Field(ge=0)
    os: str
    application: str = "unknown"
    sql_version: str | None = None
    cpu_percent: Decimal | None = Field(default=None, ge=0, le=100)
    memory_percent: Decimal | None = Field(default=None, ge=0, le=100)
    statistic: Literal["supplied-average"] = "supplied-average"
    synthetic: Literal[True] = True
    source: Source


class Disposition(Model):
    row: int
    status: Literal["accepted", "rejected", "duplicate"]
    record_id: str | None = None
    message: str


class Inventory(Model):
    profile: str
    file_sha256: str
    workloads: list[Workload]
    dispositions: list[Disposition]
    findings: list[str] = Field(default_factory=list)
    source_rows: list[dict] = Field(default_factory=list)


class Edge(Model):
    consumer: str
    prerequisite: str
    inseparable: bool = False
    source: Source


class Dependencies(Model):
    edges: list[Edge] = Field(default_factory=list)
    findings: list[str] = Field(default_factory=list)
    supplied: bool = False


class Citation(Model):
    id: str
    title: str
    url: str
    version: str
    retrieved: str
    passage: str
    owner: str


class Assumptions(Model):
    region: Literal["eastus"] = "eastus"
    currency: Literal["USD"] = "USD"
    monthly_hours: Decimal = Field(default=Decimal("730"), gt=0, le=744)
    headroom: Decimal = Field(default=Decimal("0.25"), ge=0, le=1)
    minimum_vcpu: int = Field(default=2, gt=0, le=64)
    minimum_memory_gib: Decimal = Field(default=Decimal("8"), gt=0, le=256)
    ahb_eligible: bool | None = None
    ahb_basis: str | None = None

    @classmethod
    def configured(cls):
        from migrateiq.settings import config
        defaults = config("assessment-defaults")
        return cls.model_validate({key: value for key, value in defaults.items() if key in cls.model_fields})


class Artifact(Model):
    assessment_id: str
    revision: int = Field(ge=1)
    format: Literal["docx", "xlsx"]
    sha256: str
    size: int = Field(gt=0)
    status: Literal["draft", "approved"]


class Revision(Model):
    assessment_id: str
    owner: str
    revision: int = Field(ge=1)
    created: str = Field(default_factory=now)
    inventory: Inventory
    dependencies: Dependencies
    assumptions: Assumptions = Field(default_factory=Assumptions)
    evidence: list[Citation] = Field(default_factory=list)
    profile: dict = Field(default_factory=dict)
    recommendations: list[dict] = Field(default_factory=list)
    risks: list[dict] = Field(default_factory=list)
    waves: dict = Field(default_factory=dict)
    sizing: list[dict] = Field(default_factory=list)
    costs: dict = Field(default_factory=dict)
    audit: list[dict] = Field(default_factory=list)
    overrides: dict = Field(default_factory=dict)
    limitations: list[str] = Field(default_factory=lambda: [
        "LOCAL DEVELOPMENT: not a Teams/Foundry assessment.",
        "Synthetic only. Provisional recommendations require architect review.",
        "Retail estimate; validate before commitment. No capacity or license entitlement assurance.",
        "Compute-only subtotals exclude SQL licenses, storage, network, backup, support and tax.",
    ])

    @model_validator(mode="after")
    def unique_workloads(self):
        ids = [w.id for w in self.inventory.workloads]
        if len(set(ids)) != len(ids):
            raise ValueError("Revision contains duplicate workload identifiers")
        return self
