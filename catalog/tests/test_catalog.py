"""Tests of catalog/catalog.py (python3 -m unittest discover -s catalog/tests)."""

import copy
import io
import json
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import catalog

PLUGIN = {
    "name": "my_plugin",
    "url": "https://github.com/me/my_plugin",
    "author": "me",
    "author_url": "https://github.com/me",
    "description": "Does | things <b>",
    "types": ["overlay", "action"],
    "services": [
        {"name": "Free API", "url": "https://free.example", "key": False, "paid": False},
        {"name": "Paid API", "url": "https://paid.example", "key": True, "paid": True},
    ],
    "epiframe": "2.1",
}
README = "# Title\n\n# Plugins list\n\n<!-- plugins:start -->\nold\n<!-- plugins:end -->\n\nAfter\n"


def plugin(**changes):
    entry = copy.deepcopy(PLUGIN)
    for key, value in changes.items():
        if value is None:
            entry.pop(key)
        else:
            entry[key] = value
    return entry


class Files(unittest.TestCase):
    """Runs against a temporary catalog and README."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.catalog = self.root / "plugins.json"
        self.readme = self.root / "README.md"
        self.site = self.root / "site"
        self.site.mkdir()
        (self.site / "index.html").write_text("page")
        for name, path in (("CATALOG", self.catalog), ("README", self.readme), ("SITE", self.site)):
            patcher = mock.patch.object(catalog, name, path)
            patcher.start()
            self.addCleanup(patcher.stop)

    def write(self, plugins, readme=README):
        self.catalog.write_text(json.dumps({"plugins": plugins}))
        self.readme.write_text(readme)

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = catalog.main(list(argv))
        return code, out.getvalue(), err.getvalue()


class LoadTest(Files):
    def test_valid(self):
        self.write([PLUGIN, plugin(name="other", author_url=None, services=[])])
        self.assertEqual([entry["name"] for entry in catalog.load(self.catalog)], ["my_plugin", "other"])

    def test_not_json(self):
        self.catalog.write_text("{")
        with self.assertRaisesRegex(catalog.CatalogError, "plugins.json"):
            catalog.load(self.catalog)

    def test_missing_file(self):
        with self.assertRaises(catalog.CatalogError):
            catalog.load(self.root / "nothing.json")

    def test_no_list(self):
        for data in ([], {"plugins": {}}):
            self.catalog.write_text(json.dumps(data))
            with self.assertRaisesRegex(catalog.CatalogError, "expected"):
                catalog.load(self.catalog)

    def test_twice(self):
        self.write([PLUGIN, PLUGIN])
        with self.assertRaisesRegex(catalog.CatalogError, "my_plugin: listed twice"):
            catalog.load(self.catalog)

    def test_every_problem_listed(self):
        self.write([plugin(url="http://x"), "text"])
        with self.assertRaises(catalog.CatalogError) as raised:
            catalog.load(self.catalog)
        self.assertEqual(
            str(raised.exception).splitlines(),
            ["plugin 1: url must be an https:// address", "plugin 2: not an object"],
        )


class ProblemsTest(unittest.TestCase):
    def assertProblem(self, entry, text):
        problems = catalog.plugin_problems(entry)
        self.assertTrue(any(text in problem for problem in problems), problems)

    def test_fine(self):
        self.assertEqual(catalog.plugin_problems(PLUGIN), [])

    def test_missing_and_unknown(self):
        self.assertProblem(plugin(description=None), "missing description")
        self.assertProblem(plugin(hooks=["x"]), "unknown entry hooks")

    def test_texts(self):
        self.assertProblem(plugin(author=" "), "author must be a non-empty text")
        self.assertProblem(plugin(name=3), "name must be a non-empty text")
        self.assertProblem(plugin(name="my-plugin"), "folder name")
        self.assertProblem(plugin(author_url="https://a b"), "author_url must be")

    def test_version(self):
        for version in ("2", "2.0.1", "v2.0"):
            self.assertProblem(plugin(epiframe=version), "MAJOR.MINOR")

    def test_types(self):
        self.assertProblem(plugin(types=[]), "non-empty list")
        self.assertProblem(plugin(types="overlay"), "non-empty list")
        self.assertProblem(plugin(types=["overlay", "magic"]), "unknown type 'magic'")
        self.assertProblem(plugin(types=[["overlay"]]), "unknown type")
        self.assertProblem(plugin(types=["overlay", "overlay"]), "listed twice")

    def test_services(self):
        good = PLUGIN["services"][0]
        self.assertProblem(plugin(services={}), "services must be a list")
        self.assertProblem(plugin(services=["api"]), "service 1 must have exactly")
        self.assertProblem(plugin(services=[{**good, "free": True}]), "must have exactly")
        self.assertProblem(plugin(services=[{**good, "url": "ftp://x"}]), "needs a name and an https:// url")
        self.assertProblem(plugin(services=[good, {**good, "paid": "no"}]), "service 2: key and paid")


class TableTest(unittest.TestCase):
    def test_rows(self):
        lines = catalog.table([PLUGIN, plugin(author_url=None, services=[], types=["effect"])]).splitlines()
        self.assertEqual(lines[0], "| Plugin | Author | Description | Type | External services | ePiframe |")
        self.assertEqual(
            lines[2],
            "| [my_plugin](https://github.com/me/my_plugin) | [me](https://github.com/me) | Does \\| things \\<b\\>"
            " | Overlay, Action | [Free API](https://free.example) (free)<br>[Paid API](https://paid.example)"
            " (paid, API key) | 2.1+ |",
        )
        self.assertEqual(lines[3].split(" | ")[1:5], ["me", "Does \\| things \\<b\\>", "Photo effect", "None"])

    def test_markers_missing(self):
        with self.assertRaisesRegex(catalog.CatalogError, "markers"):
            catalog.with_table("<!-- plugins:end --> <!-- plugins:start -->", [])

    def test_js_knows_every_type(self):
        script = (Path(catalog.__file__).parent / "site" / "plugins.js").read_text()
        block = re.search(r"const TYPES = \{(.*?)\};", script, re.DOTALL).group(1)
        self.assertEqual(dict(re.findall(r'(\w+): "([^"]+)"', block)), catalog.TYPES)


class MainTest(Files):
    def test_update(self):
        self.write([PLUGIN])
        code, out, _ = self.run_main()
        self.assertEqual((code, out), (0, "OK: 1 plugins.\nREADME table updated.\n"))
        text = self.readme.read_text()
        self.assertIn("[my_plugin]", text)
        self.assertTrue(text.endswith("<!-- plugins:end -->\n\nAfter\n"))
        self.assertEqual(self.run_main()[:2], (0, "OK: 1 plugins.\nThe README table is up to date.\n"))
        self.assertEqual(self.run_main("--check")[:2], (0, "OK: 1 plugins.\nThe README table is up to date.\n"))

    def test_check_outdated(self):
        # plugin authors don't run the script: the table is updated after the merge
        self.write([PLUGIN])
        code, out, _ = self.run_main("--check")
        self.assertEqual(code, 0)
        self.assertIn("updated automatically after the merge", out)
        self.assertEqual(self.readme.read_text(), README)

    def test_invalid(self):
        for option in ([], ["--check"], ["--build", str(self.root / "out")]):
            self.write([plugin(types=[])])
            code, _, err = self.run_main(*option)
            self.assertEqual(code, 1)
            self.assertIn("Invalid plugin catalog", err)
        self.assertFalse((self.root / "out").exists())

    def test_markers_missing(self):
        self.write([PLUGIN], readme="no table")
        self.assertEqual(self.run_main("--check")[0], 1)

    def test_build(self):
        self.write([PLUGIN])
        code, out, _ = self.run_main("--build", str(self.root / "out"))
        self.assertEqual(code, 0)
        self.assertIn("Search page written", out)
        self.assertEqual(self.readme.read_text(), README)  # not touched
        self.assertEqual((self.root / "out" / "index.html").read_text(), "page")
        self.assertEqual(json.loads((self.root / "out" / "plugins.json").read_text())["plugins"], [PLUGIN])

    def test_serve(self):
        self.write([PLUGIN])
        with mock.patch.object(catalog, "serve") as serve:
            self.assertEqual(self.run_main("--serve")[0], 0)
        serve.assert_called_once_with()
        self.assertEqual(self.readme.read_text(), README)


class RepositoryTest(unittest.TestCase):
    """The real catalog of this repository (its README table may wait for the merge)."""

    def test_catalog(self):
        plugins = catalog.load()
        readme = catalog.README.read_text(encoding="utf-8")
        self.assertIn("[" + plugins[0]["name"] + "]", catalog.with_table(readme, plugins))


if __name__ == "__main__":
    unittest.main()
