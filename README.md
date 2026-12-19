# Web Scraper

<div align="center">

**A concurrent Python web crawler that discovers pages, extracts useful page content, and produces a structured JSON report.**

[![Python](https://img.shields.io/badge/Python-3.13+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![aiohttp](https://img.shields.io/badge/aiohttp-3.12.12-2A6F97)](https://docs.aiohttp.org/)
[![Beautiful Soup](https://img.shields.io/badge/Beautiful%20Soup-4.13.4-7A5C61)](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
[![License](https://img.shields.io/badge/license-TBD-lightgrey)](#license)

</div>

## Table of Contents

- [Overview](#overview)
- [How the Crawler Works](#how-the-crawler-works)
- [Features](#features)
- [Requirements](#requirements)
- [Clone the Repository](#clone-the-repository)
- [Install the Project](#install-the-project)
- [Run the Crawler](#run-the-crawler)
- [JSON Report](#json-report)
- [Project Structure](#project-structure)
- [Core Components](#core-components)
- [Configuration](#configuration)
- [Testing](#testing)
- [Limits and Behavior](#limits-and-behavior)
- [Troubleshooting](#troubleshooting)
- [Responsible Crawling](#responsible-crawling)

## Overview

Web Scraper starts from one HTTP or HTTPS URL and explores links discovered in the HTML of that page. It remains on the hostname of the starting URL, uses asynchronous requests to crawl several pages at once, and records the extracted data in `report.json`.

Each successfully crawled page includes:

| Field | Description |
|---|---|
| `url` | The absolute URL of the page |
| `heading` | The text from the first `h1`, or the first `h2` if no `h1` exists |
| `first_paragraph` | The first paragraph inside `<main>`, or the first paragraph elsewhere on the page |
| `outgoing_links` | Absolute URLs resolved from `<a href="...">` elements |
| `image_urls` | Absolute URLs resolved from `<img src="...">` elements |

The report also contains a sorted `failed` list for URLs that could not be crawled.

## How the Crawler Works

The crawler follows this flow:

```text
1. Parse and validate the starting URL and limits
                  |
                  v
2. Create an asynchronous aiohttp session
                  |
                  v
3. Normalize the starting URL and mark it visited
                  |
                  v
4. Fetch the HTML with a request timeout
                  |
                  v
5. Extract headings, paragraphs, links, and images
                  |
                  v
6. Schedule discovered links that belong to the same hostname
                  |
                  v
7. Repeat until links are exhausted or the page limit is reached
                  |
                  v
8. Sort and write all successful pages and failures to report.json
```

Concurrency is limited with an `asyncio.Semaphore`. Shared data is protected with an `asyncio.Lock`, and each crawled URL is tracked in a normalized visited set so duplicate pages are not requested repeatedly.

## Features

- **Asynchronous crawling:** Uses `aiohttp` and `asyncio` for concurrent network requests.
- **Configurable concurrency:** Limits how many requests are active at the same time.
- **Page limits:** Stops scheduling new pages after the configured maximum is reached.
- **Same-hostname restriction:** Does not follow links to different hostnames.
- **URL normalization:** Removes trailing slashes and fragments so equivalent page paths are treated consistently.
- **HTML extraction:** Uses Beautiful Soup to collect the most useful content and resource URLs.
- **Relative URL resolution:** Converts relative links and image paths into absolute URLs.
- **Failure tracking:** Records HTTP errors, timeouts, connection problems, and non-HTML responses.
- **Sorted JSON report:** Produces predictable output ordered by page URL and failed URL.
- **Test coverage:** Includes unit tests for parsing, crawling, CLI validation, and report generation.

## Requirements

- Git
- Python 3.13 or newer
- Network access to the website being crawled
- `uv` for the recommended setup, or `pip` and `venv`

The Python dependencies are declared in `pyproject.toml`:

```toml
aiohttp==3.12.12
beautifulsoup4==4.13.4
requests==2.32.4
```

`requests` is included as a project dependency; the active crawling implementation uses `aiohttp` and `asyncio`.

## Clone the Repository

Clone the project from GitHub and enter its directory:

```bash
git clone https://github.com/is9coding/web_scraper.git
cd web_scraper
```

The Python application files are located in this directory.

To keep your fork separate:

```bash
git clone https://github.com/YOUR_USERNAME/web_scraper.git
cd web_scraper
git remote add upstream https://github.com/is9coding/web_scraper.git
```

To confirm the clone and remote configuration:

```bash
git status
git remote -v
```

## Install the Project

### Recommended: uv

Install the locked dependencies:

```bash
uv sync
```

This creates or updates the local environment using `pyproject.toml` and `uv.lock`.

### Alternative: venv and pip

Create and activate a virtual environment.

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install aiohttp==3.12.12 beautifulsoup4==4.13.4 requests==2.32.4
```

Windows PowerShell:

```powershell
python3 -m venv .venv
.venv\Scripts\Activate.ps1
python3 -m pip install --upgrade pip
python3 -m pip install aiohttp==3.12.12 beautifulsoup4==4.13.4 requests==2.32.4
```

## Run the Crawler

Run the CLI with `uv`:

```bash
uv run main.py <url> [max_concurrency] [max_pages]
```

Or run it after activating a virtual environment:

```bash
python3 main.py <url> [max_concurrency] [max_pages]
```

### Arguments

| Argument | Required | Description | Default |
|---|---:|---|---:|
| `url` | Yes | Starting HTTP or HTTPS URL | - |
| `max_concurrency` | No | Maximum simultaneous HTTP requests | `10` |
| `max_pages` | No | Maximum normalized pages to visit | `1000` |

Both numeric arguments must be positive integers.

### Examples

Use the default concurrency and page limit:

```bash
uv run main.py https://example.com
```

Allow up to five active requests:

```bash
uv run main.py https://example.com 5
```

Allow five active requests and stop after fifty normalized pages:

```bash
uv run main.py https://example.com 5 50
```

View CLI help:

```bash
uv run main.py --help
```

Typical console output:

```text
starting crawl of: https://example.com
Crawling finished. Writing report now...
Report written into file: report.json
Number of pages found: 12
Number of failed pages: 2
```

## JSON Report

The crawler writes `report.json` in the directory from which the command is run.

Example output:

```json
{
  "pages": [
    {
      "url": "https://example.com/",
      "heading": "Example Domain",
      "first_paragraph": "This domain is for use in illustrative examples.",
      "outgoing_links": [
        "https://example.com/about"
      ],
      "image_urls": [
        "https://example.com/images/logo.png"
      ]
    }
  ],
  "failed": [
    "https://example.com/broken"
  ]
}
```

### Report Fields

- `pages` contains one object for every page that returned usable HTML and was crawled successfully.
- `failed` contains URLs that produced a timeout, connection error, HTTP error, or invalid content type.
- `outgoing_links` contains absolute URLs discovered in anchor tags.
- `image_urls` contains absolute URLs discovered in image `src` attributes.
- Pages and failed URLs are sorted before the JSON is written.

## Project Structure

```text
.
├── main.py                    # CLI entry point and argument validation
├── async_crawler.py           # Async crawl, task, and failure management
├── crawl_site_async.py        # Async session lifecycle helper
├── constants.py               # Default concurrency, page limit, and timeout
├── functions/                 # Reusable parsing and report helpers
│   ├── cli.py                 # URL and positive-integer validation
│   ├── crawl.py               # URL normalization
│   ├── extract_page_data.py   # PageData construction
│   ├── get_heading_from_html.py
│   ├── get_first_paragraph_from_html.py
│   ├── get_urls_from_html.py
│   ├── get_images_from_html.py
│   └── json_report.py         # Sorted report serialization
├── test/                      # Unit and asynchronous tests
│   └── test_*.py
├── pyproject.toml             # Python and dependency configuration
├── uv.lock                    # Locked dependency versions
└── README.md
```

## Core Components

### `main.py`

Defines the command-line interface with `argparse`. It validates the URL, maximum concurrency, and maximum page count before starting the crawl. It also prints crawl summaries and delegates report writing to `write_json_report`.

### `async_crawler.py`

Contains `AsyncCrawler`, the main crawler implementation.

It creates and closes an `aiohttp.ClientSession`, limits active requests with a semaphore, tracks normalized visited URLs, maintains page and failure collections, creates child crawl tasks for discovered links, and waits for background tasks during shutdown.

### `crawl_site_async.py`

Provides `crawl_site_async`, a convenience function that creates an `AsyncCrawler` in an asynchronous context manager and starts the crawl.

### `functions/cli.py`

Contains `positive_int` and `http_url`, used to validate command-line arguments.

### `functions/crawl.py`

Contains `normalize_url`, which removes the scheme and fragment and strips a trailing slash from the path.

For example:

```text
https://www.boot.dev/blog/path/
-> www.boot.dev/blog/path
```

### `functions/extract_page_data.py`

Combines heading, paragraph, link, and image extraction into a typed `PageData` dictionary.

### HTML extraction helpers

- `get_heading_from_html.py` finds the first `h1`, then falls back to `h2`.
- `get_first_paragraph_from_html.py` prefers a paragraph inside `<main>`, then falls back to the first page paragraph.
- `get_urls_from_html.py` resolves anchor `href` values against the current page.
- `get_images_from_html.py` resolves image `src` values against the current page.

### `functions/json_report.py`

Writes a sorted JSON object containing `pages` and `failed`. The report is pretty-printed with indentation and written using UTF-8 encoding.

## Configuration

The defaults are stored in `constants.py`:

```python
MAX_CONCURRENCY = 10
MAX_PAGES = 1000
REQUEST_TIMEOUT_SECONDS = 30
```

Override the concurrency and page count for one run by passing positional arguments. The timeout currently applies as a global default and can be changed in `constants.py`.

## Testing

Tests are organized in the `test/` directory and use Python's built-in `unittest` framework.

With uv:

```bash
uv run -m unittest discover -s test -t . -v
```

With an activated virtual environment:

```bash
python3 -m unittest discover -s test -t . -v
```

The tests cover:

- CLI URL and integer validation
- URL normalization
- Heading and paragraph extraction
- Link and image extraction
- Page data assembly
- JSON report sorting
- Concurrent crawl behavior
- Page limits
- Timeout and failure handling

## Limits and Behavior

- The starting URL must use `http` or `https`.
- The crawler only follows URLs whose hostname matches the starting hostname.
- Fragments are excluded from normalized URL keys.
- Duplicate normalized URLs are visited only once.
- `max_pages` limits normalized URLs that can be added to the visited set.
- Requests use a 30-second timeout by default.
- Requests must return a `Content-Type` containing `text/html`.
- HTTP response codes of `400` or higher are recorded as failures.
- A failed page does not stop other crawl tasks.
- External links are extracted but are not crawled beyond the starting hostname.

## Troubleshooting

### URL validation error

```text
URL must use HTTP or HTTPS and include a host
```

Provide a complete URL, including the scheme:

```bash
https://example.com
```

### Positive-integer validation error

```text
must be greater than zero
```

Ensure both optional numeric arguments are positive integers.

### Page failure in the report

A URL may appear in `failed` because it timed out, returned an HTTP error, was unreachable, or did not return HTML. Check the console output for the specific failure message.

### Virtual environment issues

Recreate the uv environment:

```bash
rm -rf .venv
uv sync
```

For a pip environment, remove `.venv` and recreate it using the commands in [Install the Project](#install-the-project).

## Responsible Crawling

Only crawl websites you own or are authorized to test. Review the target site's robots policy and terms of service, use a conservative concurrency limit, and avoid unnecessary or sensitive requests.
