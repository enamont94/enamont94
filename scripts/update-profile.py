#!/usr/bin/env python3
"""Refresh the generated parts of README.md from data/ and the public GitHub API.

    python scripts/update-profile.py            fetch public data, then rewrite the README
    python scripts/update-profile.py --offline  rewrite the README from the saved data
    python scripts/update-profile.py --check    fail if the README does not match the data

Only text between <!-- NAME:START --> and <!-- NAME:END --> is ever changed.
If one request fails, nothing is written: the last valid state stays in place.
"""
import json
import os
import re
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.github.com"


class FetchError(Exception):
    pass


def api(path, missing_ok=False):
    request = urllib.request.Request(API + path, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-updater",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if missing_ok and error.code == 404:
            return None
        raise FetchError(f"{path}: HTTP {error.code}") from None
    except (OSError, ValueError) as error:
        raise FetchError(f"{path}: {type(error).__name__}") from None


def fetch(profile, projects, get=api):
    """Return the public facts used by the README. Private repositories are never recorded."""
    repositories = {}
    for name in (project["repository"] for project in projects if project.get("repository")):
        repo = get(f"/repos/{name}")
        if repo.get("private") is not False:
            raise FetchError(f"a repository listed in projects.json is not public: {name}")
        release = get(f"/repos/{name}/releases/latest", missing_ok=True)
        repositories[name] = {
            "stars": repo["stargazers_count"],
            "license": (repo.get("license") or {}).get("spdx_id"),
            "release": release and {"tag": release["tag_name"], "url": release["html_url"]},
        }

    own = {account.lower() for account in profile["own_accounts"]}
    query = " ".join([f"author:{profile['login']}", "type:pr", "is:merged", "is:public"]
                     + [f"-user:{account}" for account in profile["own_accounts"]])
    found = get("/search/issues?per_page=50&sort=created&order=desc&q=" + urllib.parse.quote(query))
    if found.get("incomplete_results"):
        raise FetchError("the search for merged pull requests was incomplete")
    merged = []
    for item in found["items"]:
        owner, repo = item["repository_url"].split("/")[-2:]
        if owner.lower() in own or not item["pull_request"].get("merged_at"):
            continue
        merged.append({"repository": f"{owner}/{repo}", "title": item["title"], "url": item["html_url"],
                       "merged": item["pull_request"]["merged_at"][:10]})
    merged.sort(key=lambda item: (item["merged"], item["url"]), reverse=True)
    return {"repositories": repositories, "merged_external": merged}


def escape(text):
    """Make text written by other people safe inside Markdown and HTML."""
    text = " ".join(text.split()).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\`*_\[\]()#|~!@])", r"\\\1", text)


def render_projects(projects, github, profile):
    blocks = []
    for project in projects:
        facts = github["repositories"].get(project.get("repository"), {})
        links = []
        if project.get("demo"):
            links.append(f"[Open {project['name']}]({project['demo']})")
        if project.get("repository"):
            links.append(f"[Source code](https://github.com/{project['repository']})")
        if facts.get("release"):
            links.append(f"[Release {escape(facts['release']['tag'])}]({facts['release']['url']})")
        if facts.get("license") and facts["license"] != "NOASSERTION":
            links.append(f"{facts['license']} license")
        if facts.get("stars", 0) >= profile["min_stars_shown"]:
            links.append(f"{facts['stars']} stars")

        lines = [f"### {project['name']}", "", f"**{project['summary']}** {project['status']}."]
        if project.get("image"):
            image = project["image"]
            lines += ["", f'<a href="{project["demo"]}"><img src="{image["path"]}" width="560" alt="{image["alt"]}"></a>']
        lines += ["", f"**Problem.** {project['problem']}", "", f"**What I built.** {project['built']}"]
        if project.get("evidence"):
            lines += ["", f"**Evidence.** {project['evidence']}"]
        lines += ["", " · ".join(links), "", f"<sub>{' · '.join(project['stack'])}</sub>"]
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def render_open_source(github):
    """Empty until at least one pull request is merged in someone else's repository."""
    merged = github["merged_external"][:5]
    if not merged:
        return ""
    rows = [f"- [{escape(item['title'])}]({item['url']}) in {escape(item['repository'])}, merged {item['merged']}" for item in merged]
    return "\n".join(["## Open source contributions", "", "Pull requests accepted by other projects:", "", *rows])


def replace_section(text, name, body):
    start, end = f"<!-- {name}:START -->", f"<!-- {name}:END -->"
    if text.count(start) != 1 or text.count(end) != 1 or text.index(start) > text.index(end):
        raise ValueError(f"README markers for {name} are missing, repeated or out of order")
    before, rest = text.split(start)
    after = rest.split(end)[1]
    return f"{before}{start}\n{body + chr(10) if body else ''}{end}{after}"


def build(readme, projects, github, profile):
    readme = replace_section(readme, "PROJECTS", render_projects(projects, github, profile))
    return replace_section(readme, "OPEN_SOURCE", render_open_source(github))


def write(path, content):
    """Replace a file in one step, and only when its content changes."""
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return False
    handle, temporary = tempfile.mkstemp(dir=path.parent)
    with os.fdopen(handle, "w", encoding="utf-8") as file:
        file.write(content)
    os.chmod(temporary, 0o644)
    os.replace(temporary, path)
    return True


def main(arguments, root=ROOT, get=api):
    load = lambda name: json.loads((root / "data" / name).read_text(encoding="utf-8"))
    profile, projects = load("profile.json"), load("projects.json")
    readme = root / "README.md"
    try:
        github = load("github.json") if {"--offline", "--check"} & set(arguments) else fetch(profile, projects, get)
        content = build(readme.read_text(encoding="utf-8"), projects, github, profile)
    except (FetchError, ValueError, KeyError, TypeError) as error:
        print(f"Nothing was changed. {type(error).__name__}: {error}", file=sys.stderr)
        return 1
    if "--check" in arguments:
        if content != readme.read_text(encoding="utf-8"):
            print("README.md does not match data/. Run: python scripts/update-profile.py --offline", file=sys.stderr)
            return 1
        print("README.md matches data/.")
        return 0
    changed = [path.name for path, text in (
        (root / "data" / "github.json", json.dumps(github, indent=2, ensure_ascii=False) + "\n"),
        (readme, content),
    ) if write(path, text)]
    print("Updated: " + ", ".join(changed) if changed else "Already up to date.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
