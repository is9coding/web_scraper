import json
import sys
from crawl_page import crawl_page
import asyncio
from crawl_site_async import crawl_site_async


async def main():
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)
        return
    elif len(sys.argv) > 2:
        print("too many arguments provided")
        sys.exit(1)
        return
    else:
        print(f"starting crawl of: {sys.argv[1]}")
        response = await crawl_site_async(sys.argv[1])
        print(json.dumps(response, indent=2, ensure_ascii=False))
        print(f"Number of pages found: {len(response)}")


if __name__ == "__main__":
    asyncio.run(main())
