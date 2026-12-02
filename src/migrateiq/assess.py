import argparse
from pathlib import Path
from time import monotonic

from dotenv import load_dotenv

from migrateiq import runtime as rt
from migrateiq.security import Principal


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Assess a CSV inventory using the mode set in .env")
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--profile", choices=("rvtools", "azure-migrate"), default="rvtools")
    parser.add_argument("--dependencies", type=Path)
    parser.add_argument("--output", type=Path, default=Path("artifacts") / "assessments")
    args = parser.parse_args()
    try:
        runtime = rt.build()
    except rt.ConfigError as exc:
        raise SystemExit(f"Configuration problem: {exc}\nRun: python -m migrateiq.preflight")
    api = runtime.api()
    actor = Principal("operator", {"architect"})
    print(f"Mode: {runtime.mode}")
    raw = args.inventory.read_bytes()
    dependencies = args.dependencies.read_bytes() if args.dependencies else None
    started = monotonic()
    aid = api.start(actor, raw, args.profile, dependencies, f"cli-{args.inventory.name}-{len(raw)}",
                    filename=args.inventory.name)
    revision = api.run(actor, aid)
    directory = args.output / aid
    directory.mkdir(parents=True, exist_ok=True)
    for kind in ("docx", "xlsx"):
        (directory / f"assessment-draft-r{revision.revision}.{kind}").write_bytes(
            api.download(actor, aid, revision.revision, kind, final=False))
    print(f"Assessed {revision.profile['accepted']} VMs in {monotonic() - started:.1f}s; draft reports: {directory}")
    print("Review and approve through the API server before sharing.")


if __name__ == "__main__":
    main()
