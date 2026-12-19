from async_crawler import AsyncCrawler


async def crawl_site_async(url: str):
    async with AsyncCrawler(url) as crawler:
        await crawler.crawl()
        return crawler.__page_data__
