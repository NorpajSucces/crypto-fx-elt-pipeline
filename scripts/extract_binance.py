# Fetch and validate one daily Binance Spot candle for a UTC date.
import argparse
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from urllib.parse import urlencode

from http_json import fetch_json

KLINES_URL = "https://api.binance.com/api/v3/klines"
SYMBOLS = ("BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT")
OHLCV_FIELDS = ("open", "high", "low", "close", "volume")


def fetch_daily_candle(symbol: str, requested_date: date) -> dict[str, Decimal]:
    # Binance expects Unix milliseconds. End at the last millisecond of the UTC day.
    day_start = datetime.combine(requested_date, time.min, tzinfo=UTC)
    start_ms = int(day_start.timestamp()) * 1000
    end_ms = int((day_start + timedelta(days=1)).timestamp()) * 1000 - 1

    params = urlencode(
        {
            "symbol": symbol,
            "interval": "1d",
            "startTime": start_ms,
            "endTime": end_ms,
            "limit": 1,
        }
    )
    candles = fetch_json(f"{KLINES_URL}?{params}")

    if not isinstance(candles, list) or len(candles) != 1:
        raise ValueError(f"Expected one daily candle for {symbol} on {requested_date}")

    # The API identifies a candle by its opening time and uses a 12-value array.
    candle = candles[0]
    if not isinstance(candle, list) or len(candle) != 12:
        raise ValueError(f"Unexpected candle format for {symbol}")
    if candle[0] != start_ms or candle[6] != end_ms:
        raise ValueError(f"Candle timestamps do not match {requested_date} UTC")

    # Positions 1 through 5 hold OHLCV. Decimal preserves the API's numeric strings.
    return {
        field: Decimal(value)
        for field, value in zip(OHLCV_FIELDS, candle[1:6], strict=True)
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch one daily Binance Spot candle.")
    parser.add_argument("date", type=date.fromisoformat, help="UTC date in YYYY-MM-DD")
    parser.add_argument("--symbol", choices=SYMBOLS, default="BTCUSDT")
    args = parser.parse_args()

    candle = fetch_daily_candle(args.symbol, args.date)
    values = " ".join(f"{field}={value}" for field, value in candle.items())
    print(f"{args.date} {args.symbol} {values}")


if __name__ == "__main__":
    main()
