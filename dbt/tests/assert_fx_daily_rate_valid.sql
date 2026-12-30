-- Return invalid or duplicate daily rates for each currency pair.
select
    rate_date,
    base_currency,
    quote_currency,
    count(*) as row_count
from {{ ref('stg_fx_rates_daily') }}
group by rate_date, base_currency, quote_currency
having rate_date is null
    or base_currency is null
    or quote_currency is null
    or count(*) > 1
    or count(fx_rate) < count(*)
    or min(fx_rate) <= 0