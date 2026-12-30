# Upload one local Parquet file to its corresponding S3 partition.
import argparse
from datetime import date
from pathlib import Path

import boto3

PARQUET_FILENAMES = {
    "binance": "klines.parquet",
    "frankfurter": "rates.parquet",
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Upload one daily Parquet file to S3.")
    parser.add_argument("source", choices=PARQUET_FILENAMES)
    parser.add_argument("date", type=date.fromisoformat, help="Date in YYYY-MM-DD format")
    parser.add_argument("--bucket", required=True)
    parser.add_argument("--profile", required=True)
    args = parser.parse_args()

    # The S3 key mirrors the local path below the data directory.
    day = args.date
    key = (
        f"raw/{args.source}/year={day.year:04d}/month={day.month:02d}/"
        f"day={day.day:02d}/{PARQUET_FILENAMES[args.source]}"
    )
    local_path = Path("data") / key

    if not local_path.is_file():
        parser.error(f"Local Parquet file not found: {local_path}")

    # Use the named AWS profile to upload to a stable key for the source and date.
    session = boto3.Session(profile_name=args.profile)
    s3 = session.client("s3")
    s3.upload_file(str(local_path), args.bucket, key)
    print(f"Uploaded {local_path} to s3://{args.bucket}/{key}")


if __name__ == "__main__":
    main()
