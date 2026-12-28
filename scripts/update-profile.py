#!/usr/bin/env python3
"""Refresh the generated parts of README.md from data/ and the public GitHub API.

    python scripts/update-profile.py            fetch public data, then rewrite the README
    python scripts/update-profile.py --offline  rewrite the README from the saved data
    python scripts/update-profile.py --check    fail if the README does not match the data

Only text between <!-- NAME:START --> and <!-- NAME:END --> is ever changed.
If a project request fails, nothing is written: the last valid state stays in place.
If only the contribution calendar fails, the previous drawing is kept.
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

import contributions

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.github.com"


class FetchError(Exception):
    pass


def api(path, missing_ok=False, body=None):
    request = urllib.request.Request(API + path, data=body and json.dumps(body).encode(), headers={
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


def fetch_calendar(profile, previous, get=api):
    """Return the current contribution calendar, or the previous one with a warning."""
    try:
        return contributions.read_calendar(get("/graphql", body={
            "query": contributions.CALENDAR, "variables": {"login": profile["login"]}}))
    except (FetchError, ValueError, KeyError, TypeError) as error:
        print(f"::warning::Contribution calendar not refreshed. {type(error).__name__}: {error}", file=sys.stderr)
        return previous


def safe_url(url):
    """Percent-encode the characters that could end a Markdown link early."""
    return urllib.parse.quote(url, safe=":/?#%&=@+~,;!$*'")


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
            links.append(f"[Release {escape(facts['release']['tag'])}]({safe_url(facts['release']['url'])})")
        if facts.get("license") and facts["license"] != "NOASSERTION":
            links.append(f"{facts['license']} license")
        if facts.get("stars", 0) >= profile["min_stars_shown"]:
            links.append(f"{facts['stars']} stars")

        # Without <picture>, GitHub turns the icon into a link with no name.
        icon = f'<picture><img src="{project["icon"]}" width="28" align="top" alt=""></picture> ' if project.get("icon") else ""
        lines = [f"### {icon}{project['name']}", "", f"**{project['summary']}** {project['status']}."]
        if project.get("image"):
            image = project["image"]
            lines += ["", f'<a href="{project["demo"]}"><img src="{image["path"]}" width="640" alt="{image["alt"]}"></a>']
        lines += ["", f"**Problem.** {project['problem']}", "", f"**What I built.** {project['built']}"]
        if project.get("evidence"):
            lines += ["", f"**Evidence.** {project['evidence']}"]
        if links:
            lines += ["", " · ".join(links)]
        lines += ["", f"*{', '.join(project['stack'])}*"]
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def render_open_source(github):
    """Empty until at least one pull request is merged in someone else's repository."""
    merged = github["merged_external"][:5]
    if not merged:
        return ""
    rows = [f"- [{escape(item['title'])}]({safe_url(item['url'])}) in {escape(item['repository'])}, merged {item['merged']}" for item in merged]
    return "\n".join(["## Open source contributions", "", "Pull requests accepted by other projects:", "", *rows])


def replace_section(text, name, body):
    start, end = f"<!-- {name}:START -->", f"<!-- {name}:END -->"
    if text.count(start) != 1 or text.count(end) != 1 or text.index(start) > text.index(end):
        raise ValueError(f"README markers for {name} are missing, repeated or out of order")
    before, rest = text.split(start)
    after = rest.split(end)[1]
    return f"{before}{start}\n{body + chr(10) if body else ''}{end}{after}"


def build(readme, projects, github, profile, calendar=None):
    readme = replace_section(readme, "PROJECTS", render_projects(projects, github, profile))
    readme = replace_section(readme, "OPEN_SOURCE", render_open_source(github))
    return replace_section(readme, "CONTRIBUTIONS", contributions.render_section(calendar))


def write(files):
    """Write the files whose content changes. Everything is on disk before the first replacement."""
    changed = {path: text for path, text in files.items()
               if not path.exists() or path.read_text(encoding="utf-8") != text}
    ready = {}
    try:
        for path, text in changed.items():
            handle, temporary = tempfile.mkstemp(dir=path.parent)
            ready[path] = temporary
            with os.fdopen(handle, "w", encoding="utf-8") as file:
                file.write(text)
            os.chmod(temporary, 0o644)
        for path, temporary in ready.items():
            os.replace(temporary, path)
    finally:
        for temporary in ready.values():
            Path(temporary).unlink(missing_ok=True)
    return [path.name for path in changed]


def to_json(value):
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def main(arguments, root=ROOT, get=api):
    load = lambda name: json.loads((root / "data" / name).read_text(encoding="utf-8"))
    saved_only = bool({"--offline", "--check"} & set(arguments))
    readme, drawing = root / "README.md", root / "assets" / "contributions.svg"
    try:
        profile, projects = load("profile.json"), load("projects.json")
        calendar = load("contributions.json") if (root / "data" / "contributions.json").exists() else None
        if saved_only:
            github = load("github.json")
        else:
            github = fetch(profile, projects, get)
            calendar = fetch_calendar(profile, calendar, get)
        files = {root / "data" / "github.json": to_json(github)}
        if calendar:
            days = [f"    {json.dumps(week)}" for week in calendar["weeks"]]
            files[root / "data" / "contributions.json"] = (
                f'{{\n  "total": {calendar["total"]},\n  "weeks": [\n' + ",\n".join(days) + "\n  ]\n}\n")
            files[drawing] = contributions.render_svg(calendar)
        files[readme] = build(readme.read_text(encoding="utf-8"), projects, github, profile, calendar)
    except (FetchError, ValueError, KeyError, TypeError) as error:
        print(f"Nothing was changed. {type(error).__name__}: {error}", file=sys.stderr)
        return 1
    if "--check" in arguments:
        stale = [path.name for path, text in files.items() if not path.exists() or path.read_text(encoding="utf-8") != text]
        if stale:
            print(f"Out of date: {', '.join(stale)}. Run: python scripts/update-profile.py --offline", file=sys.stderr)
            return 1
        print("The generated files match data/.")
        return 0
    changed = write(files)
    print("Updated: " + ", ".join(changed) if changed else "Already up to date.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
