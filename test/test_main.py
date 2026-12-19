import argparse
import unittest

from functions.cli import http_url, positive_int


class TestMainArguments(unittest.TestCase):
    def test_positive_int_accepts_positive_values(self):
        self.assertEqual(positive_int("12"), 12)

    def test_positive_int_rejects_invalid_values(self):
        for value in ("invalid", "0", "-1"):
            with self.subTest(value=value):
                with self.assertRaises(argparse.ArgumentTypeError):
                    positive_int(value)

    def test_http_url_requires_supported_scheme_and_host(self):
        self.assertEqual(http_url("https://example.test"), "https://example.test")
        for value in ("example.test", "ftp://example.test"):
            with self.subTest(value=value):
                with self.assertRaises(argparse.ArgumentTypeError):
                    http_url(value)


if __name__ == "__main__":
    unittest.main()
