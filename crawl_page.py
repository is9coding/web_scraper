from get_html_from_url import get_html
from extract_page_data import extract_page_data
from urllib import parse
from crawl import normalize_url


def crawl_page(
    base_url: str,
    current_url: str | None = None,
    page_data: dict[str, object] | None = None,
):
    if parse.urlparse(base_url).hostname != parse.urlparse(current_url).hostname:
        return
    normalized = normalize_url(current_url)
    if normalized in page_data:
        return
    html_str = get_html(current_url)
    print(f"Crawling {normalized}: html extracted")
    current_page_data = extract_page_data(html_str, current_url)
    page_data[normalized] = current_page_data
    for url in current_page_data["outgoing_links"]:
        if url is not None:
            crawl_page(base_url, url, page_data)
    return page_data
