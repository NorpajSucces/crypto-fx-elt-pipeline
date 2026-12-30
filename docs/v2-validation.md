# V2 Validation

## Scope

Validate the dbt connection to Athena, source declarations, staging models,
FX forward-fill, and downstream analytics.

## Executed Checks

| Check | Observed result |
| --- | --- |
| dbt installation | The terminal output reports dbt Core `1.12.8` and Athena adapter `1.11.3`. |
| dbt connection and project checks | The project owner reports `All checks passed!` from `dbt debug` after setting up the `staging` database and local profile. |
| Binance staging model and candle key test | The project owner reports `PASS=2` and `ERROR=0` after building `stg_binance_klines_daily` and its dependent key test in Athena. |
| Frankfurter staging model and rate test | The project owner reports `PASS=2` and `ERROR=0` after building `stg_fx_rates_daily` and its dependent rate test in Athena. |
| USD/IDR forward-fill | The project owner reports `PASS=1` and `ERROR=0` for the intermediate view after casting the generated calendar to `DATE`. The project owner also confirmed the Athena result matched the expected weekend forward-fill. |
| Daily crypto mart price reconciliation | The project owner reports `PASS=1` and `ERROR=0` for `fct_crypto_daily`. In Athena, the `BTCUSDT` close on `2026-12-19` converted to IDR 867,199,153.86 using the 2026-12-18 FX observation, matching the expected calculation. |
| IDR daily return view | The project owner reports `PASS=1` and `ERROR=0` for `fct_crypto_daily_returns` and confirms the Athena results matched the expected first-candle null and calendar-day comparisons. |
| Rolling metrics with incomplete history | The project owner reports `PASS=1` and `ERROR=0` for `fct_crypto_daily_metrics` and confirms Athena matched the expected coverage counts and null metrics for the three-day BTCUSDT sample. |
| Historical load | The project owner reports `Backfill completed` for the Binance window ending on `2026-12-21` and the supporting Frankfurter history. |
| Rolling metrics with complete history | The project owner verified in Athena that `BTCUSDT` on `2026-12-21` had 7 close observations for the 7-day average, 30 for the 30-day average, and 30 daily returns for volatility. Both moving averages and volatility were populated. |

## Pending Checks

- Run a dbt singular test for the USD/IDR forward-fill rule.
