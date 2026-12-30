# Run extraction, Parquet writing, S3 upload, and Glue registration for one source and date.
import argparse
import subprocess
import sys
from datetime import date
from pathlib import Path

from write_frankfurter_parquet import write_daily_rates


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one daily source pipeline.")
    parser.add_argument("source", choices=("binance", "frankfurter"))
    parser.add_argument("date", type=date.fromisoformat, help="Date in YYYY-MM-DD format")
    parser.add_argument("--bucket", required=True)
    parser.add_argument("--profile", required=True)
    args = parser.parse_args()

    # Resolve child scripts and local data relative to the repository.
    script_dir = Path(__file__).resolve().parent
    project_dir = script_dir.parent
    requested_date = args.date.isoformat()
    aws_args = ["--bucket", args.bucket, "--profile", args.profile]

    # Frankfurter's writer return value determines whether there is a file to upload.
    steps = []
    if args.source == "binance":
        steps.append(("write_binance_parquet.py", [requested_date]))
    elif not write_daily_rates(args.date, project_dir / "data"):
        print(f"Skipped Frankfurter for {requested_date}: no new ECB observation")
        return

    steps.extend(
        [
            ("upload_parquet.py", [args.source, requested_date, *aws_args]),
            ("register_partition.py", [args.source, requested_date, *aws_args]),
        ]
    )
    # Use the current Python environment and stop on the first failed step.
    for script_name, script_args in steps:
        subprocess.run(
            [sys.executable, str(script_dir / script_name), *script_args],
            cwd=project_dir,
            check=True,
        )

    print(f"Completed {args.source} pipeline for {requested_date}")


if __name__ == "__main__":
    main()
