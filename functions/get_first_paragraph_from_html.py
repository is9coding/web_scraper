from bs4 import BeautifulSoup, Tag


def get_first_paragraph_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    if soup.find("main") is not None:
        main_soup = soup.find("main")
        if main_soup.find("p") is not None:
            return main_soup.find("p").get_text()
    if soup.find("p") is not None:
        return soup.find("p").get_text()
    return ""
