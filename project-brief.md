# Project Brief — Crypto & FX Modern Cloud ELT Pipeline

## Project Goal
Build a cost-conscious modern Cloud ELT pipeline on Google Cloud Platform (GCP)
that ingests daily cryptocurrency OHLCV market data and ECB foreign exchange
rates, transforms them into IDR-denominated analytics tables using dbt, and
orchestrates daily runs and historical backfills using local Apache Airflow.

## Target User
A fintech data analyst or portfolio tracker who needs consistent daily crypto
prices in IDR, daily returns, moving averages, and rolling volatility metrics
without weekend foreign-exchange gaps.

## Problem
Cryptocurrency markets trade 24/7 (quoted in USDT/USD on Binance), whereas
official ECB exchange rates (Frankfurter API) are published only on business
days and omit weekends and ECB holidays. Raw API responses must be extracted
reliably by date, stored in partitioned cloud lake storage, loaded idempotently
into a cloud data warehouse, and transformed with deterministic weekend FX
forward-filling before supporting reliable IDR analytics.

## Data Sources
- **Frankfurter API** (`https://api.frankfurter.dev`): daily ECB foreign
  exchange rates (`USD` base to `IDR`, `EUR`, `SGD`, `JPY`, `GBP`, `AUD`);
  no rates published on weekends or ECB holidays.
- **Binance Public Klines API** (`https://api.binance.com/api/v3/klines`):
  daily (`1d`, UTC) 24/7 OHLCV candlestick data for `BTCUSDT`, `ETHUSDT`,
  `SOLUSDT`, `BNBUSDT`, and `XRPUSDT`.

## Expected Output
- Hive-partitioned Parquet files in Google Cloud Storage
  (`year=YYYY/month=MM/day=DD/`).
- Idempotent date-partitioned raw tables in BigQuery
  (`raw.binance_klines_daily`, `raw.fx_rates_daily`).
- dbt-managed analytics layers in BigQuery (`staging` -> `intermediate` with
  weekend FX forward-fill -> `marts` with IDR price conversion, daily return %,
  7d/30d moving averages, and rolling volatility), covered by `dbt test` and
  lineage documentation.
- Automated daily scheduling and 30–60 day historical backfill via Apache
  Airflow (`LocalExecutor` in local Docker), GitHub Actions CI (`ruff` +
  offline unit tests), and a Looker Studio dashboard.

## Roadmap & Scope
- **Stage 0 (Foundation):** Dedicated GCP project, $5 budget alert, GCS bucket,
  BigQuery raw dataset, least-privilege Service Account, strict `.gitignore`,
  and `uv` Python 3.13 repository setup.
- **V1 (Extract & Load):** Date-parameterized API extractors with retry and
  schema validation -> partitioned Parquet in GCS -> idempotent per-date load
  into BigQuery.
- **V2 (Transform & Test):** `dbt-core` (`dbt-bigquery`) staging, intermediate
  (SQL forward-fill for weekend FX rates), and mart models + `dbt test` +
  lineage graph.
- **V3 (Orchestration, CI & BI):** Local Docker Apache Airflow
  (`LocalExecutor`) using `logical_date` (`ds`), 30–60 day backfill, GitHub
  Actions CI, and Looker Studio dashboard.

## Completion Criteria
- GCP infrastructure is provisioned with least-privilege IAM, active budget
  alert, and zero credentials committed to Git.
- Daily extractors produce schema-validated Parquet partitions in GCS and load
  idempotently into BigQuery (rerunning any date creates zero duplicates).
- dbt models and data quality tests pass, including verified weekend FX
  forward-filling and metric reconciliation.
- Airflow DAG runs daily schedules and completes a 30–60 day backfill cleanly.
- GitHub Actions CI passes (`ruff` + offline unit tests) and Looker Studio
  visualizes the mart tables.

## Confirmed Initial Decisions
- **Cost guardrails:** Stay strictly within GCP Free Trial / Free Tier limits
  using GCS, BigQuery, Looker Studio, and local Docker Airflow; do not use
  Cloud Composer or always-on managed VMs.
- **Date & timezone standard:** Standardize all daily partitions and market
  candles to `UTC` (`YYYY-MM-DD`).
- **Weekend FX handling:** Preserve source gaps in GCS and BigQuery `raw`;
  apply forward-fill deterministically in the dbt `intermediate` layer.
- **Secret management:** Store the local GCP Service Account JSON key inside
  `secrets/` (gitignored) and load runtime settings via `.env`.
- **Host sizing constraint:** Local Docker Airflow runs with `LocalExecutor`
  and conservative memory limits tuned for an 8 GB RAM Windows host.
