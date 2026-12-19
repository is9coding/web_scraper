from bs4 import BeautifulSoup, Tag


def get_heading_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    if soup.find("h1") is not None:
        return soup.find("h1").get_text()
    if soup.find("h2") is not None:
        return soup.find("h2").get_text()
    return ""
