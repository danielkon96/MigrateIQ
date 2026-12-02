import argparse
from pathlib import Path

from migrateiq.demo import run_demo


def main():
    parser = argparse.ArgumentParser(description="Generate the MigrateIQ assessment walkthrough for recording")
    parser.add_argument("--output", type=Path, default=Path("artifacts") / "showcase")
    args = parser.parse_args()
    print("MigrateIQ migration assessment")
    summary = run_demo(args.output, showcase=True)
    print(f"Assessed {summary['vm_count']} VMs; reconciled {summary['rows_disposed']} source records.")
    print("ERP protected group moved from wave 1 to wave 3; dependent VM moved from wave 2 to wave 4.")
    print("Word business case and Excel wave plan generated for the approved revision.")
    print(f"Walkthrough: {Path(summary['output_directory']) / 'demo.html'}")


if __name__ == "__main__":
    main()
