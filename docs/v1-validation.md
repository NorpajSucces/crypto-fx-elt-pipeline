# V1 Validation

## Scope

Validate daily extraction and partitioned Parquet output before integrating S3
and Athena.

## Executed Checks

| Check | Observed result |
| --- | --- |
| Frankfurter extract for 2026-12-18 | Six ECB rates returned with USD as the base currency. |
| Frankfurter extract for 2026-12-19 | The extractor reported no new ECB observation. |
| Frankfurter Parquet for 2026-12-18 | The writer created `data/raw/frankfurter/year=2026/month=12/day=18/rates.parquet`. Reading its Parquet metadata returned six rows. |
| Frankfurter Parquet for 2026-12-19 | The writer reported no new ECB observation. PowerShell `Test-Path` returned `False` for the date's `rates.parquet`. |
| Binance extract for 2026-12-19 UTC | The Python extractor printed one OHLCV row for each of the five configured symbols. |
| Binance Parquet for 2026-12-19 UTC | The writer created `data/raw/binance/year=2026/month=12/day=19/klines.parquet`. Reading the saved file returned five rows with `BTCUSDT`, `ETHUSDT`, `SOLUSDT`, `BNBUSDT`, and `XRPUSDT` once each. |
| Local rerun for both existing partitions | After running both writers again, the validation script found one Parquet file per partition. The stored rows had six unique Frankfurter quotes and five unique Binance symbols, matching the expected keys. |
| S3 upload of both sample partitions | AWS CLI reported both uploads. Listing the `raw/` prefix showed the 1,345-byte Frankfurter `rates.parquet` under `year=2026/month=12/day=18/` and the 2,679-byte Binance `klines.parquet` under `year=2026/month=12/day=19/`. |
| Athena read of the Frankfurter partition | `CREATE EXTERNAL TABLE` and `ALTER TABLE ADD IF NOT EXISTS PARTITION` completed. The partition-filtered query on `raw.fx_rates_daily` returned six USD rates for `2026-12-18`, including `18421.000000000000` for IDR. Athena displayed 0.40 KB scanned. |
| Athena read of the Binance partition | Table creation and partition registration completed. The partition-filtered query on `raw.binance_klines_daily` returned five symbols for `2026-12-19`. The visible BTCUSDT open, high, and low values matched the local sample. Athena displayed 0.96 KB scanned. |
| Manual AWS rerun for the Binance partition | The project owner reported that the repeated upload, partition registration, and grouped row-count check succeeded. The exact rerun query output was not shared. |
| S3 access from Python | The project owner confirmed that the Boto3 `head_bucket` check using profile `crypto-fx-elt` reported `ap-southeast-2` and HTTP status `200`, as expected. |
| Binance upload through Python | `scripts/upload_parquet.py` uploaded the `2026-12-19` partition to its existing S3 key. The subsequent AWS CLI listing showed one current `klines.parquet` object with a size of 2,679 bytes. |
| Glue registration rerun through Python | `scripts/register_partition.py` reported `Already registered` for `raw.binance_klines_daily` on `2026-12-19`, with the expected Binance partition location in S3. |
| First run for the Binance partition on 2026-12-20 | Before the run, the local file, S3 object, and Glue partition were absent. The terminal shows a successful S3 upload and `Registered` at the expected partition location. Athena returned five Binance symbols with one row each and displayed 0.11 KB scanned. |
| Python rerun for the Binance partition on 2026-12-20 | The writer reported five rows, the uploader reused the same S3 key, and the Glue registrar reported `Already registered` at the same location. |
| Athena read after the Binance rerun on 2026-12-20 | With query result reuse disabled, Athena returned the same five symbols with `row_count = 1` each and displayed 0.11 KB scanned. This confirms no duplicate rows were introduced for the tested partition. |
| One-command Binance run on 2026-12-21 | `run_binance_daily.py` reported writing five rows, uploading the Parquet object, registering the new Glue partition, and completing the run. |
| One-command Frankfurter run on 2026-12-21 | After the writer fix, the project owner reported six rows written, followed by successful upload, registration, and completion. |
| One-command Frankfurter run on 2026-12-20 | The PowerShell screenshot shows `Skipped Frankfurter for 2026-12-20: no new ECB observation`. |
| Athena reconciliation for both sources on 2026-12-21 | The partition-filtered query returned five Binance rows with five unique symbols and six Frankfurter rows with six unique quotes. Athena displayed 0.21 KB scanned with result reuse disabled. |
| Offline API retry checks | A mocked HTTP 503 recovered on the second Binance request. Two mocked timeouts recovered on the third Frankfurter request, preserving decimal rates. HTTP 404 and 429 stopped on the first attempt, and repeated HTTP 503 stopped after three attempts. Retry delays were one and two seconds when both retries were used. |
| Live extractor checks with the shared HTTP client | The PowerShell output shows one Binance `BTCUSDT` candle for `2026-12-19` and six ECB rates for `2026-12-18`, matching the profiling samples. |

## Current Limitations

- Transient API failures were simulated locally in the retry checks.
