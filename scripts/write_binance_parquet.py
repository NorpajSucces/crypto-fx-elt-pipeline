# Collect all configured Binance candles for one day and write one Parquet file.
import argparse
from datetime import date
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from extract_binance import SYMBOLS, fetch_daily_candle

# Explicit date and decimal types keep the Parquet schema consistent across runs.
CANDLE_SCHEMA = pa.schema(
    [
        ("candle_date", pa.date32()),
        ("symbol", pa.string()),
        ("open", pa.decimal128(28, 12)),
        ("high", pa.decimal128(28, 12)),
        ("low", pa.decimal128(28, 12)),
        ("close", pa.decimal128(28, 12)),
        ("volume", pa.decimal128(28, 12)),
    ]
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Write daily Binance candles to Parquet.")
    parser.add_argument("date", type=date.fromisoformat, help="UTC date in YYYY-MM-DD")
    requested_date = parser.parse_args().date

    # Collect every candle before writing so a failed fetch cannot produce a partial file.
    rows = []
    for symbol in SYMBOLS:
        candle = fetch_daily_candle(symbol, requested_date)
        rows.append({"candle_date": requested_date, "symbol": symbol, **candle})

    table = pa.Table.from_pylist(rows, schema=CANDLE_SCHEMA)
    # Reuse the same filename within a date partition on every run.
    output_path = (
        Path("data/raw/binance")
        / f"year={requested_date.year:04d}"
        / f"month={requested_date.month:02d}"
        / f"day={requested_date.day:02d}"
        / "klines.parquet"
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, output_path)
    print(f"Wrote {table.num_rows} rows to {output_path}")


if __name__ == "__main__":
    main()
