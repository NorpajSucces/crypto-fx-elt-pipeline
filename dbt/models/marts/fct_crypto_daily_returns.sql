{{ config(materialized='view', schema='marts') }}

with previous_closes as (
    -- Find the previous available candle independently for each symbol.
    select
        candle_date,
        symbol,
        close_price_idr,
        lag(candle_date) over (
            partition by symbol order by candle_date
        ) as previous_candle_date,
        lag(close_price_idr) over (
            partition by symbol order by candle_date
        ) as previous_close_price_idr
    from {{ ref('fct_crypto_daily') }}
)

select
    candle_date,
    symbol,
    close_price_idr,
    previous_candle_date,
    previous_close_price_idr,
    -- Calculate a daily return only when the previous candle is from yesterday.
    case
        when date_diff('day', previous_candle_date, candle_date) = 1
            then 100.0 * (
                cast(close_price_idr as double)
                / nullif(cast(previous_close_price_idr as double), 0.0)
                - 1.0
            )
    end as daily_return_pct
from previous_closes