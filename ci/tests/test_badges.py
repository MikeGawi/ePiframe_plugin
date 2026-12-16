"""Tests of ci/badges.py (python3 -m unittest discover -s ci/tests)."""

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import badges

JUNIT = """<?xml version="1.0"?>
<testsuites><testsuite tests="10" failures="{failures}" errors="{errors}" skipped="2"/>
<testsuite tests="5" failures="0" errors="0" skipped="0"/></testsuites>"""
COVERAGE = """<?xml version="1.0"?>
<coverage lines-valid="{lines}" lines-covered="{covered}" branches-valid="20"
 branches-covered="20"/>"""
PLUGIN = """
from epiframe.plugins.base import Plugin as PluginBase

requires = "9.9"  # not of the class


class Other:
    requires = "1.0"


class Plugin(PluginBase):
    name = "Sample"
    count: int = 1
    requires = "2.4"
"""


class Folder(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)

    def file(self, name: str, text: str) -> Path:
        path = self.folder / name
        path.write_text(text, encoding="utf-8")
        return path


class TestsBadge(Folder):
    def test_passed(self) -> None:
        report = self.file("junit.xml", JUNIT.format(failures=0, errors=0))
        self.assertEqual(
            badges.tests_badge(report),
            badges.Badge("tests", "tests", "13 passed", badges.PASSED),
        )

    def test_failed(self) -> None:
        report = self.file("junit.xml", JUNIT.format(failures=1, errors=2))
        self.assertEqual(badges.tests_badge(report).right, "3 failed")
        self.assertEqual(badges.tests_badge(report).color, badges.FAILED)

    def test_one_suite(self) -> None:
        report = self.file("junit.xml", '<testsuite tests="4" failures="0" errors="0"/>')
        self.assertEqual(badges.tests_badge(report).right, "4 passed")


class CoverageBadge(Folder):
    def check(self, lines: int, covered: int, text: str, color: str) -> None:
        report = self.file("coverage.xml", COVERAGE.format(lines=lines, covered=covered))
        self.assertEqual(
            badges.coverage_badge(report),
            badges.Badge("coverage", "coverage", text, color),
        )

    def test_colors(self) -> None:
        self.check(80, 80, "100%", "brightgreen")
        self.check(80, 70, "90%", "green")
        self.check(80, 60, "80%", "yellowgreen")
        self.check(80, 30, "50%", badges.FAILED)

    def test_nothing_to_cover(self) -> None:
        report = self.file("coverage.xml", "<coverage/>")
        self.assertEqual(badges.coverage_badge(report).right, "100%")


class OtherBadges(Folder):
    def test_checks(self) -> None:
        self.assertEqual(
            badges.check_badge("ruff", "success"),
            badges.Badge("ruff", "ruff", "passing", badges.PASSED),
        )
        self.assertEqual(badges.check_badge("mypy", "failure").right, "failing")

    def test_requires(self) -> None:
        plugin = self.file("_plugin.py", PLUGIN)
        self.assertEqual(
            badges.epiframe_badge(plugin),
            badges.Badge("epiframe", "ePiframe", "2.4+", badges.INFO),
        )

    def test_without_requires(self) -> None:
        plugin = self.file("_plugin.py", "class Plugin:\n    name = 'x'\n")
        self.assertEqual(badges.epiframe_badge(plugin).right, "2.0+")


class Main(Folder):
    def test_all_badges_written(self) -> None:
        self.file("junit.xml", JUNIT.format(failures=0, errors=0))
        self.file("coverage.xml", COVERAGE.format(lines=10, covered=10))
        self.file("_plugin.py", PLUGIN)
        written: list[badges.Badge] = []

        def write(found: list[badges.Badge], folder: Path) -> None:
            written.extend(found)
            self.assertEqual(folder, self.folder / "out")

        argv = ["--plugin", str(self.folder), "--junit", str(self.folder / "junit.xml")]
        argv += ["--coverage", str(self.folder / "coverage.xml"), "--mypy", "failure"]
        argv += ["--out", str(self.folder / "out")]
        with mock.patch.object(badges, "write", write):
            self.assertEqual(badges.main(argv), 0)

        self.assertEqual(
            [(badge.name, badge.right) for badge in written],
            [
                ("tests", "13 passed"),
                ("coverage", "100%"),
                ("ruff", "passing"),
                ("mypy", "failing"),
                ("epiframe", "2.4+"),
            ],
        )

    @unittest.skipUnless(importlib.util.find_spec("genbadge"), "genbadge not installed")
    def test_svg_files(self) -> None:
        badges.write([badges.Badge("ruff", "ruff", "passing", "brightgreen")], self.folder / "b")
        self.assertIn("passing", (self.folder / "b" / "ruff.svg").read_text())


if __name__ == "__main__":
    unittest.main()
