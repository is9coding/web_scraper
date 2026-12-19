from async_crawler import AsyncCrawler
from functions.extract_page_data import PageData


async def crawl_site_async(
    url: str,
    max_concurrency: int,
    max_pages: int,
) -> tuple[dict[str, PageData], set[str]]:
    async with AsyncCrawler(url, max_concurrency, max_pages) as crawler:
        return await crawler.crawl()
