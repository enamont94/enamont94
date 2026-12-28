#!/usr/bin/env python3
"""Check the README, the images and the public files, without network access."""
import re
import struct
import subprocess
import sys
import xml.etree.ElementTree as ElementTree
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECTIONS = ["About", "Selected projects", "Technical expertise", "Current work", "Contact"]
SECRETS = re.compile(
    r"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|sk-[A-Za-z0-9_-]{20,}|AKIA[A-Z0-9]{16}"
    r"|npm_[A-Za-z0-9]{30,}|xox[abprs]-[\w-]{10,}|sb_secret_\w{10,}|whsec_\w{16,}|[sr]k_live_\w{16,}|hf_[A-Za-z0-9]{30,}"
    r"|AIza[\w-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY|eyJ[\w-]{20,}\.[\w-]{20,}"
)
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[a-z]{2,}\b", re.I)
MAX_ABOUT_WORDS = 80
MAX_BYTES = {".png": 300_000, ".svg": 150_000, ".gif": 1_000_000}


def check_readme(text, root):
    problems = []
    headings = re.findall(r"^## (.+)$", text, flags=re.M)
    if [title for title in headings if title in SECTIONS] != SECTIONS:
        problems.append(f"sections missing or out of order: expected {SECTIONS}")
    about = re.search(r"^## About\n(.+?)(?=^## )", text, flags=re.M | re.S)
    count = len(about.group(1).split()) if about else 0
    if not 0 < count <= MAX_ABOUT_WORDS:
        problems.append(f"About has {count} words, the limit is {MAX_ABOUT_WORDS}")
    for tag in re.findall(r"<img\b[^>]*>", text):
        if not re.search(r'alt="([^"]{10,})?"', tag):  # empty means decorative
            problems.append(f"image without a useful description: {tag[:80]}")
    pictures = re.findall(r'(?:src|srcset)="([^"]+)"', text) + re.findall(r"!\[[^\]]*\]\(<?([^)\s>]+)", text)
    if any(path.endswith(".gif") for path in pictures) and "(prefers-reduced-motion: reduce)" not in text:
        problems.append("animated banner without a still version for reduced motion")
    if re.search(r"!\[.{0,9}\]\(", text):
        problems.append("Markdown image without a useful description")
    for path in pictures:
        if path.startswith("http"):
            problems.append(f"image loaded from another site: {path}")
        elif not (root / path).is_file():
            problems.append(f"image not found: {path}")
    if "<sub>" in text:
        problems.append("<sub> lines overlap when they wrap on a phone")
    if re.search(r"<(script|style|iframe)\b", text, flags=re.I):
        problems.append("tag removed by GitHub: script, style or iframe")
    return problems


def check_image(path):
    data = path.read_bytes()
    limit = MAX_BYTES.get(path.suffix)
    if not limit:
        return [f"{path.name}: unexpected image type"]
    if len(data) > limit:
        return [f"{path.name}: {len(data)} bytes, the limit is {limit}"]
    if path.suffix == ".png":
        valid = data[:8] == b"\x89PNG\r\n\x1a\n" and all(struct.unpack(">II", data[16:24]))
        return [] if valid else [f"{path.name}: not a valid PNG"]
    if path.suffix == ".gif":
        valid = data[:6] == b"GIF89a" and b"NETSCAPE2.0" in data and data[-1:] == b";"
        return [] if valid else [f"{path.name}: not a complete looping GIF"]
    try:
        tree = ElementTree.fromstring(data)
    except ElementTree.ParseError as error:
        return [f"{path.name}: invalid SVG ({error})"]
    problems = []
    names = {element.tag.split("}")[-1] for element in tree.iter()}
    if names & {"script", "foreignObject", "image"} or re.search(rb'(?:href|src)=|url\((?!#)|@import', data):
        problems.append(f"{path.name}: script or external resource")
    if "title" not in names or not tree.get("viewBox"):
        problems.append(f"{path.name}: title or viewBox missing")
    if b"animation:" in data and b"prefers-reduced-motion" not in data:
        problems.append(f"{path.name}: animation ignores reduced motion")
    return problems


def check_privacy(root, names):
    problems = []
    for name in names:
        try:
            text = (root / name).read_text(encoding="utf-8")
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        if SECRETS.search(text):
            problems.append(f"{name}: looks like a secret")
        for address in EMAIL.findall(text):
            if not address.endswith(("noreply.github.com", "example.com")):
                problems.append(f"{name}: contains an email address")
                break
    return problems


def main(root=ROOT):
    names = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=root, check=True,
                           capture_output=True, text=True).stdout.splitlines()
    problems = check_readme((root / "README.md").read_text(encoding="utf-8"), root)
    for name in names:
        if name.startswith("assets/"):
            problems += check_image(root / name)
    problems += check_privacy(root, names)
    for problem in problems:
        print(f"PROBLEM  {problem}")
    print(f"{len(problems)} problem(s), {len(names)} files checked.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
