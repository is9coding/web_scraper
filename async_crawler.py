from urllib import parse
import asyncio
import aiohttp
from types import TracebackType
from typing import Self
from constants import REQUEST_TIMEOUT_SECONDS
from functions.crawl import normalize_url
from functions.extract_page_data import extract_page_data, PageData


class AsyncCrawler:
    def __init__(
        self,
        base_url: str,
        max_concurrency: int,
        max_pages: int,
    ) -> None:
        parsed_base_url = parse.urlsplit(base_url)
        if (
            parsed_base_url.scheme not in {"http", "https"}
            or not parsed_base_url.hostname
        ):
            raise ValueError("base_url must be a valid HTTP or HTTPS URL")
        if max_concurrency < 1:
            raise ValueError("max_concurrency must be greater than zero")
        if max_pages < 1:
            raise ValueError("max_pages must be greater than zero")

        self.__base_url__ = base_url
        self.__base_domain__ = parsed_base_url.hostname
        self.__page_data__: dict[str, PageData] = dict()
        self.__visited__: set[str] = set()
        self.__failed_urls__: set[str] = set()
        self.__max_pages__ = max_pages
        self.__request_timeout__: float = REQUEST_TIMEOUT_SECONDS
        self.__should_stop__ = False
        self.__all_tasks__: set[asyncio.Task[None]] = set()
        self.__lock__ = asyncio.Lock()
        self.__semaphore__ = asyncio.Semaphore(max_concurrency)
        self.__session__: aiohttp.ClientSession | None = None

    async def __aenter__(self) -> Self:
        self.__session__ = aiohttp.ClientSession()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        _exc_val: BaseException | None,
        _exc_tb: TracebackType | None,
    ) -> None:
        task_errors: list[BaseException] = []
        try:
            while self.__all_tasks__:
                results = await asyncio.gather(
                    *tuple(self.__all_tasks__), return_exceptions=True
                )
                task_errors.extend(
                    result for result in results if isinstance(result, BaseException)
                )
        finally:
            if self.__session__ is not None:
                await self.__session__.close()

        if task_errors:
            if exc_type is None:
                raise task_errors[0]
            for error in task_errors:
                print(f"Background crawl task failed during shutdown: {error}")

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

    async def get_html(self, url: str) -> str:
        if self.__session__ is None or self.__session__.closed:
            raise RuntimeError("Error: no running session")
        async with self.__session__.get(
            url,
            headers={"User-Agent": "BootCrawler/1.0"},
            timeout=aiohttp.ClientTimeout(total=self.__request_timeout__),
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
        curr_url: str,
    ) -> None:
        if self.__should_stop__:
            return
        tasks: list[asyncio.Task[None]] = list()
        try:
            current_domain = parse.urlsplit(curr_url).hostname
        except ValueError as error:
            await self.__record_failure(curr_url, error)
            return
        if self.__base_domain__ != current_domain:
            return

        normalized = normalize_url(curr_url)
        if not await self.add_page_visit(normalized):
            return

        try:
            async with asyncio.timeout(self.__request_timeout__):
                async with self.__semaphore__:
                    html_str = await self.get_html(curr_url)
        except TimeoutError:
            await self.__record_failure(
                curr_url,
                TimeoutError(
                    f"Timed out after {self.__request_timeout__:g} seconds"
                ),
            )
            return
        except (
            aiohttp.ClientError,
            ConnectionError,
            TypeError,
            UnicodeError,
        ) as error:
            await self.__record_failure(curr_url, error)
            return

        curr_page_data = extract_page_data(html_str, curr_url)
        async with self.__lock__:
            self.__page_data__[normalized] = curr_page_data

        for url in curr_page_data["outgoing_links"]:
            if url is not None:
                task = asyncio.create_task(self.__crawl_page_tracked(url))
                self.__all_tasks__.add(task)
                tasks.append(task)

        results = await asyncio.gather(*tasks, return_exceptions=True)
        for result in results:
            if isinstance(result, BaseException):
                raise result

    async def __crawl_page_tracked(self, url: str) -> None:
        task = asyncio.current_task()
        try:
            await self.crawl_page(url)
        finally:
            if task is not None:
                self.__all_tasks__.discard(task)

    async def __record_failure(self, url: str, error: Exception) -> None:
        async with self.__lock__:
            self.__failed_urls__.add(url)
        print(f"Failed to crawl {url}: {error}")

    async def crawl(self) -> tuple[dict[str, PageData], set[str]]:
        await self.crawl_page(self.__base_url__)
        return self.__page_data__, self.__failed_urls__
