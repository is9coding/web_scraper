import requests


def get_html(url: str) -> str | None:
    try:
        response = requests.get(
            url, headers={"User-Agent": "BootCrawler/1.0"}, timeout=30
        )
        if response.status_code >= 400:
            raise ConnectionRefusedError(
                f"Connection failed. Error code: {response.status_code}"
            )
        elif "text/html" not in response.headers["Content-Type"].lower():
            raise TypeError("The returned content is not html")
        else:
            return response.text
    except Exception as e:
        print(f"Error: {e}")
        return
