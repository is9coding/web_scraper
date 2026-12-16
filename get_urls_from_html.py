from bs4 import BeautifulSoup, Tag
from urllib.parse import urljoin


def get_urls_from_html(html: str, base_url: str) -> list[str | None]:
    soup = BeautifulSoup(html, "html.parser")
    result: list[str | None] = list()
    if soup.find_all("a") is not None:
        anchor_list = soup.find_all("a")
        url_list: list = list()
        for anchor in anchor_list:
            url = anchor.get("href", "")
            url_list.append(url)
        for url in url_list:
            if url != "":
                abs_url = urljoin(base_url, url)
                result.append(abs_url)
    return result
