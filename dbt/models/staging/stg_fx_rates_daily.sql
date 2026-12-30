{{ config(materialized='view') }}

-- Preserve the ECB observation date and label the currencies explicitly.
select
    rate_date,
    base as base_currency,
    quote as quote_currency,
    rate as fx_rate
from {{ source('raw', 'fx_rates_daily') }}