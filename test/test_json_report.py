import json
import tempfile
import unittest
from pathlib import Path

from functions.json_report import write_json_report


class TestJsonReport(unittest.TestCase):
    def test_report_contains_sorted_pages_and_failed_urls(self):
        pages = {
            "second": {
                "url": "https://example.test/z",
                "heading": "",
                "first_paragraph": "",
                "outgoing_links": [],
                "image_urls": [],
            },
            "first": {
                "url": "https://example.test/a",
                "heading": "",
                "first_paragraph": "",
                "outgoing_links": [],
                "image_urls": [],
            },
        }
        failed_urls = {"https://example.test/y", "https://example.test/b"}

        with tempfile.TemporaryDirectory() as directory:
            report_path = Path(directory) / "report.json"
            write_json_report(pages, failed_urls, str(report_path))
            report = json.loads(report_path.read_text(encoding="utf-8"))

        self.assertEqual(
            [page["url"] for page in report["pages"]],
            ["https://example.test/a", "https://example.test/z"],
        )
        self.assertEqual(
            report["failed"],
            ["https://example.test/b", "https://example.test/y"],
        )


if __name__ == "__main__":
    unittest.main()
