from urllib.parse import urlsplit


def normalize_url(url: str) -> str:
    split = urlsplit(url=url)
    result = ""
    if split.netloc:
        result += split.netloc
    if split.path:
        result += split.path.rstrip("/")
    if split.query:
        result += "?" + split.query
    if split.fragment:
        result += "#" + split.fragment
    return result
