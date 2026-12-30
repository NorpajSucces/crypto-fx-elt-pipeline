{{ config(materialized='view') }}

-- Make the units explicit while preserving one candle per date and symbol.
select
    candle_date,
    symbol,
    "open" as open_price_usdt,
    "high" as high_price_usdt,
    "low" as low_price_usdt,
    "close" as close_price_usdt,
    volume as volume_base_asset
from {{ source('raw', 'binance_klines_daily') }}