# Binance Spot API Profiling

## Scope

Inspect one daily `BTCUSDT` candle from the public Spot `/api/v3/klines`
endpoint and check coverage for all five configured symbols on Saturday,
2026-12-19 UTC.

## Verified Findings

The PowerShell request returned one candle represented as a 12-element array.
Converting its opening and closing Unix timestamps from milliseconds gives
`2026-12-19T00:00:00.000Z` and `2026-12-19T23:59:59.999Z`.

| Array index | Field | Observed value |
| ---: | --- | ---: |
| 0 | Open time (ms) | 1797638400000 |
| 1 | Open (USDT) | 45741.62000000 |
| 2 | High (USDT) | 47478.00000000 |
| 3 | Low (USDT) | 45712.16000000 |
| 4 | Close (USDT) | 47076.66000000 |
| 5 | Volume (BTC) | 17216.69144000 |
| 6 | Close time (ms) | 1797724799999 |

The response uses integer timestamps and decimal strings for prices and volume.
Binance documents the array positions in the [Spot API reference](https://developers.binance.com/en/docs/catalog/core-trading-spot-trading/api/rest-api/market#klinecandlestick-data).

## Proposed Extraction Rule

Use the candle's opening timestamp in UTC to validate the requested partition.
Parse decimal strings without passing through binary floating point. Use
`(symbol, open_time)` as the logical row key in the daily-candle dataset.

## Symbol Coverage

The PowerShell requests returned one candle each for `BTCUSDT`, `ETHUSDT`,
`SOLUSDT`, `BNBUSDT`, and `XRPUSDT`. All five opened at `1797638400000` and
closed at `1797724799999`, covering the same UTC day.

## Extractor Verification

Running `scripts/extract_binance.py` through `uv run` for `BTCUSDT` on
`2026-12-19` printed one row. The five named OHLCV values matched the raw
response in the table above.

Running the same extractor for `ETHUSDT`, `SOLUSDT`, `BNBUSDT`, and `XRPUSDT`
on the same date printed one OHLCV row per symbol without errors.

## Current Limitations

API coverage and the Python extractor were verified for five symbols on one
UTC date.
