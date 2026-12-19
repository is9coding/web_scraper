from async_crawler import AsyncCrawler


async def crawl_site_async(url: str, max_cocurrency: int, max_pages: int):
    async with AsyncCrawler(url, max_cocurrency, max_pages) as crawler:
        await crawler.crawl()
        return crawler.__page_data__
