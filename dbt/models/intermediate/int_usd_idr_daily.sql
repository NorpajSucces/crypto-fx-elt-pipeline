{{ config(materialized='view', schema='intermediate') }}

with usd_idr_rates as (
    -- Keep only the exchange rate needed for the IDR analytics.
    select rate_date, fx_rate
    from {{ ref('stg_fx_rates_daily') }}
    where base_currency = 'USD'
        and quote_currency = 'IDR'
),

candle_bounds as (
    select
        min(candle_date) as first_candle_date,
        max(candle_date) as last_candle_date
    from {{ ref('stg_binance_klines_daily') }}
),

rate_bounds as (
    select min(rate_date) as first_rate_date
    from usd_idr_rates
),

calendar as (
    -- Include FX history before the first candle so it can seed the fill.
    select cast(days.calendar_date as date) as calendar_date
    from candle_bounds
    cross join rate_bounds
    cross join unnest(
        sequence(
            least(first_candle_date, coalesce(first_rate_date, first_candle_date)),
            last_candle_date,
            interval '1' day
        )
    ) as days(calendar_date)
),

latest_observation as (
    -- Find the latest published FX date available on each calendar date.
    select
        calendar.calendar_date,
        max(rates.rate_date) over (
            order by calendar.calendar_date
            rows between unbounded preceding and current row
        ) as fx_rate_date
    from calendar
    left join usd_idr_rates as rates
        on calendar.calendar_date = rates.rate_date
)

select
    observation.calendar_date,
    observation.fx_rate_date,
    rates.fx_rate as usd_to_idr_rate,
    observation.fx_rate_date < observation.calendar_date as is_forward_filled
from latest_observation as observation
left join usd_idr_rates as rates
    on observation.fx_rate_date = rates.rate_date