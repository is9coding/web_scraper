import unittest
from functions.crawl import normalize_url


class TestCrawl(unittest.TestCase):
    def test_normalize_url_with_www_and_path(self):
        self.assertEqual(
            normalize_url("https://www.boot.dev/blog/path"),
            "www.boot.dev/blog/path",
        )

    def test_normalize_url_with_http(self):
        self.assertEqual(
            normalize_url("http://boot.dev/blog/path"),
            "boot.dev/blog/path",
        )

    def test_normalize_url_trims_trailing_slash(self):
        self.assertEqual(normalize_url("https://boot.dev/path/"), "boot.dev/path")

    def test_normalize_url_without_path(self):
        self.assertEqual(normalize_url("http://boot.dev"), "boot.dev")

    def test_normalize_url_with_empty_input(self):
        self.assertEqual(normalize_url(""), "")

    def test_normalize_url_ignores_fragment(self):
        self.assertEqual(
            normalize_url("https://boot.dev/path#section"),
            "boot.dev/path",
        )


if __name__ == "__main__":
    unittest.main()
