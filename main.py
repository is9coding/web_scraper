import sys
from get_html_from_url import get_html


def main():
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)
        return
    elif len(sys.argv) > 2:
        print("too many arguments provided")
        sys.exit(1)
        return
    else:
        print(f"starting crawl of: {sys.argv[1]}")
        html_str = get_html(sys.argv[1])
        print(html_str)


if __name__ == "__main__":
    main()
