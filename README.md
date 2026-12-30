# Crypto & FX Modern Cloud ELT Pipeline

A cloud ELT project for daily cryptocurrency candles from Binance and foreign
exchange rates from Frankfurter. The planned pipeline writes partitioned Parquet
to Amazon S3, catalogs the data in AWS Glue, and builds IDR analytics with
Amazon Athena and dbt. Apache Airflow will run locally in Docker.

The project is in **Stage 0 (Foundation)**. AWS Console access is confirmed for
the new AWS experience. The project Region is `ap-southeast-2` (Sydney).

## Documentation

- [Project brief](project-brief.md)
- [Stage 0 validation](docs/v0-validation.md)
