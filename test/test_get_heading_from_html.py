import unittest
from functions.get_heading_from_html import get_heading_from_html


class TestGetHeading(unittest.TestCase):
    def test_extracts_h1(self):
        self.assertEqual(
            get_heading_from_html("<html><h1>Welcome to Boot.dev</h1></html>"),
            "Welcome to Boot.dev",
        )

    def test_extracts_h2_with_nested_text(self):
        html = "<main><h2>Section <em>heading</em></h2></main>"
        self.assertEqual(get_heading_from_html(html), "Section heading")

    def test_extracts_heading_with_attributes(self):
        self.assertEqual(
            get_heading_from_html('<h1 class="page-title">Title</h1>'),
            "Title",
        )

    def test_returns_empty_string_for_empty_heading(self):
        self.assertEqual(get_heading_from_html("<h1></h1>"), "")

    def test_returns_empty_string_without_heading(self):
        html = "<html><body><p>No heading here</p></body></html>"
        self.assertEqual(get_heading_from_html(html), "")


if __name__ == "__main__":
    unittest.main()
