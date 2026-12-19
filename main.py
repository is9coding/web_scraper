import argparse
import asyncio
from urllib.parse import urlsplit
from crawl_site_async import crawl_site_async
from constants import MAX_CONCURRENCY, MAX_PAGES
from json_report import write_json_report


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


async def main():
    parser = argparse.ArgumentParser(
        description="Crawl a website and write a JSON report."
    )
    parser.add_argument("url", type=http_url, help="HTTP or HTTPS URL to crawl")
    parser.add_argument(
        "max_concurrency",
        nargs="?",
        type=positive_int,
        default=MAX_CONCURRENCY,
        help=f"maximum concurrent requests (default: {MAX_CONCURRENCY})",
    )
    parser.add_argument(
        "max_pages",
        nargs="?",
        type=positive_int,
        default=MAX_PAGES,
        help=f"maximum pages to crawl (default: {MAX_PAGES})",
    )
    args = parser.parse_args()

    print(f"starting crawl of: {args.url}")
    page_data, failed_urls = await crawl_site_async(
        args.url,
        args.max_concurrency,
        args.max_pages,
    )
    print("Crawling finished. Writing report now...")
    write_json_report(page_data, failed_urls)
    print(f"Number of pages found: {len(page_data)}")
    print(f"Number of failed pages: {len(failed_urls)}")


if __name__ == "__main__":
    asyncio.run(main())
