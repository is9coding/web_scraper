import unittest
from functions.get_images_from_html import get_images_from_html


class TestGetImages(unittest.TestCase):
    def test_extracts_absolute_image_url(self):
        html = '<img src="https://crawler-test.com/image.jpg">'
        self.assertEqual(
            get_images_from_html(html, "https://crawler-test.com"),
            ["https://crawler-test.com/image.jpg"],
        )

    def test_converts_relative_image_urls(self):
        html = '<img src="/images/logo.png"><img src="images/photo.jpg">'
        self.assertEqual(
            get_images_from_html(html, "https://crawler-test.com"),
            [
                "https://crawler-test.com/images/logo.png",
                "https://crawler-test.com/images/photo.jpg",
            ],
        )

    def test_extracts_all_images_including_nested_images(self):
        html = (
            '<a href="/page"><img src="/images/first.png"></a>'
            '<img src="https://images.example/second.jpg">'
        )
        self.assertEqual(
            get_images_from_html(html, "https://crawler-test.com"),
            [
                "https://crawler-test.com/images/first.png",
                "https://images.example/second.jpg",
            ],
        )

    def test_ignores_images_without_src(self):
        html = '<img alt="No source"><img src="">'
        self.assertEqual(get_images_from_html(html, "https://crawler-test.com"), [])

    def test_returns_empty_list_without_images(self):
        self.assertEqual(
            get_images_from_html("<p>No images here</p>", "https://crawler-test.com"),
            [],
        )


if __name__ == "__main__":
    unittest.main()
