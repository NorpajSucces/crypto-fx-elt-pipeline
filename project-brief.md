# Project Brief — Crypto & FX Modern Cloud ELT Pipeline

## Project Goal
Build a cost-conscious cloud ELT pipeline on Amazon Web Services (AWS)
that ingests daily cryptocurrency OHLCV market data and ECB foreign exchange
rates, transforms them into IDR-denominated analytics tables using dbt, and
orchestrates daily runs and historical backfills using local Apache Airflow.

## Target User
A fintech data analyst or portfolio tracker who needs consistent daily crypto
prices in IDR, daily returns, moving averages, and rolling volatility metrics
without weekend foreign-exchange gaps.

## Problem
The selected Binance markets trade 24/7 and are quoted in USDT, whereas
official ECB exchange rates (Frankfurter API) are published only on business
days and omit weekends and ECB holidays. Raw API responses must be extracted
by date, written idempotently to partitioned object storage, and made queryable
through a data catalog. The analytics layer needs a daily FX rate, including
dates when the source publishes no rate.

## Data Sources
- **Frankfurter API** (`https://api.frankfurter.dev`): daily ECB foreign
  exchange rates (`USD` base to `IDR`, `EUR`, `SGD`, `JPY`, `GBP`, `AUD`);
  no rates published on weekends or ECB holidays.
- **Binance Public Klines API** (`https://api.binance.com/api/v3/klines`):
  daily (`1d`, UTC) 24/7 OHLCV candlestick data for `BTCUSDT`, `ETHUSDT`,
  `SOLUSDT`, `BNBUSDT`, and `XRPUSDT`.

## Expected Output
- Hive-partitioned Parquet in Amazon S3 under
  `raw/<source>/year=YYYY/month=MM/day=DD/`.
- Athena external tables backed by S3, with schemas and partitions in the
  AWS Glue Data Catalog (`raw.binance_klines_daily`, `raw.fx_rates_daily`).
- dbt-managed `staging`, `intermediate`, and `marts` layers queried through
  Athena. The models cover FX forward-fill, IDR price conversion, daily return
  percentage, 7-day and 30-day moving averages, and rolling volatility. Include
  dbt tests and lineage documentation.
- Automated daily scheduling and 30–60 day historical backfill via Apache
  Airflow (`LocalExecutor` in local Docker), GitHub Actions CI (`ruff` +
  offline unit tests), and a Data Studio dashboard (formerly Looker Studio)
  built from a CSV snapshot of the Athena mart data.

## Roadmap & Scope
- **Stage 0 (Foundation).** Confirm the AWS account plan and credit status.
  Set up a $5 monthly alert in AWS Budgets, a private S3 bucket, a Glue `raw`
  database, an Athena workgroup, and local access through a named AWS CLI
  profile. Keep credentials outside the Git repository. Use `uv` and Python
  3.13 for the project environment.
- **V1 (Extract & Load).** Date-parameterized API extractors with retry and
  schema validation. Write Parquet to a stable S3 object key per source and
  date, register available partitions in Glue, and verify that Athena returns
  no duplicate rows after a rerun.
- **V2 (Transform & Test).** Use dbt Core with `dbt-athena` to build staging,
  intermediate, and mart models. Forward-fill missing daily FX rates in SQL,
  validate the analytics with `dbt test`, and document model lineage.
- **V3 (Orchestration, CI & BI).** Run Apache Airflow in local Docker with
  `LocalExecutor`, daily scheduling, retries, and a 30–60 day backfill. Pass
  each scheduled run's logical date (`ds`) as the UTC partition date. Add
  GitHub Actions CI and a Data Studio dashboard using an Athena mart export.

## Completion Criteria
- AWS resources are provisioned in `ap-southeast-2` with scoped pipeline
  access, an active budget alert, and all credentials stored outside Git.
- Daily extractors produce schema-validated S3 partitions. Reprocessing the
  same date leaves one current data object per source partition and preserves
  Athena row counts and key uniqueness.
- dbt models and data quality tests pass, including verified weekend FX
  forward-filling and metric reconciliation.
- Airflow DAG runs daily schedules and completes a 30–60 day backfill cleanly.
- GitHub Actions CI passes (`ruff` + offline unit tests) and the dashboard
  visualizes exported mart data.

## Initial Design Decisions
- **Region and storage layout.** Use the project's assigned AWS Region,
  `ap-southeast-2` (Sydney), for S3, Glue, and Athena. Use separate S3 prefixes
  for raw data, dbt data, and Athena query results.
- **Cost controls.** Use on-demand Athena SQL, monitor credits and usage in
  Billing, and configure a per-query scan limit in the Athena workgroup. The
  $5 AWS Budgets threshold sends a notification. The dashboard uses an export
  so it can be demonstrated without an AWS BI subscription.
- **Date and timezone standard.** Standardize daily partitions and market
  candles to `UTC` (`YYYY-MM-DD`).
- **Missing FX dates.** Preserve source gaps in S3 and the raw Athena tables.
  Carry the latest available rate forward in the dbt `intermediate` layer.
- **Local authentication.** Use temporary AWS credentials through a named CLI
  profile. Keep only configuration values such as the profile name, Region,
  and resource names in `.env`.
- **Host sizing constraint.** Local Docker Airflow runs with `LocalExecutor`
  and conservative memory limits tuned for an 8 GB RAM Windows host.

## References

- [Athena integration with AWS Glue Data Catalog](https://docs.aws.amazon.com/athena/latest/ug/athena-aws-service-integrations.html)
- [Athena workgroup data usage controls](https://docs.aws.amazon.com/athena/latest/ug/workgroups-setting-control-limits-cloudwatch.html)
- [dbt adapter for Athena](https://docs.getdbt.com/docs/local/connect-data-platform/athena-setup)
- [CSV upload in Data Studio](https://docs.cloud.google.com/data-studio/upload-csv-files)
