import argparse
from urllib.parse import urlsplit


def positive_int(value: str) -> int:
    try:
        parsed_value = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be an integer") from error
    if parsed_value < 1:
        raise argparse.ArgumentTypeError("must be greater than zero")
    return parsed_value


def http_url(value: str) -> str:
    try:
        parsed_url = urlsplit(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("enter a valid HTTP or HTTPS URL") from error
    if parsed_url.scheme not in {"http", "https"} or not parsed_url.hostname:
        raise argparse.ArgumentTypeError("URL must use HTTP or HTTPS and include a host")
    return value
