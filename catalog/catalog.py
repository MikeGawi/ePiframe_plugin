"""The ePiframe plugin catalog: checks catalog/plugins.json and writes the
"Plugins list" table of README.md from it.

    python3 catalog/catalog.py              # check the JSON, update the README table
    python3 catalog/catalog.py --check      # check the JSON only, change nothing
    python3 catalog/catalog.py --build DIR  # check the JSON, put the search page into DIR (GitHub Pages)
    python3 catalog/catalog.py --serve      # check the JSON, preview the search page on http://localhost:8000/

Plugin authors only edit plugins.json: after a merge into master the catalog
workflow runs this script and commits the updated README table.

Only the Python standard library is used.
"""

import argparse
import functools
import http.server
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog" / "plugins.json"
README = ROOT / "README.md"
SITE = ROOT / "catalog" / "site"
START = "<!-- plugins:start -->"
END = "<!-- plugins:end -->"

TYPES = {
    "overlay": "Overlay",  # draws on the converted photo
    "tile": "Tile",  # draws a tile in the grid on the photo (ePiframe 2.4)
    "effect": "Photo effect",  # changes the photo before the conversion
    "source": "Photo source",  # brings photos from somewhere new
    "website": "Website",  # adds WebUI pages
    "action": "Action",  # adds WebUI Tools buttons
    "api": "API",  # adds REST API endpoints
    "thread": "Service thread",  # runs in the background of the service
}
REQUIRED = ("name", "url", "author", "description", "types", "services", "epiframe")
OPTIONAL = ("author_url",)
SERVICE_KEYS = ("name", "url", "key", "paid")
VERSION = re.compile(r"\d+\.\d+")
NAME = re.compile(r"[A-Za-z0-9_]+")  # the plugin folder name


class CatalogError(Exception):
    """plugins.json is not valid; the message lists every problem."""


def load(path: Path | None = None) -> list[dict[str, Any]]:
    """The plugins of ``path`` (default: the catalog), checked."""
    path = path or CATALOG
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise CatalogError(f"{path.name}: {error}") from error
    plugins = data.get("plugins") if isinstance(data, dict) else None
    if not isinstance(plugins, list):
        raise CatalogError(f'{path.name}: expected {{"plugins": [...]}}')
    problems = [
        f"plugin {index + 1}: {problem}" for index, plugin in enumerate(plugins) for problem in plugin_problems(plugin)
    ]
    names = [plugin["name"] for plugin in plugins if isinstance(plugin, dict) and _text(plugin.get("name"))]
    problems += [f"{name}: listed twice" for name in sorted(set(names)) if names.count(name) > 1]
    if problems:
        raise CatalogError("\n".join(problems))
    return plugins


def plugin_problems(plugin: Any) -> list[str]:
    """What is wrong with one entry (empty when it is fine)."""
    if not isinstance(plugin, dict):
        return ["not an object"]
    problems = [f"missing {key}" for key in REQUIRED if key not in plugin]
    problems += [f"unknown entry {key}" for key in plugin if key not in REQUIRED + OPTIONAL]
    for key in ("name", "author", "description", "epiframe"):
        if key in plugin and not _text(plugin[key]):
            problems.append(f"{key} must be a non-empty text")
    if _text(plugin.get("name")) and not NAME.fullmatch(plugin["name"]):
        problems.append("name must be the plugin folder name: letters, digits and _ only")
    for key in ("url", "author_url"):
        if key in plugin and not _url(plugin[key]):
            problems.append(f"{key} must be an https:// address")
    if _text(plugin.get("epiframe")) and not VERSION.fullmatch(plugin["epiframe"]):
        problems.append("epiframe must be the minimal version as MAJOR.MINOR, e.g. 2.0")
    problems += _types_problems(plugin.get("types", []))
    problems += _services_problems(plugin.get("services", []))
    return problems


def _types_problems(types: Any) -> list[str]:
    if not isinstance(types, list) or not types:
        return [f"types must be a non-empty list of: {', '.join(TYPES)}"]
    problems = [
        f"unknown type {kind!r} (one of: {', '.join(TYPES)})"
        for kind in types
        if not (isinstance(kind, str) and kind in TYPES)
    ]
    if len(set(map(str, types))) != len(types):
        problems.append("a type is listed twice")
    return problems


def _services_problems(services: Any) -> list[str]:
    if not isinstance(services, list):
        return ["services must be a list (empty when the plugin uses none)"]
    problems = []
    for number, service in enumerate(services, 1):
        if not isinstance(service, dict) or set(service) != set(SERVICE_KEYS):
            problems.append(f"service {number} must have exactly: {', '.join(SERVICE_KEYS)}")
            continue
        if not _text(service["name"]) or not _url(service["url"]):
            problems.append(f"service {number} needs a name and an https:// url")
        if not isinstance(service["key"], bool) or not isinstance(service["paid"], bool):
            problems.append(f"service {number}: key and paid must be true or false")
    return problems


def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _url(value: Any) -> bool:
    return isinstance(value, str) and value.startswith("https://") and " " not in value


# ---------------------------------------------------------------- the table


def table(plugins: list[dict[str, Any]]) -> str:
    """The Markdown table of the README."""
    rows = [
        "| Plugin | Author | Description | Type | External services | ePiframe |",
        "|--------|--------|-------------|------|-------------------|----------|",
    ]
    for plugin in plugins:
        author = _cell(plugin["author"])
        if "author_url" in plugin:
            author = f"[{author}]({plugin['author_url']})"
        cells = (
            f"[{_cell(plugin['name'])}]({plugin['url']})",
            author,
            _cell(plugin["description"]),
            ", ".join(TYPES[kind] for kind in plugin["types"]),
            "<br>".join(service_text(service) for service in plugin["services"]) or "None",
            f"{plugin['epiframe']}+",
        )
        rows.append("| " + " | ".join(cells) + " |")
    return "\n".join(rows)


def service_text(service: dict[str, Any]) -> str:
    terms = ("paid" if service["paid"] else "free") + (", API key" if service["key"] else "")
    return f"[{_cell(service['name'])}]({service['url']}) ({terms})"


def _cell(text: str) -> str:
    """Text safe inside a Markdown table cell and link label."""
    text = " ".join(text.split()).replace("|", "\\|")
    return re.sub(r"([\[\]<>])", r"\\\1", text)


def with_table(readme: str, plugins: list[dict[str, Any]]) -> str:
    """``readme`` with the table between the markers replaced."""
    start, end = readme.find(START), readme.find(END)
    if start < 0 or end < start:
        raise CatalogError(f"README.md: the markers {START} and {END} are missing")
    return readme[: start + len(START)] + "\n" + table(plugins) + "\n" + readme[end:]


def build(target: Path) -> None:
    """The search page with the catalog in ``target`` (created)."""
    shutil.copytree(SITE, target, dirs_exist_ok=True)
    shutil.copy2(CATALOG, target / CATALOG.name)


def serve(port: int = 8000) -> None:  # pragma: no cover - a blocking local preview
    with tempfile.TemporaryDirectory() as folder:
        build(Path(folder))
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=folder)
        with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
            print(f"Plugin search page: http://localhost:{port}/ (Ctrl+C stops)")
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--check", action="store_true", help="only check the JSON, change nothing")
    actions.add_argument("--build", type=Path, metavar="DIR", help="put the search page into DIR")
    actions.add_argument("--serve", action="store_true", help="preview the search page locally")
    arguments = parser.parse_args(argv)
    try:
        plugins = load()
        readme = README.read_text(encoding="utf-8")
        updated = with_table(readme, plugins)
    except CatalogError as error:
        print(f"Invalid plugin catalog:\n{error}", file=sys.stderr)
        return 1
    print(f"OK: {len(plugins)} plugins.")
    if arguments.build:
        build(arguments.build)
        print(f"Search page written to {arguments.build}")
    elif arguments.serve:
        serve()
    elif updated == readme:
        print("The README table is up to date.")
    elif arguments.check:
        print("The README table differs: it is updated automatically after the merge into master.")
    else:
        README.write_text(updated, encoding="utf-8")
        print("README table updated.")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
