{{ config(materialized='view', schema='marts') }}

with daily as (
    -- Use a numeric day index so each window follows calendar days.
    select
        candle_date,
        symbol,
        close_price_idr,
        daily_return_pct,
        date_diff('day', date '1970-01-01', candle_date) as day_index
    from {{ ref('fct_crypto_daily_returns') }}
)

select
    candle_date,
    symbol,
    close_price_idr,
    daily_return_pct,

    -- Count available inputs so incomplete windows are visible.
    count(close_price_idr) over week_window as price_days_7d,
    count(close_price_idr) over month_window as price_days_30d,
    count(daily_return_pct) over month_window as return_days_30d,

    -- Publish metrics only after the calendar window has full coverage.
    case when count(close_price_idr) over week_window = 7
        then avg(close_price_idr) over week_window
    end as moving_avg_close_idr_7d,
    case when count(close_price_idr) over month_window = 30
        then avg(close_price_idr) over month_window
    end as moving_avg_close_idr_30d,
    case when count(daily_return_pct) over month_window = 30
        then stddev_samp(daily_return_pct) over month_window
    end as rolling_volatility_pct_30d
from daily
window
    week_window as (
        partition by symbol
        order by day_index
        range between 6 preceding and current row
    ),
    month_window as (
        partition by symbol
        order by day_index
        range between 29 preceding and current row
    )