import contextlib
import importlib.util
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


update, links, readme = load("update-profile"), load("validate-links"), load("validate-readme")


def pull(repository="other/tool", title="Fix parser", merged="2026-11-02T10:00:00Z"):
    return {"repository_url": f"https://api.github.com/repos/{repository}", "title": title,
            "html_url": f"https://github.com/{repository}/pull/7", "pull_request": {"merged_at": merged}}


def fake_api(pulls=(), private=False, release=None, stars=0, incomplete=False, fail_on=None):
    def get(path, missing_ok=False):
        if fail_on and fail_on in path:
            raise update.FetchError("HTTP 503")
        if path.startswith("/search"):
            return {"items": list(pulls), "incomplete_results": incomplete}
        if path.endswith("/releases/latest"):
            return release
        return {"private": private, "stargazers_count": stars, "license": {"spdx_id": "MIT"}}
    return get


class UpdateTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        shutil.copytree(ROOT / "data", self.root / "data")
        shutil.copy(ROOT / "README.md", self.root)

    def run_update(self, arguments=(), **options):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return update.main(list(arguments), self.root, fake_api(**options))

    def state(self):
        return {path.name: (path.read_bytes(), path.stat().st_mtime_ns)
                for path in (self.root / "README.md", self.root / "data" / "github.json")}

    def text(self):
        return (self.root / "README.md").read_text(encoding="utf-8")

    def test_second_run_touches_nothing(self):
        self.assertEqual(self.run_update(pulls=[pull()]), 0)
        before = self.state()
        self.assertEqual(self.run_update(pulls=[pull()]), 0)
        self.assertEqual(self.state(), before)

    def test_any_failure_keeps_the_last_valid_state(self):
        before = self.state()
        for options in ({"fail_on": "/search"}, {"fail_on": "/repos/enamont94/kodo"}, {"fail_on": "releases"},
                        {"incomplete": True}, {"private": True}):
            with self.subTest(options):
                self.assertEqual(self.run_update(**options), 1)
                self.assertEqual(self.state(), before)

    def test_missing_marker_changes_nothing(self):
        path = self.root / "README.md"
        path.write_text(self.text().replace("<!-- PROJECTS:END -->", ""), encoding="utf-8")
        before = self.state()
        self.assertEqual(self.run_update(), 1)
        self.assertEqual(self.state(), before)

    def test_manual_text_is_preserved(self):
        path = self.root / "README.md"
        path.write_text(self.text() + "\nA sentence written by hand.\n", encoding="utf-8")
        outside = lambda text: (text.split("<!-- PROJECTS:START -->")[0], text.split("<!-- OPEN_SOURCE:END -->")[1])
        before = outside(self.text())
        self.assertEqual(self.run_update(pulls=[pull()], stars=50), 0)
        self.assertEqual(outside(self.text()), before)

    def test_open_source_section_appears_only_with_accepted_external_work(self):
        self.run_update(pulls=[pull("enamont94/kodo"), pull("MacomByRami/app"), pull(merged=None)])
        self.assertNotIn("## Open source contributions", self.text())
        self.run_update(pulls=[pull()])
        self.assertIn("## Open source contributions", self.text())
        self.assertIn("other/tool, merged 2026-11-02", self.text())

    def test_release_and_stars(self):
        self.run_update(release={"tag_name": "v1.0", "html_url": "https://github.com/x/y/releases/tag/v1.0"}, stars=9)
        self.assertIn("[Release v1.0](https://github.com/x/y/releases/tag/v1.0)", self.text())
        self.assertNotIn("9 stars", self.text())
        self.run_update(stars=10)
        self.assertIn("10 stars", self.text())

    def test_titles_from_other_people_are_escaped(self):
        self.run_update(pulls=[pull(title="x](https://evil.example) <img src=x>\n<!-- OPEN_SOURCE:END -->")])
        section = self.text().split("<!-- OPEN_SOURCE:START -->")[1]
        self.assertNotIn("<img", section)
        self.assertIn(r"x\]\(https://evil.example\)", section)
        self.assertEqual(self.run_update(), 0)

    def test_check_detects_a_manual_edit_inside_a_generated_section(self):
        self.assertEqual(self.run_update(["--offline"]), 0)
        self.assertEqual(self.run_update(["--check"]), 0)
        path = self.root / "README.md"
        path.write_text(self.text().replace("### Kodo", "### Kodo!"), encoding="utf-8")
        self.assertEqual(self.run_update(["--check"]), 1)


class LinksTest(unittest.TestCase):
    def check(self, text, state="ok"):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            root = Path(folder)
            (root / "README.md").write_text(text, encoding="utf-8")
            return links.main(root, ["README.md"], lambda url: (state, "test"))

    def test_states(self):
        self.assertEqual(self.check("[a](https://a.example)"), 0)
        self.assertEqual(self.check("[a](https://a.example)", "refused"), 0)
        self.assertEqual(self.check("[a](https://a.example)", "broken"), 1)

    def test_local_targets(self):
        self.assertEqual(self.check("## My part\n[a](#my-part)"), 0)
        self.assertEqual(self.check("## My part\n[a](#other)"), 1)
        self.assertEqual(self.check('<img src="missing.png">'), 1)


class ReadmeTest(unittest.TestCase):
    def test_current_readme_is_valid(self):
        self.assertEqual(readme.check_readme((ROOT / "README.md").read_text(encoding="utf-8"), ROOT), [])

    def test_problems_are_found(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for broken in (text.replace("## Contact", "## Hello"), text.replace("## About\n", "## About\n" + "word " * 81),
                       text + '<img src="assets/none.png" alt="A missing picture">', text + '<img src="assets/banner-static.png">',
                       text + '<img src="https://x.example/a.png" alt="A remote picture">'):
            self.assertTrue(readme.check_readme(broken, ROOT))

    def test_images(self):
        for path in (path for path in (ROOT / "assets").rglob("*") if path.is_file()):
            self.assertEqual(readme.check_image(path), [])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.svg"
            path.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"><title>x</title><script/></svg>')
            self.assertTrue(readme.check_image(path))

    def test_secrets_and_addresses_are_found(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "a.txt").write_text("sk-or-v1-" + "0" * 40)
            (root / "b.txt").write_text("someone" + "@" + "mail.test")
            self.assertEqual(len(readme.check_privacy(root, ["a.txt", "b.txt"])), 2)

    def test_data_files_are_consistent(self):
        projects = json.loads((ROOT / "data" / "projects.json").read_text(encoding="utf-8"))
        for project in projects:
            self.assertTrue({"name", "status", "summary", "problem", "built", "stack"} <= set(project))
            self.assertTrue(project.get("demo") or project.get("repository"))
            if project.get("image"):
                self.assertIn("demo", project)


if __name__ == "__main__":
    unittest.main()
