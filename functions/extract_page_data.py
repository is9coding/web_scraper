from functions.get_heading_from_html import get_heading_from_html
from functions.get_first_paragraph_from_html import get_first_paragraph_from_html
from functions.get_urls_from_html import get_urls_from_html
from functions.get_images_from_html import get_images_from_html
from typing import TypedDict


class PageData(TypedDict):
    url: str
    heading: str
    first_paragraph: str
    outgoing_links: list[str | None]
    image_urls: list[str | None]


def extract_page_data(html: str, base_url: str) -> PageData:
    result = PageData()
    result["url"] = base_url
    result["heading"] = get_heading_from_html(html)
    result["first_paragraph"] = get_first_paragraph_from_html(html)
    result["outgoing_links"] = get_urls_from_html(html, base_url)
    result["image_urls"] = get_images_from_html(html, base_url)
    return result
