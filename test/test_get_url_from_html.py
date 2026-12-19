import unittest
from functions.get_urls_from_html import get_urls_from_html


class TestGetURLs(unittest.TestCase):
    def test_extracts_absolute_url(self):
        html = '<a href="https://crawler-test.com"><span>Boot.dev</span></a>'
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com"),
            ["https://crawler-test.com"],
        )

    def test_converts_relative_urls(self):
        html = '<a href="/about">About</a><a href="articles">Articles</a>'
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com"),
            ["https://crawler-test.com/about", "https://crawler-test.com/articles"],
        )

    def test_finds_all_anchor_urls(self):
        html = (
            '<a href="https://other.example/page">External</a>'
            '<a href="/about">About</a>'
            '<a href="https://crawler-test.com/contact">Contact</a>'
        )
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com"),
            [
                "https://other.example/page",
                "https://crawler-test.com/about",
                "https://crawler-test.com/contact",
            ],
        )

    def test_preserves_query_and_fragment(self):
        html = '<a href="https://crawler-test.com/search?q=web#results">Search</a>'
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com"),
            ["https://crawler-test.com/search?q=web#results"],
        )

    def test_returns_empty_list_without_links(self):
        self.assertEqual(
            get_urls_from_html("<p>No links here</p>", "https://crawler-test.com"),
            [],
        )


if __name__ == "__main__":
    unittest.main()
