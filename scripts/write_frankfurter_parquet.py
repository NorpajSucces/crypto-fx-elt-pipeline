# Write one Frankfurter Parquet partition when the ECB has rates for the date.
import argparse
from datetime import date
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from extract_frankfurter import fetch_usd_rates

# Store the observation date and exact decimal rate with explicit Parquet types.
RATE_SCHEMA = pa.schema(
    [
        ("rate_date", pa.date32()),
        ("base", pa.string()),
        ("quote", pa.string()),
        ("rate", pa.decimal128(24, 12)),
    ]
)


def write_daily_rates(requested_date: date, data_dir: Path) -> bool:
    # A date without rates exits before creating a directory or file.
    rates = fetch_usd_rates(requested_date)
    if not rates:
        return False

    rows = [
        {"rate_date": requested_date, "base": "USD", "quote": quote, "rate": rate}
        for quote, rate in rates.items()
    ]
    table = pa.Table.from_pylist(rows, schema=RATE_SCHEMA)

    # The Hive-style date path matches the prefix used by S3 and Glue.
    output_path = (
        data_dir / "raw" / "frankfurter"
        / f"year={requested_date.year:04d}"
        / f"month={requested_date.month:02d}"
        / f"day={requested_date.day:02d}"
        / "rates.parquet"
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, output_path)
    print(f"Wrote {table.num_rows} rows to {output_path}")
    return True

def main() -> None:
    parser = argparse.ArgumentParser(description="Write daily ECB rates to Parquet.")
    parser.add_argument("date", type=date.fromisoformat, help="Date in YYYY-MM-DD format")
    requested_date = parser.parse_args().date

    if not write_daily_rates(requested_date, Path("data")):
        print(f"{requested_date} No new ECB observation")

if __name__ == "__main__":
    main()
