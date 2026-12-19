from urllib import parse
import asyncio
from constants import MAX_COCURRENCY
import aiohttp
from crawl import normalize_url
from extract_page_data import extract_page_data, PageData


class AsyncCrawler:
    def __init__(self, base_url: str) -> None:
        self.__base_url__ = base_url
        self.__base_domain__ = parse.urlparse(self.__base_url__).hostname
        self.__page_data__: dict[str, object] = dict()
        self.__visited__: set[str] = set()
        self.__lock__ = asyncio.Lock()
        self.__max_cocurrency__ = MAX_COCURRENCY
        self.__semaphore__ = asyncio.Semaphore(self.__max_cocurrency__)
        self.__session__ = None

    async def __aenter__(self):
        self.__session__ = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.__session__ is not None:
            await self.__session__.close()

    async def add_page_visit(self, normalized_url: str):
        async with self.__lock__:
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
                    tasks.append(asyncio.create_task(self.crawl_page(url)))
        await asyncio.gather(*tasks)

    async def crawl(self):
        return await self.crawl_page(self.__base_url__)
