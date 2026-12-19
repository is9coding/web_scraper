import unittest
from functions.extract_page_data import extract_page_data


class TestExtractPageData(unittest.TestCase):
    def test_extract_page_data_basic(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": ["https://crawler-test.com/image1.jpg"],
        }
        self.assertEqual(actual, expected)

    def test_extracts_all_page_data(self):
        html = """<html><body>
            <h1>Example title</h1>
            <main><p>Lead <strong>paragraph</strong></p></main>
            <a href="/about">About</a>
            <a href="https://other.example/page">External</a>
            <img src="/images/logo.png">
            <img src="https://images.example/photo.jpg">
        </body></html>"""
        self.assertEqual(
            extract_page_data(html, "https://crawler-test.com"),
            {
                "url": "https://crawler-test.com",
                "heading": "Example title",
                "first_paragraph": "Lead paragraph",
                "outgoing_links": [
                    "https://crawler-test.com/about",
                    "https://other.example/page",
                ],
                "image_urls": [
                    "https://crawler-test.com/images/logo.png",
                    "https://images.example/photo.jpg",
                ],
            },
        )

    def test_prefers_main_paragraph_and_h1_heading(self):
        html = """<html><body>
            <p>Outside main</p>
            <h2>Secondary title</h2>
            <h1>Main title</h1>
            <main><p>Main paragraph</p><p>Another paragraph</p></main>
        </body></html>"""
        self.assertEqual(
            extract_page_data(html, "https://crawler-test.com"),
            {
                "url": "https://crawler-test.com",
                "heading": "Main title",
                "first_paragraph": "Main paragraph",
                "outgoing_links": [],
                "image_urls": [],
            },
        )

    def test_falls_back_to_h2_and_paragraph_outside_empty_main(self):
        html = """<html><body>
            <main><div>No paragraph here</div></main>
            <h2>Section title</h2>
            <p>General paragraph</p>
        </body></html>"""
        self.assertEqual(
            extract_page_data(html, "https://crawler-test.com"),
            {
                "url": "https://crawler-test.com",
                "heading": "Section title",
                "first_paragraph": "General paragraph",
                "outgoing_links": [],
                "image_urls": [],
            },
        )

    def test_extracts_links_and_ignores_images_without_src(self):
        html = """<html><body>
            <a href="/about">About</a>
            <a href="https://other.example/page">External</a>
            <a>Link without href</a>
            <img alt="Missing source">
            <img src="">
        </body></html>"""
        self.assertEqual(
            extract_page_data(html, "https://crawler-test.com"),
            {
                "url": "https://crawler-test.com",
                "heading": "",
                "first_paragraph": "",
                "outgoing_links": [
                    "https://crawler-test.com/about",
                    "https://other.example/page",
                ],
                "image_urls": [],
            },
        )

    def test_ignores_unsupported_heading_levels_and_empty_content(self):
        html = """<html><body>
            <h3>Not an h1 or h2</h3>
            <main><p></p></main>
            <img src="">
        </body></html>"""
        self.assertEqual(
            extract_page_data(html, "https://crawler-test.com"),
            {
                "url": "https://crawler-test.com",
                "heading": "",
                "first_paragraph": "",
                "outgoing_links": [],
                "image_urls": [],
            },
        )

    def test_returns_empty_extracted_content_for_empty_html(self):
        self.assertEqual(
            extract_page_data("", "https://crawler-test.com"),
            {
                "url": "https://crawler-test.com",
                "heading": "",
                "first_paragraph": "",
                "outgoing_links": [],
                "image_urls": [],
            },
        )


if __name__ == "__main__":
    unittest.main()
