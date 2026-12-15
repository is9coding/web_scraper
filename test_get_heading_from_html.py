import unittest
from get_heading_from_html import get_heading_from_html


class TestGetHeading(unittest.TestCase):
    def test_get_heading_from_html(self):
        test_cases = [
            ("<html><h1>Welcome to Boot.dev</h1></html>", "Welcome to Boot.dev"),
            ("<main><h2>Section <em>heading</em></h2></main>", "Section heading"),
            ('<h1 class="page-title">Title</h1>', "Title"),
            ("<h1></h1>", ""),
            ("<html><body><p>No heading here</p></body></html>", ""),
            ("", ""),
        ]

        for html, expected in test_cases:
            with self.subTest(html=html):
                actual = get_heading_from_html(html)
                self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
