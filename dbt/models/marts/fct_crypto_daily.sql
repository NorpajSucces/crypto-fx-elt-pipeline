{{ config(materialized='view', schema='marts') }}

-- Keep the FX observation date so weekend conversions can be traced.
select
    candles.candle_date,
    candles.symbol,
    candles.close_price_usdt,
    fx.fx_rate_date,
    fx.usd_to_idr_rate,
    fx.is_forward_filled,
    -- Approximate 1 USDT as 1 USD for the IDR conversion.
    cast(candles.close_price_usdt * fx.usd_to_idr_rate as decimal(28, 2))
        as close_price_idr
from {{ ref('stg_binance_klines_daily') }} as candles
left join {{ ref('int_usd_idr_daily') }} as fx
    on candles.candle_date = fx.calendar_date