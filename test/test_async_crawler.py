import asyncio
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from async_crawler import AsyncCrawler


class TestAsyncCrawler(unittest.IsolatedAsyncioTestCase):
    async def test_records_failed_page_and_continues_crawl(self):
        crawler = AsyncCrawler("https://example.test/", 2, 10)

        async def fake_get_html(url: str) -> str:
            if url.endswith("/"):
                return '<a href="/blocked">blocked</a><a href="/ok">ok</a>'
            if url.endswith("/blocked"):
                raise ConnectionError("request blocked")
            return "<html></html>"

        with patch.object(crawler, "get_html", side_effect=fake_get_html):
            with redirect_stdout(io.StringIO()):
                pages, failed_urls = await crawler.crawl()

        self.assertEqual(
            {page["url"] for page in pages.values()},
            {"https://example.test/", "https://example.test/ok"},
        )
        self.assertEqual(failed_urls, {"https://example.test/blocked"})
        self.assertFalse(crawler.__all_tasks__)

    async def test_page_limit_stops_scheduling_new_pages(self):
        crawler = AsyncCrawler("https://example.test/", 2, 1)

        async def fake_get_html(url: str) -> str:
            if url.endswith("/"):
                return '<a href="/next">next</a>'
            return "<html></html>"

        with patch.object(crawler, "get_html", side_effect=fake_get_html):
            with redirect_stdout(io.StringIO()):
                pages, failed_urls = await crawler.crawl()

        self.assertEqual(len(pages), 1)
        self.assertFalse(failed_urls)
        self.assertTrue(crawler.__should_stop__)
        self.assertFalse(crawler.__all_tasks__)

    async def test_page_timeout_has_specific_failure_message(self):
        crawler = AsyncCrawler("https://example.test/", 1, 10)
        crawler.__request_timeout__ = 0.001
        output = io.StringIO()

        async def slow_get_html(url: str) -> str:
            self.assertEqual(url, "https://example.test/")
            await asyncio.sleep(1)
            return "<html></html>"

        with patch.object(crawler, "get_html", side_effect=slow_get_html):
            with redirect_stdout(output):
                pages, failed_urls = await crawler.crawl()

        self.assertFalse(pages)
        self.assertEqual(failed_urls, {"https://example.test/"})
        self.assertIn("Timed out after 0.001 seconds", output.getvalue())

    async def test_constructor_rejects_non_positive_limits(self):
        with self.assertRaises(ValueError):
            AsyncCrawler("https://example.test/", 0, 10)
        with self.assertRaises(ValueError):
            AsyncCrawler("https://example.test/", 1, 0)
        with self.assertRaises(ValueError):
            AsyncCrawler("ftp://example.test/", 1, 10)


if __name__ == "__main__":
    unittest.main()
