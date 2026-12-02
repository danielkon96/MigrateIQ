import argparse
import csv
import io
from pathlib import Path

from migrateiq.intake import PROFILES


def inventory_bytes(count: int = 300, kind: str = "rvtools", missing: bool = False,
                    name_prefix: str = "synthetic-mfg") -> bytes:
    mapping = PROFILES[kind]
    fields = list(dict.fromkeys(mapping.values()))
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=fields)
    writer.writeheader()
    for i in range(1, count + 1):
        values = {
            "id": f"vm-{i:03}", "name": f"{name_prefix}-{i:03}", "vcpu": 8 if i % 3 else 16,
            "memory_gib": 32 if i % 3 else 64, "storage_gib": 128,
            "os": "Windows Server 2012 R2" if i == 1 else ("Ubuntu 22.04" if i % 2 else "Windows Server 2022"),
            "application": "ERP" if i <= 3 else ("SQL" if i % 10 == 0 else "Manufacturing"),
            "sql_version": "SQL Server 2014" if i == 10 else "",
            "cpu_percent": "" if missing or i == count else (5 if i == 4 else 35),
            "memory_percent": "" if missing or i == count else (10 if i == 4 else 50),
            "synthetic": "true",
        }
        row = {mapping[key]: value for key, value in values.items()}
        if kind == "rvtools":
            row["VM"] = values["id"]
        writer.writerow(row)
    return out.getvalue().encode("utf-8")


def dependency_bytes() -> bytes:
    return (b"consumer,prerequisite,inseparable\n"
            b"vm-001,vm-002,true\nvm-002,vm-003,true\nvm-003,vm-001,true\n"
            b"vm-005,vm-001,false\n")


def malformed_bytes() -> bytes:
    rows = list(csv.reader(io.StringIO(inventory_bytes().decode())))
    invalid = rows[1].copy()
    invalid[0], invalid[1] = "vm-malformed", "-1"
    rows.append(invalid)
    out = io.StringIO(newline="")
    csv.writer(out).writerows(rows)
    return out.getvalue().encode()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("data") / "generated")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for kind in PROFILES:
        (args.output / f"{kind}.csv").write_bytes(inventory_bytes(kind=kind))
    (args.output / "missing-measurements.csv").write_bytes(inventory_bytes(missing=True))
    (args.output / "malformed.csv").write_bytes(malformed_bytes())
    (args.output / "dependencies.csv").write_bytes(dependency_bytes())
    print(f"Generated synthetic-only fixture v1 in {args.output}")


if __name__ == "__main__":
    main()
