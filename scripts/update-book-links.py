#!/usr/bin/env python3

"""
Convert Anna's Archive MD5 and search links in readme.md to LibGen links.
"""

# based on
# doc/Codex-Add-CAS-link-updater.md

import re
from pathlib import Path


README = Path(__file__).resolve().parents[1] / "readme.md"
MD5_URL = re.compile(
    r"https://annas-archive\.gl/md5/([0-9a-fA-F]{32})(?=[?#)\s>]|$)(\?&?)?"
)
SEARCH_URL = re.compile(
    r"https://annas-archive\.gl/search\?[ \t]*((?:[^&#)\s>]*&)*)q="
)


def libgen_file_url(match):
    # The destination already has a query, so append any extra parameters with &.
    md5, query_separator = match.groups()
    return f"https://libgen.bz/file.php?md5={md5}" + ("&" if query_separator else "")


def main():
    original = README.read_text(encoding="utf-8")
    updated, files = MD5_URL.subn(libgen_file_url, original)
    # Replace only the prefix through q= to preserve encoding and repeated filters.
    updated, searches = SEARCH_URL.subn(r"https://libgen.bz/index.php?\g<1>req=", updated)
    count = files + searches
    if count:
        README.write_text(updated, encoding="utf-8")
    print(f"Updated {count} links in {README.name}")


if __name__ == "__main__":
    main()
