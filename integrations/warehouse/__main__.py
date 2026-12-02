from __future__ import annotations

import argparse
from pathlib import Path

from integrations.warehouse.export import export
from integrations.warehouse.reports import report


def main() -> None:
    parser = argparse.ArgumentParser(description="Export and report on the CloudSentinel warehouse")
    parser.add_argument("command", choices=("export", "report"))
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--root", type=Path, default=Path("data/warehouse"))
    parser.add_argument("--full", action="store_true", help="Rebuild all Parquet partitions")
    args = parser.parse_args()
    if args.days < 1:
        parser.error("--days must be positive")
    manifest = export(args.root, full=args.full)
    print("Exported:", manifest["counts"])
    if args.command == "report":
        report(args.root, args.days)
        print("Report:", args.root / "reports" / "report.md")


if __name__ == "__main__":
    main()
