import argparse
import asyncio
from crawl_site_async import crawl_site_async
from constants import MAX_CONCURRENCY, MAX_PAGES
from functions.cli import http_url, positive_int
from functions.json_report import write_json_report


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
