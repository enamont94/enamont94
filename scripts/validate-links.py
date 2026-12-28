#!/usr/bin/env python3
"""Check every link and image of the public Markdown files.

Local files and headings must exist. Web links must answer without asking to sign in.
LinkedIn refuses automated visits: it is reported as "not verifiable", never as valid.
Exit code: 1 if a link is broken.
"""
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ["README.md", "docs/MAINTENANCE.md"]
REFUSES_ROBOTS = {"www.linkedin.com"}
SIGN_IN = re.compile(r"/(login|signin|sign-in|sign_in|auth)\b", re.I)


class Tags(HTMLParser):
    """Collect the addresses used by HTML tags, whatever the quotes."""

    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attributes):
        for name, value in attributes:
            if name in ("href", "src") and value:
                self.found.append(value)
            if name == "srcset" and value:
                self.found += [candidate.split()[0] for candidate in value.split(",") if candidate.strip()]


def links(text):
    text = re.sub(r"```.*?```|`[^`\n]*`", "", text, flags=re.S)
    tags = Tags()
    tags.feed(text)
    found = tags.found
    # [text](address), [text](<address>), [text](address "title"), one level of parentheses in the address
    found += re.findall(r"\]\(\s*<?((?:[^\s()<>]|\([^\s()<>]*\))+)>?(?:\s+[\"'(][^\n]*?[\"')])?\s*\)", text)
    found += re.findall(r"^ {0,3}\[[^\]\n]+\]:\s*<?([^\s<>]+)", text, flags=re.M)
    found += re.findall(r"<(https?://[^\s<>]+)>", text)
    return sorted(set(found))


def anchors(text):
    titles = re.findall(r"^#{1,6} (.+)$", text, flags=re.M)
    return {re.sub(r"[^\w\- ]", "", re.sub(r"<[^>]+>", "", title).lower()).strip().replace(" ", "-") for title in titles}


def visit(url, attempts=3):
    """Return ok, refused or broken, with a short reason."""
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; link-check)"})
    reason = ""
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                if SIGN_IN.search(urllib.parse.urlsplit(response.url).path) and not SIGN_IN.search(url):
                    return "broken", "asks to sign in"
                return "ok", str(response.status)
        except urllib.error.HTTPError as error:
            if urllib.parse.urlsplit(url).hostname in REFUSES_ROBOTS and error.code not in (404, 410):
                return "refused", f"HTTP {error.code}"
            reason = f"HTTP {error.code}"
            if error.code in (401, 403, 404, 410):
                break
        except OSError as error:
            reason = str(getattr(error, "reason", error))
        if attempt + 1 < attempts:
            time.sleep(2 * (attempt + 1))
    return "broken", reason


def check_local(root, source, link):
    path, _, anchor = link.partition("#")
    target = (root / source).parent / urllib.parse.unquote(path) if path else root / source
    if not target.exists():
        return "broken", "file not found"
    if anchor and anchor not in anchors(target.read_text(encoding="utf-8")):
        return "broken", "heading not found"
    return "ok", "local"


def main(root=ROOT, files=FILES, visitor=visit):
    found = [(source, link) for source in files for link in links((root / source).read_text(encoding="utf-8"))]
    web = sorted({link for _, link in found if link.startswith("http")})
    with ThreadPoolExecutor(max_workers=6) as pool:
        visited = dict(zip(web, pool.map(visitor, web)))
    broken = 0
    for source, link in found:
        state, reason = visited[link] if link in visited else check_local(root, source, link)
        broken += state == "broken"
        label = {"ok": "ok", "refused": "not verifiable", "broken": "BROKEN"}[state]
        print(f"{label:15} {link} ({reason})")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
