-- Return invalid keys and keys that identify more than one candle.
select
    candle_date,
    symbol,
    count(*) as row_count
from {{ ref('stg_binance_klines_daily') }}
group by candle_date, symbol
having candle_date is null
    or symbol is null
    or count(*) > 1