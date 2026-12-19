from urllib import parse
import asyncio
import aiohttp
from crawl import normalize_url
from extract_page_data import extract_page_data, PageData


class AsyncCrawler:
    def __init__(
        self,
        base_url: str,
        max_cocurrency: int,
        max_pages: int,
    ) -> None:
        self.__base_url__ = base_url
        self.__base_domain__ = parse.urlparse(self.__base_url__).hostname
        self.__page_data__: dict[str, object] = dict()
        self.__visited__: set[str] = set()
        self.__max_pages__ = max_pages
        self.__should_stop__ = False
        self.__all_tasks__: set[asyncio.Task[None]] = set()
        self.__lock__ = asyncio.Lock()
        self.__max_cocurrency__ = max_cocurrency
        self.__semaphore__ = asyncio.Semaphore(self.__max_cocurrency__)
        self.__session__ = None

    async def __aenter__(self):
        self.__session__ = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.__session__ is not None:
            await self.__session__.close()

    async def add_page_visit(self, normalized_url: str) -> bool:
        async with self.__lock__:
            if self.__should_stop__:
                return False
            if len(self.__visited__) >= self.__max_pages__:
                self.__should_stop__ = True
                print("Reached maximum number of pages to crawl.")
                return False
            if normalized_url not in self.__visited__:
                self.__visited__.add(normalized_url)
                return True
            return False

    async def get_html(self, url: str | None = None) -> str:
        if self.__session__ is None or self.__session__.closed:
            raise RuntimeError("Error: no running session")
        if url is None:
            url = self.__base_url__
        async with self.__session__.get(
            url, headers={"User-Agent": "BootCrawler/1.0"}, timeout=30
        ) as response:
            if response.status >= 400:
                raise ConnectionRefusedError(
                    f"Error: Connection failed. Code: {response.status}"
                )
            if "text/html" not in response.headers.get("Content-Type", "").lower():
                raise TypeError(f"Error: returned content is not html")
            else:
                return await response.text()

    async def crawl_page(
        self,
        curr_url: str | None = None,
    ):
        if self.__should_stop__:
            return
        tasks: list[asyncio.Task[None]] = list()
        if self.__base_domain__ != parse.urlparse(curr_url).hostname:
            return
        normalized = normalize_url(curr_url)
        if not await self.add_page_visit(normalized):
            return
        async with self.__semaphore__:
            html_str = await self.get_html(curr_url)
            async with self.__lock__:
                curr_page_data = extract_page_data(html_str, curr_url)
                self.__page_data__[normalized] = curr_page_data
            for url in curr_page_data["outgoing_links"]:
                if url is not None:
                    task = asyncio.create_task(self.__crawl_page_tracked(url))
                    self.__all_tasks__.add(task)
                    tasks.append(task)
        await asyncio.gather(*tasks)

    async def __crawl_page_tracked(self, url: str) -> None:
        task = asyncio.current_task()
        try:
            await self.crawl_page(url)
        finally:
            if task is not None:
                self.__all_tasks__.discard(task)

    async def crawl(self):
        return await self.crawl_page(self.__base_url__)
