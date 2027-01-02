#!/usr/bin/env python3

"""
Convert Anna's Archive MD5 and search links in readme.md to Book Mirrors links.
"""

# based on
# doc/Codex-Add-CAS-link-updater.md

import re
from pathlib import Path


README = Path(__file__).resolve().parents[1] / "readme.md"
ANNA = r"(?i:https?://annas-archive\.(?:org|gl|pk|gd))"
BOOK_MIRRORS = "https://milahu.github.io/book-mirrors/?"
MD5_URL = re.compile(
    ANNA + r"/md5/([0-9a-fA-F]{32})(?=[?#)\s>]|$)(\?&?)?"
)
SEARCH_URL = re.compile(ANNA + r"/search\?[ \t]*")


def book_mirrors_file_url(match):
    # The destination already has a query, so append any extra parameters with &.
    md5, query_separator = match.groups()
    return f"{BOOK_MIRRORS}md5={md5}" + ("&" if query_separator else "")


def main():
    original = README.read_text(encoding="utf-8")
    updated, files = MD5_URL.subn(book_mirrors_file_url, original)
    # Keep the entire search query, including language and repeated filters.
    updated, searches = SEARCH_URL.subn(BOOK_MIRRORS, updated)
    count = files + searches
    if count:
        README.write_text(updated, encoding="utf-8")
    print(f"Updated {count} links in {README.name}")


if __name__ == "__main__":
    main()
