import unittest
from crawl import normalize_url


class TestCrawl(unittest.TestCase):
    def test_normalize_url(self):
        test_cases = [
            ("https://www.boot.dev/blog/path", "www.boot.dev/blog/path"),
            ("http://boot.dev/blog/path", "boot.dev/blog/path"),
            ("https://boot.dev/path/", "boot.dev/path"),
            ("http://boot.dev", "boot.dev"),
            ("", ""),
            ("https://www.google.com", "www.google.com"),
            ("http://api.boot.dev/v1/learn_http/", "api.boot.dev/v1/learn_http"),
        ]

        for input_url, expected in test_cases:
            with self.subTest(input_url=input_url):
                actual = normalize_url(input_url)
                self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
