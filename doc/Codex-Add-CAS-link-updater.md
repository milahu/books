# Add CAS link updater

> add a python script `scripts/update-cas-links.py` to update link URLs in the file readme.md
>
>
>
> the script should replace URLs like
> ```yaml
> -https://annas-archive.gl/md5/da4690f5a73b27c03fcfaefc88d86295
> +https://libgen.bz/file.php?md5=da4690f5a73b27c03fcfaefc88d86295
> ```
>
>
>
> these are "CAS URLs", because files are identified by their hash (in this case their MD5 hash), so it is trivial to convert such URLs from hoster A (annas-archive) to hoster B (libgen)

<details><summary>2 previous messages</summary>

> I’ll check the URL formats in `readme.md` and the existing scripts, then test the conversion on a temporary copy.
>
> <details><summary>Explored 2 searches, ran 3 commands</summary>
>
> - Ran `ls scripts; ls *md; grep -Eo 'https?://[^/ )]+/(md5/|file.php\?md5=)' readme.md | sort | uniq -c; grep -i annas-archive readme.md | head -5; git status --short; cat AGENTS.md scripts/AGENTS.md`
>
> - Ran `head -25 scripts/magnet-to-torrent-links.py; grep -Eo 'https://annas-archive.gl/md5/[[:xdigit:]]{32}.' readme.md | cut -c63- | sort | uniq -c | head; ls -l scripts`
>
> <details><summary>Explored 2 searches</summary>
>
> - Searched for `https://annas-archive.gl/md5/[^)]*` in `readme.md`
> - Searched for `/[[:xdigit:]]{32}$`
>
> </details>
>
> - Ran `cat > scripts/update-cas-links.py <<'PY'
> #!/usr/bin/env python3
> """Convert Anna's Archive MD5 links in readme.md to LibGen links."""
>
> import re
> from pathlib import Path
>
>
> README = Path(__file__).resolve().parents[1] / "readme.md"
> MD5_URL = re.compile(
>     r"https://annas-archive\.gl/md5/([0-9a-fA-F]{32})(?=[?#)\s>]|$)(&?\?&?)?"
> )
>
>
> def libgen_url(match):
>     # The destination already has a query, so append any extra parameters with &.
>     md5, query_separator = match.groups()
>     return f"https://libgen.bz/file.php?md5={md5}" + ("&" if query_separator else "")
>
>
> def main():
>     original = README.read_text(encoding="utf-8")
>     updated, count = MD5_URL.subn(libgen_url, original)
>     if count:
>         README.write_text(updated, encoding="utf-8")
>     print(f"Updated {count} links in {README.name}")
>
>
> if __name__ == "__main__":
>     main()
> PY
> sed -i 's/(&?\\?\&?)/(\\?\&?)/' scripts/update-cas-links.py
> chmod +x scripts/update-cas-links.py
> cat scripts/update-cas-links.py | head -11
> python3 - <<'PY'
> import tempfile, pathlib, shutil, subprocess
> with tempfile.TemporaryDirectory() as tmp:
>     root = pathlib.Path(tmp)
>     (root/'scripts').mkdir()
>     script = shutil.copy('scripts/update-cas-links.py', root/'scripts')
>     path = root/'readme.md'
>     original = pathlib.Path('readme.md').read_bytes()
>     path.write_bytes(original)
>     expected = original.replace(b'https://annas-archive.gl/md5/', b'https://libgen.bz/file.php?md5=').replace(b'?&check=1', b'&check=1')
>     for _ in range(2):
>         subprocess.run([script], check=True)
>         assert path.read_bytes() == expected
> PY`
>
> </details>
</details>

Added executable script `scripts/update-cas-links.py`.

Run it with:

```bash
./scripts/update-cas-links.py
```

It converts Anna’s Archive MD5 URLs to LibGen URLs, preserving hashes, query parameters, and fragments.

Tested on a temporary copy of `readme.md`. All 225 links were converted, and a second run made zero changes.

The original `readme.md` remains unchanged.

> more generally, the script should also convert search URLs like
> ```yaml
> -https://annas-archive.gl/search?q=James+Clear+-+Atomic+Habits&lang=de
> +https://libgen.bz/index.php?req=James+Clear+-+Atomic+Habits&lang=de
> ```
>
> (currently the "lang" parameter is ignored by the libgen search, but still i want to keep it in the URLs)

<details><summary>2 previous messages</summary>

> I’ll check how search links appear in `readme.md` and extend the script to preserve `lang` and the original query encoding.
>
> <details><summary>Explored a file, 3 searches, ran a command</summary>
>
> <details><summary>Explored a file, 3 searches</summary>
>
> - Read `./scripts/update-cas-links.py`
> - Searched for `https://annas-archive.gl/search[^) ]*` in `readme.md`
> - Searched for `annas-archive.gl/search[^=]*=` in `readme.md`
> - Searched for `https://annas-archive.gl/search\?[^q][^)]*` in `readme.md`
>
> </details>
>
> - Ran `python3 - <<'PY'
> from pathlib import Path
> p=Path('scripts/update-cas-links.py')
> s=p.read_text().replace('MD5 links','MD5 and search links').replace('def libgen_url(match):',r'''SEARCH_URL = re.compile(
>     r"https://annas-archive\.gl/search\?[ \t]*((?:[^&#)\s>]*&)*)q="
> )
>
>
> def libgen_file_url(match):''').replace(')\n\n\nSEARCH_URL',')\nSEARCH_URL').replace('updated, count = MD5_URL.subn(libgen_url, original)',r'''updated, files = MD5_URL.subn(libgen_file_url, original)
>     # Replace only the prefix through q= to preserve encoding and repeated filters.
>     updated, searches = SEARCH_URL.subn(r"https://libgen.bz/index.php?\g<1>req=", updated)
>     count = files + searches''')
> p.write_text(s)
> PY
> python3 - <<'PY'
> import tempfile, pathlib, shutil, subprocess
> with tempfile.TemporaryDirectory() as tmp:
>     root = pathlib.Path(tmp)
>     (root/'scripts').mkdir()
>     script = shutil.copy('scripts/update-cas-links.py', root/'scripts')
>     path = root/'readme.md'
>     original = pathlib.Path('readme.md').read_bytes()
>     path.write_bytes(original)
>     subprocess.run([script], check=True)
>     updated=path.read_bytes()
>     print(updated.count(b'libgen.bz/index.php?')-original.count(b'libgen.bz/index.php?'),updated.count(b'annas-archive.gl/search?'))
>     subprocess.run([script], check=True)
>     assert path.read_bytes()==updated
>     query='James+Clear+-+Atomic+Habits&lang=de'
>     for prefix in ['', 'ext=pdf&ext=epub&lang=en&']:
>         path.write_text('https://annas-archive.gl/search?'+prefix+'q='+query)
>         subprocess.run([script],check=True)
>         assert path.read_text()=='https://libgen.bz/index.php?'+prefix+'req='+query
> PY`
>
> </details>
</details>

Updated `scripts/update-cas-links.py` to convert search URLs too.

It renames `q` to `req` and preserves all other parameters, including `lang`, their order, and URL encoding.

Tested on a temporary copy of `readme.md`:
- 225 MD5 links converted
- 319 search links converted
- Zero changes on a second run

The original `readme.md` remains unchanged.

> ok, since i dont know which hosters have which books, i have built a small "book search aggregator" app:
>
> - example search by MD5 hash: [`https://milahu.github.io/book-mirrors/?md5=90b453e807586717113d61fbda41c05a`](https://milahu.github.io/book-mirrors/?md5=90b453e807586717113d61fbda41c05a)
> - example search by name and language: [`https://milahu.github.io/book-mirrors/?q=Yuval+Noah+Harari+-+Homo+Deus&lang=en`](https://milahu.github.io/book-mirrors/?q=Yuval+Noah+Harari+-+Homo+Deus\&lang=en)
>
>
>
> so our python script `scripts/update-book-links.py` should replace all "annas-archive links" with "book-mirrors links"
>
>
>
> note: the script should handle all domains of annas-archive:
>
> - annas-archive.org
> - annas-archive.gl
> - annas-archive.pk
> - annas-archive.gd

<details><summary>2 previous messages</summary>

> I’ll check the current script and README for Anna’s Archive link formats, then test the Book Mirrors conversion across all four domains.
>
> <details><summary>Ran 2 commands</summary>
>
> - Ran `ls scripts; cat scripts/update*py; grep -Eo 'https?://[^/ ]*annas-archive[^/ ]*/[^/? )]*' readme.md | sort | uniq -c | head -40; git status --short scripts`
> - Ran `python3 - <<'PY'
> from pathlib import Path
> p=Path('scripts/update-book-links.py')
> s=p.read_text().replace('LibGen links','Book Mirrors links')
> s=s[:s.index('MD5_URL =')]+r'''ANNA = r"(?i:https?://annas-archive\.(?:org|gl|pk|gd))"
> BOOK_MIRRORS = "https://milahu.github.io/book-mirrors/?"
> MD5_URL = re.compile(
>     ANNA + r"/md5/([0-9a-fA-F]{32})(?=[?#)\s>]|$)(\?&?)?"
> )
> SEARCH_URL = re.compile(ANNA + r"/search\?[ \t]*")
>
>
> def book_mirrors_file_url(match):
>     # The destination already has a query, so append any extra parameters with &.
>     md5, query_separator = match.groups()
>     return f"{BOOK_MIRRORS}md5={md5}" + ("&" if query_separator else "")
>
>
> '''+s[s.index('def main():'):]
> s=s.replace('libgen_file_url','book_mirrors_file_url')
> s=s[:s.index('    # Replace only')]+'''    # Keep the entire search query, including language and repeated filters.
>     updated, searches = SEARCH_URL.subn(BOOK_MIRRORS, updated)
> '''+s[s.index('    count ='):]
> p.write_text(s)
> PY
> python3 - <<'PY'
> import tempfile, pathlib, shutil, subprocess
> with tempfile.TemporaryDirectory() as tmp:
>     root = pathlib.Path(tmp)
>     (root/'scripts').mkdir()
>     script = shutil.copy('scripts/update-book-links.py', root/'scripts')
>     path = root/'readme.md'
>     original = pathlib.Path('readme.md').read_bytes()
>     path.write_bytes(original)
>     base=b'https://milahu.github.io/book-mirrors/?'
>     expected=original.replace(b'https://annas-archive.gl/md5/',base+b'md5=').replace(b'?&check=1',b'&check=1').replace(b'https://annas-archive.gl/search?  ',base).replace(b'https://annas-archive.gl/search?',base)
>     for _ in range(2):
>         subprocess.run([script], check=True)
>         assert path.read_bytes()==expected
>     h='90b453e807586717113d61fbda41c05a'
>     q='q=Yuval+Noah+Harari+-+Homo+Deus&lang=en'
>     for domain in ['org','gl','pk','gd']:
>         host='https://annas-archive.'+domain
>         path.write_text(f'{host}/md5/{h} {host}/search?{q}')
>         subprocess.run([script],check=True)
>         assert path.read_text()==f'{base.decode()}md5={h} {base.decode()}{q}'
> PY
> git diff --check -- scripts/update-book-links.py`
>
> </details>
</details>

Updated `scripts/update-book-links.py` to convert Anna’s Archive links to Book Mirrors links across all four domains (`.org`, `.gl`, `.pk`, `.gd`).

It preserves MD5 hashes, search queries, language parameters, additional filters, and URL fragments.

Verified on a temporary copy of `readme.md`:
- 225 MD5 links converted
- 319 search links converted
- Zero changes on a second run

Both example URL formats passed tests for all four domains.

Run with:

```bash
./scripts/update-book-links.py
```

The original `readme.md` remains unchanged.
