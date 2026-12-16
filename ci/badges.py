#!/usr/bin/env python3
"""The README badges of a plugin (SVG), made by the plugin workflow.

``.github/workflows/plugin-ci.yml`` runs it in the ePiframe environment (it has
genbadge) after the checks, on a push to the default branch, and pushes the files
to the ``badges`` branch of the plugin::

    python badges.py --plugin <folder> --junit junit.xml --coverage coverage.xml \
        --ruff success --mypy failure --out badges

Badges: tests (passed / all), coverage (lines and branches), ruff, mypy and
epiframe (the oldest ePiframe of ``requires``, e.g. "2.4+").
"""

import argparse
import ast
import sys
import xml.etree.ElementTree as ElementTree
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

PASSED = "brightgreen"
FAILED = "red"
INFO = "blue"
# coverage percent from: the color (the highest that applies)
COVERAGE_COLORS = (
    (95, "brightgreen"),
    (90, "green"),
    (80, "yellowgreen"),
    (70, "yellow"),
    (60, "orange"),
)


@dataclass(frozen=True)
class Badge:
    name: str  # the file: <name>.svg
    left: str
    right: str
    color: str


def tests_badge(junit: Path) -> Badge:
    """``tests: 78 passed`` or ``tests: 2 failed`` (of a JUnit XML report)."""
    root = ElementTree.parse(junit).getroot()  # noqa: S314 (our own pytest report)
    suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
    count = {
        key: sum(int(suite.get(key, 0)) for suite in suites)
        for key in ("tests", "failures", "errors", "skipped")
    }
    failed = count["failures"] + count["errors"]
    if failed:
        return Badge("tests", "tests", f"{failed} failed", FAILED)
    return Badge("tests", "tests", f"{count['tests'] - count['skipped']} passed", PASSED)


def coverage_badge(report: Path) -> Badge:
    """``coverage: 87%`` (lines and branches of a Cobertura XML report)."""
    root = ElementTree.parse(report).getroot()  # noqa: S314 (our own coverage report)
    lines = int(root.get("lines-valid", 0)) + int(root.get("branches-valid", 0))
    covered = int(root.get("lines-covered", 0)) + int(root.get("branches-covered", 0))
    percent = 100 * covered / lines if lines else 100.0
    color = next((c for limit, c in COVERAGE_COLORS if percent >= limit), FAILED)
    return Badge("coverage", "coverage", f"{int(percent)}%", color)


def check_badge(name: str, outcome: str) -> Badge:
    """``ruff: passing`` for the outcome ``success`` of its step, else failing."""
    passing = outcome == "success"
    return Badge(name, name, "passing" if passing else "failing", PASSED if passing else FAILED)


def requires(plugin_file: Path) -> str:
    """``requires`` of the class ``Plugin`` in ``_plugin.py`` (empty: none)."""
    tree = ast.parse(plugin_file.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "Plugin":
            for item in node.body:
                if (
                    isinstance(item, ast.Assign)
                    and any(isinstance(t, ast.Name) and t.id == "requires" for t in item.targets)
                    and isinstance(item.value, ast.Constant)
                ):
                    return str(item.value.value)
    return ""


def epiframe_badge(plugin_file: Path) -> Badge:
    """``ePiframe: 2.4+`` (``2.0+`` without ``requires``: Plugin API v2)."""
    return Badge("epiframe", "ePiframe", f"{requires(plugin_file) or '2.0'}+", INFO)


def badges(arguments: argparse.Namespace) -> list[Badge]:
    return [
        tests_badge(arguments.junit),
        coverage_badge(arguments.coverage),
        check_badge("ruff", arguments.ruff),
        check_badge("mypy", arguments.mypy),
        epiframe_badge(arguments.plugin / "_plugin.py"),
    ]


def write(found: Sequence[Badge], folder: Path) -> None:
    from genbadge import Badge as Svg  # noqa: PLC0415 - in the ePiframe environment only

    folder.mkdir(parents=True, exist_ok=True)
    for badge in found:
        svg = Svg(left_txt=badge.left, right_txt=badge.right, color=badge.color)
        svg.write_to(str(folder / f"{badge.name}.svg"), use_shields=False)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--plugin", type=Path, required=True, help="the plugin folder")
    parser.add_argument("--junit", type=Path, required=True)
    parser.add_argument("--coverage", type=Path, required=True)
    parser.add_argument("--ruff", default="success", help="the outcome of its step")
    parser.add_argument("--mypy", default="success", help="the outcome of its step")
    parser.add_argument("--out", type=Path, default=Path("badges"))
    arguments = parser.parse_args(argv)
    write(badges(arguments), arguments.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
