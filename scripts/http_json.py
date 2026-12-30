# Share the retry policy for the public API requests.
import json
from decimal import Decimal
from time import sleep
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

RETRYABLE_HTTP_CODES = {500, 502, 503, 504}
MAX_ATTEMPTS = 3


def fetch_json(url: str, *, decimal_numbers: bool = False) -> Any:
    # Preserve decimal precision for Frankfurter and keep Binance's JSON types.
    parse_float = Decimal if decimal_numbers else float
    parse_int = Decimal if decimal_numbers else int

    for attempt in range(MAX_ATTEMPTS):
        last_attempt = attempt == MAX_ATTEMPTS - 1

        try:
            with urlopen(url, timeout=10) as response:
                return json.load(response, parse_float=parse_float, parse_int=parse_int)
        except HTTPError as error:
            # HTTPError is a subclass of URLError, so handle status codes first.
            if last_attempt or error.code not in RETRYABLE_HTTP_CODES:
                raise
        except URLError as error:
            # urllib may wrap a timeout or connection failure in URLError.
            if last_attempt or not isinstance(error.reason, (TimeoutError, ConnectionError)):
                raise
        except (TimeoutError, ConnectionError):
            if last_attempt:
                raise

        # Back off for 1 second, then 2 seconds, before trying again.
        sleep(2**attempt)