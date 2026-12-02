import csv
import hashlib
import io
from decimal import Decimal, InvalidOperation

from pydantic import ValidationError

from migrateiq.models import Dependencies, Disposition, Edge, Inventory, Source, Workload
from migrateiq.settings import config

PROFILES = {
    "rvtools": {"id": "VM", "name": "VM", "vcpu": "CPUs", "memory_gib": "Memory GiB",
                "storage_gib": "Provisioned GiB", "os": "OS", "application": "Application",
                "sql_version": "SQL Version", "cpu_percent": "CPU Avg %",
                "memory_percent": "Memory Avg %", "synthetic": "Synthetic"},
    "azure-migrate": {"id": "Machine ID", "name": "Machine name", "vcpu": "Cores",
                      "memory_gib": "Memory GiB", "storage_gib": "Disk GiB", "os": "Operating system",
                      "application": "Application", "sql_version": "SQL Version",
                      "cpu_percent": "CPU Avg %", "memory_percent": "Memory Avg %", "synthetic": "Synthetic"},
}
REQUIRED = {"id", "name", "vcpu", "memory_gib", "storage_gib", "os", "synthetic"}


def read_csv(data: bytes) -> tuple[list[str], list[dict[str, str]]]:
    limits = config("assessment-defaults")
    if len(data) > limits["max_file_bytes"]:
        raise ValueError("File exceeds 1 MiB; split/correct the synthetic input")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("Only UTF-8 CSV is supported") from exc
    if "\x00" in text:
        raise ValueError("Binary/NUL content is not CSV")
    try:
        reader = csv.DictReader(io.StringIO(text), strict=True)
        fields = reader.fieldnames or []
        if not fields or len(set(fields)) != len(fields):
            raise ValueError("Missing or duplicate CSV headers")
        rows = list(reader)
    except csv.Error as exc:
        raise ValueError(f"Malformed CSV: {exc}") from exc
    if len(rows) > limits["max_rows"]:
        raise ValueError("File exceeds configured 1000-row limit")
    if not rows:
        raise ValueError("CSV has no data rows")
    return fields, rows


def parse_inventory(data: bytes, kind: str, filename: str) -> Inventory:
    if kind not in PROFILES:
        raise ValueError(f"Unsupported profile {kind}; use rvtools or azure-migrate")
    fields, rows = read_csv(data)
    mapping = PROFILES[kind]
    missing = {mapping[key] for key in REQUIRED} - set(fields)
    if missing:
        raise ValueError("Required columns missing: " + ", ".join(sorted(missing)))
    if any((row.get(mapping["synthetic"]) or "").lower() != "true" for row in rows):
        raise ValueError("Synthetic-only sandbox: every row must attest Synthetic=true")
    digest = hashlib.sha256(data).hexdigest()
    result = Inventory(profile=kind, file_sha256=digest, workloads=[], dispositions=[])
    seen: set[str] = set()
    for number, row in enumerate(rows, 2):
        result.source_rows.append({"record": number, "values": {str(k): v for k, v in row.items()}})
        try:
            if None in row or any(value is None for value in row.values()):
                raise ValueError("Row has too many/few fields")
            values: dict = {key: (row.get(column) or "").strip() for key, column in mapping.items()}
            if any(not values[key] for key in REQUIRED):
                raise ValueError("Required field is empty")
            if any(not text.isascii() for text in values.values()):
                raise ValueError("English-only interchange profile requires ASCII labels")
            values["synthetic"] = True
            for key in ("cpu_percent", "memory_percent", "sql_version"):
                values[key] = values[key] or None
            values["application"] = values["application"] or "unknown"
            for key in ("memory_gib", "storage_gib", "cpu_percent", "memory_percent"):
                if values[key] is not None:
                    values[key] = Decimal(values[key])
            values["vcpu"] = int(values["vcpu"])
            values["source"] = Source(file=filename, sha256=digest, row=number)
            workload = Workload.model_validate(values)
            if workload.id.casefold() in seen:
                result.dispositions.append(Disposition(
                    row=number, status="duplicate", record_id=workload.id,
                    message="Ambiguous duplicate identifier; first valid row retained; correct input"))
                continue
            seen.add(workload.id.casefold())
            result.workloads.append(workload)
            result.dispositions.append(Disposition(
                row=number, status="accepted", record_id=workload.id, message="Accepted; GiB units"))
        except (ValueError, InvalidOperation, ValidationError) as exc:
            result.dispositions.append(Disposition(row=number, status="rejected", message=str(exc)))
    if any(w.cpu_percent is None or w.memory_percent is None for w in result.workloads):
        result.findings.append("Missing measurements: affected targets are allocation-only, not measured savings")
    if any(w.application == "unknown" for w in result.workloads):
        result.findings.append("Application ownership unknown for some records; VM-level workload model")
    return result


def parse_dependencies(data: bytes | None, ids: set[str]) -> Dependencies:
    if data is None:
        return Dependencies(findings=["No map: dependency completeness unknown; waves provisional"])
    fields, rows = read_csv(data)
    if not {"consumer", "prerequisite", "inseparable"} <= set(fields):
        raise ValueError("Dependency CSV requires consumer,prerequisite,inseparable")
    result = Dependencies(supplied=True)
    for number, row in enumerate(rows, 2):
        if None in row or any(value is None for value in row.values()):
            raise ValueError(f"Dependency row {number}: incorrect field count")
        flag = row["inseparable"].lower()
        if flag not in ("true", "false"):
            raise ValueError(f"Dependency row {number}: inseparable must be true/false")
        edge = Edge(consumer=row["consumer"], prerequisite=row["prerequisite"],
                    inseparable=flag == "true",
                    source=Source(file="dependencies.csv", sha256=hashlib.sha256(data).hexdigest(), row=number))
        result.edges.append(edge)
        missing = {edge.consumer, edge.prerequisite} - ids
        if missing:
            result.findings.append(f"Row {number}: unresolved references {', '.join(sorted(missing))}")
    return result
