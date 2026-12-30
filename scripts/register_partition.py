# Register an existing S3 partition in the Glue Data Catalog.
import argparse
from datetime import date

import boto3

from upload_parquet import PARQUET_FILENAMES

TABLE_NAMES = {
    "binance": "binance_klines_daily",
    "frankfurter": "fx_rates_daily",
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Register one daily partition in Glue.")
    parser.add_argument("source", choices=TABLE_NAMES)
    parser.add_argument("date", type=date.fromisoformat, help="Date in YYYY-MM-DD format")
    parser.add_argument("--bucket", required=True)
    parser.add_argument("--profile", required=True)
    args = parser.parse_args()

    # Glue expects partition values in the table's declared year, month, day order.
    day = args.date
    values = [f"{day.year:04d}", f"{day.month:02d}", f"{day.day:02d}"]
    year, month, day_of_month = values
    prefix = f"raw/{args.source}/year={year}/month={month}/day={day_of_month}/"
    key = f"{prefix}{PARQUET_FILENAMES[args.source]}"
    location = f"s3://{args.bucket}/{prefix}"
    table_name = TABLE_NAMES[args.source]

    session = boto3.Session(profile_name=args.profile)
    # Check that the Parquet object exists before adding its prefix to the catalog.
    session.client("s3").head_object(Bucket=args.bucket, Key=key)

    glue = session.client("glue")
    table = glue.get_table(DatabaseName="raw", Name=table_name)["Table"]
    partition_keys = [item["Name"] for item in table["PartitionKeys"]]
    if partition_keys != ["year", "month", "day"]:
        raise ValueError(f"Unexpected partition keys for raw.{table_name}: {partition_keys}")

    # Inherit the table's schema and file format, then point to this date's prefix.
    storage = {**table["StorageDescriptor"], "Location": location}
    try:
        glue.create_partition(
            DatabaseName="raw",
            TableName=table_name,
            PartitionInput={"Values": values, "StorageDescriptor": storage},
        )
    except glue.exceptions.AlreadyExistsException:
        # An existing partition is a successful rerun only if the location matches.
        existing = glue.get_partition(
            DatabaseName="raw",
            TableName=table_name,
            PartitionValues=values,
        )["Partition"]
        existing_location = existing["StorageDescriptor"]["Location"]
        if existing_location.rstrip("/") != location.rstrip("/"):
            raise ValueError(f"Existing partition points to {existing_location}") from None

        print(f"Already registered raw.{table_name} {day}: {location}")
    else:
        print(f"Registered raw.{table_name} {day}: {location}")


if __name__ == "__main__":
    main()
