import json
from functions.extract_page_data import PageData


def write_json_report(
    page_data: dict[str, PageData],
    failed_urls: set[str],
    filename: str = "report.json",
) -> None:
    report: dict[str, list[PageData] | list[str]] = {
        "pages": sorted(page_data.values(), key=lambda page: page["url"]),
        "failed": sorted(failed_urls),
    }
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        print(f"Report written into file: {filename}")
