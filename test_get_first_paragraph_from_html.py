import unittest
from get_first_paragraph_from_html import get_first_paragraph_from_html


class TestGetFirstParagraph(unittest.TestCase):
    def test_get_first_paragraph_from_html(self):
        test_cases = [
            (
                "<html><body><p>Outside main</p><main><p>Main paragraph</p></main></body></html>",
                "Main paragraph",
            ),
            (
                "<main><p>First paragraph</p><p>Second paragraph</p></main>",
                "First paragraph",
            ),
            (
                "<html><body><p>First paragraph</p><p>Second paragraph</p></body></html>",
                "First paragraph",
            ),
            (
                "<main><p>Paragraph with <strong>nested</strong> text</p></main>",
                "Paragraph with nested text",
            ),
            ("<html><body><h1>No paragraphs</h1></body></html>", ""),
            ("", ""),
        ]

        for html, expected in test_cases:
            with self.subTest(html=html):
                actual = get_first_paragraph_from_html(html)
                self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
