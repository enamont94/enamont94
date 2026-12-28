#!/usr/bin/env python3
"""Check every link and image of the public Markdown files.

Local files and headings must exist. Web links must answer. A site that refuses
automated visits (LinkedIn does) is reported as "not verifiable", never as valid.
Exit code: 1 if a link is broken.
"""
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ["README.md", "docs/MAINTENANCE.md"]
REFUSED = {401, 403, 405, 429, 999}


def links(text):
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    found = re.findall(r"\]\(([^)\s]+)\)", text)
    found += re.findall(r'(?:href|src|srcset)="([^"\s]+)"', text)
    return sorted(set(found))


def anchors(text):
    titles = re.findall(r"^#{1,6} (.+)$", text, flags=re.M)
    return {re.sub(r"[^\w\- ]", "", title.lower()).strip().replace(" ", "-") for title in titles}


def visit(url, attempts=3):
    """Return ok, refused or broken, with a short reason."""
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; link-check)"})
    reason = ""
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                return "ok", str(response.status)
        except urllib.error.HTTPError as error:
            if error.code in REFUSED:
                return "refused", f"HTTP {error.code}"
            reason = f"HTTP {error.code}"
            if error.code in (404, 410):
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
