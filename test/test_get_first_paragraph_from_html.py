import unittest
from functions.get_first_paragraph_from_html import get_first_paragraph_from_html


class TestGetFirstParagraph(unittest.TestCase):
    def test_prefers_paragraph_inside_main(self):
        html = "<body><p>Outside main</p><main><p>Main paragraph</p></main></body>"
        self.assertEqual(get_first_paragraph_from_html(html), "Main paragraph")

    def test_returns_first_paragraph_inside_main(self):
        html = "<main><p>First paragraph</p><p>Second paragraph</p></main>"
        self.assertEqual(get_first_paragraph_from_html(html), "First paragraph")

    def test_returns_first_paragraph_without_main(self):
        html = "<body><p>First paragraph</p><p>Second paragraph</p></body>"
        self.assertEqual(get_first_paragraph_from_html(html), "First paragraph")

    def test_extracts_nested_text(self):
        html = "<main><p>Paragraph with <strong>nested</strong> text</p></main>"
        self.assertEqual(
            get_first_paragraph_from_html(html),
            "Paragraph with nested text",
        )

    def test_returns_empty_string_without_paragraph(self):
        html = "<html><body><h1>No paragraphs</h1></body></html>"
        self.assertEqual(get_first_paragraph_from_html(html), "")


if __name__ == "__main__":
    unittest.main()
