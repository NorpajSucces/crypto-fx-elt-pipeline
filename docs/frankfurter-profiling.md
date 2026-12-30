# Frankfurter API Profiling

## Scope

Inspect the Frankfurter v2 ECB single-pair and multi-currency endpoints on a
weekday and the following Saturday. Use the responses to define how the raw
extractor assigns observations to daily partitions.

## Verified Findings

| Requested date | Response date | Base | Quote | Rate |
| --- | --- | --- | --- | --- |
| 2026-12-18 (Friday) | 2026-12-18 | USD | IDR | 18421 |
| 2026-12-19 (Saturday) | 2026-12-18 | USD | IDR | 18421 |

Evidence comes from two PowerShell `Invoke-RestMethod` calls to
`/v2/providers/ecb/rate/usd/idr` with the `date` parameter. The Saturday
request returned the Friday observation.

The `/v2/providers/ecb/rates` endpoint was queried with base `USD`, quotes
`IDR,EUR,SGD,JPY,GBP,AUD`, and the range `2026-12-18` through `2026-12-19`.
The PowerShell output showed six rows, all dated Friday `2026-12-18`.

| Quote | Rate |
| --- | ---: |
| AUD | 1.546 |
| EUR | 0.93423 |
| GBP | 0.78146 |
| IDR | 18421 |
| JPY | 161.5 |
| SGD | 1.3017 |

## Proposed Extraction Rule

Write an observation to a daily raw partition only when its response date
matches the requested date. Treat a response dated before the requested date
as a missing observation for that partition. Apply forward-fill in the dbt
intermediate layer.

For range requests, group observations by the returned date and keep dates
within the requested range. The two-day sample contained no Saturday row.

## Extractor Verification

The local `scripts/extract_frankfurter.py` command returned six USD-based ECB
rates for `2026-12-18`, matching the rates in the table above. On `2026-12-19`,
the same command reported `No new ECB observation`. Both checks were run
through `uv run`.

## Current Limitations

- Coverage and date behavior were checked for one weekday-to-weekend window.
