"""The ePiSync WebUI page (Step 6 of the tutorial)."""

from typing import TYPE_CHECKING

from flask import Blueprint, render_template

if TYPE_CHECKING:  # only for the type hint: _plugin.py imports this file
    from ._plugin import Plugin


def show_page(plugin: "Plugin") -> Blueprint:
    """The page blueprint; its view has the plugin (settings, synced files)."""
    page = Blueprint("episync", __name__, template_folder="templates")

    @page.route("/episync")  # the URL of the page; the WebUI asks for the login
    def show() -> str:
        return render_template(
            "episync/show.html",
            number=len(plugin.synced_files()),
            width=plugin.config.getint("thumb_width"),
            height=plugin.config.getint("thumb_height"),
        )

    return page
