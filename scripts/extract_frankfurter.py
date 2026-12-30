# Fetch a complete set of ECB rates quoted against USD for one date.
import argparse
from datetime import date
from decimal import Decimal
from urllib.parse import urlencode

from http_json import fetch_json

ECB_RATES_URL = "https://api.frankfurter.dev/v2/providers/ecb/rates"
QUOTE_CURRENCIES = ("IDR", "EUR", "SGD", "JPY", "GBP", "AUD")


def fetch_usd_rates(requested_date: date) -> dict[str, Decimal]:
    # Request all configured quote currencies together.
    params = urlencode(
        {
            "base": "USD",
            "quotes": ",".join(QUOTE_CURRENCIES),
            "date": requested_date.isoformat(),
        }
    )
    observations = fetch_json(f"{ECB_RATES_URL}?{params}", decimal_numbers=True)

    # The API may return an earlier observation when the ECB publishes no new rate.
    rates: dict[str, Decimal] = {}
    for observation in observations:
        observed_date = date.fromisoformat(observation["date"])
        if observed_date < requested_date:
            continue
        if observed_date > requested_date:
            raise ValueError("Received an observation after the requested date")

        quote = observation["quote"]
        if observation["base"] != "USD" or quote not in QUOTE_CURRENCIES:
            raise ValueError(f"Unexpected currency pair: {observation['base']}/{quote}")
        if quote in rates:
            raise ValueError(f"Duplicate rate for USD/{quote}")

        rate = observation["rate"]
        if not isinstance(rate, Decimal) or not rate.is_finite() or rate <= 0:
            raise ValueError(f"Invalid rate for USD/{quote}")

        rates[quote] = rate

    # An empty result represents a date with no new observation. A partial set is an error.
    missing_quotes = [quote for quote in QUOTE_CURRENCIES if quote not in rates]
    if rates and missing_quotes:
        raise ValueError(f"Missing ECB rates: {', '.join(missing_quotes)}")

    return rates


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch daily ECB rates with USD as base.")
    parser.add_argument("date", type=date.fromisoformat, help="Date in YYYY-MM-DD format")
    requested_date = parser.parse_args().date

    rates = fetch_usd_rates(requested_date)
    if not rates:
        print(f"{requested_date} No new ECB observation")
        return

    for quote in QUOTE_CURRENCIES:
        print(f"{requested_date} USD/{quote} {rates[quote]}")


if __name__ == "__main__":
    main()
