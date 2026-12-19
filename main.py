import sys
import asyncio
from crawl_site_async import crawl_site_async
from constants import MAX_COCURRENCY, MAX_PAGES
from json_report import write_json_report


async def main():
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)
        return
    elif len(sys.argv) > 4:
        print("too many arguments provided")
        sys.exit(1)
        return
    elif len(sys.argv) == 2:
        print(f"starting crawl of: {sys.argv[1]}")
        response = await crawl_site_async(sys.argv[1], MAX_COCURRENCY, MAX_PAGES)
    elif len(sys.argv) == 3:
        print(f"starting crawl of: {sys.argv[1]}")
        response = await crawl_site_async(sys.argv[1], int(sys.argv[2]), MAX_PAGES)
    else:
        print(f"starting crawl of: {sys.argv[1]}")
        response = await crawl_site_async(
            sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
        )
    write_json_report(response)
    print(f"Number of pages found: {len(response)}")


if __name__ == "__main__":
    asyncio.run(main())
