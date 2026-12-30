"""ePiframe plugin template (Plugin API v2: ePiframe 2.0; tiles and schedules: 2.4).

Documentation, examples and a tutorial:
https://github.com/MikeGawi/ePiframe_plugin/blob/master/docs/SETUP.md

Every method below except the metadata is optional: override only what the
plugin needs - ePiframe calls only the methods a plugin overrides.
"""

from epiframe.config.property import ConfigProperty
from epiframe.plugins.base import Plugin as PluginBase

# Imports used by the commented examples below:
# from epiframe.config.property import PropertyType
# from datetime import date, datetime, timedelta
# from pathlib import Path
# from epiframe.photos.model import Photo
# from epiframe.plugins.base import PhotoFile
# from epiframe.plugins.schedule import Schedule  # ePiframe 2.4
# from epiframe.tiles import names  # ePiframe 2.4
# from epiframe.tiles.model import Tile, TileSize  # ePiframe 2.4
# from epiframe.tiles.model import TileKind, TileOption  # ePiframe 2.7
# from epiframe.tiles.paint import Painter  # ePiframe 2.4
# from epiframe.tiles.theme import Ink  # ePiframe 2.4


class Plugin(PluginBase):
    # ----------------------------------------------------------------- metadata
    # shown in the ePiframe WebUI (Plugins) and in the logs; name is required
    name = "Plugin Name"
    author = "Author Name"
    description = "One sentence about what this plugin does"
    site = "Plugin site URL and documentation"
    info = "Additional info, license, etc."
    # the oldest ePiframe the plugin works with, as in the catalog ("epiframe"):
    # "2.4" for tiles and schedules; an older ePiframe (from 2.4 on) doesn't load
    # the plugin and tells the user to update
    requires = "2.0"

    # Available everywhere in the plugin:
    #   self.config         - this plugin's config.cfg: self.config.get("entry"),
    #                         self.config.getint("entry")
    #   self.global_config  - ePiframe's config.cfg (read only), e.g.
    #                         self.global_config.get("convert_bin_path")
    #   self.logger         - logging.Logger: self.logger.info("text"),
    #                         self.logger.warning(...), self.logger.error(...)
    #   self.path           - pathlib.Path of the plugin folder (files, fonts...)
    #   self.source         - name of this plugin's photo source ("plugin:<folder>")

    # ------------------------------------------------------------ configuration

    def settings(self) -> list[ConfigProperty]:
        # The entries of config.cfg / default/config.default that need validation
        # (types, ranges, possible values, dependencies). They are also used to
        # render the plugin settings in the WebUI. Entries of the default file
        # that are not listed here are plain text values.
        return [
            *super().settings(),  # is_enabled - required, keep it
            # every entry listed here must be in default/config.default too:
            # ConfigProperty("example_number", PropertyType.INTEGER, min_value=1),
            # ConfigProperty("text_that_can_be_empty", not_empty=False),
            # ConfigProperty("used_only_when_enabled", dependency="is_enabled"),
            # ConfigProperty(
            #     "used_only_for_a_value",
            #     dependency="mode",
            #     dependency_value="advanced",
            # ),
            # ConfigProperty("position", PropertyType.INTEGER, possible=[0, 1, 2, 3]),
            # ConfigProperty("color", possible=["white", "black"]),
            # ConfigProperty("ratio", PropertyType.FLOAT, min_value=0.0, max_value=1.0),
            # ConfigProperty("photos_folder", PropertyType.FILE),  # must exist
            # ConfigProperty("ids", PropertyType.INT_LIST, delimiter=","),
            # ConfigProperty("names", PropertyType.STRING_LIST, delimiter=","),
            # ConfigProperty("token", PropertyType.PASSWORD),  # masked in the WebUI
            # ConfigProperty("address", check=my_check_function),  # raises on error
        ]

    # Renamed entries of older plugin versions (old config.cfg files keep working):
    # LEGACY = (LegacyEntry("old_name", "new_name", convert_function),)
    # (from epiframe.config.base import LegacyEntry)

    # ------------------------------------------------------------- photo source
    # A new photo source: e.g. a photo hosting site, a synced remote folder.
    # ePiframe keeps all photos in its photo index (sorting, filtering, random
    # pick) - the plugin only lists them and fetches the one picked for display.

    # def source_photos(self) -> list[Photo]:
    #     # All photos of the source: Photo(id, self.source, created).
    #     # id identifies the photo in the source (a path, an URL, a remote id),
    #     # created is a datetime (used for sorting and date filters).
    #     # Called on every refresh - the photo index stores only the changes.
    #     folder = Path(self.config.get("photos_folder"))
    #     photos = []
    #     for path in sorted(folder.glob("*.jpg")):
    #         created = datetime.fromtimestamp(path.stat().st_mtime)
    #         photos.append(Photo(str(path), self.source, created))
    #     return photos

    # def fetch_photo(self, photo: Photo, directory: Path, name: str) -> Path:
    #     # Put the file of the picked photo into directory as name + extension
    #     # and return its path, e.g. download it. Not needed when photo.id is a
    #     # local file path: ePiframe copies that file itself.
    #     from epiframe.core.network import download_file
    #     return download_file(photo.id, directory / f"{name}.jpg", timeout=30)

    # --------------------------------------------------------- photo processing
    # photo is a PhotoFile: photo.path (the file to edit in place), photo.photo
    # (the Photo from the index, None for the test-convert/convert commands),
    # photo.width / photo.height (display size), photo.horizontal and
    # photo.rotation (vertical frames store the photo turned), photo.image_magick
    # (ImageMagick runner: .run([...]), .size(file), .image_format(file)).

    # def preprocess_photo(self, photo: PhotoFile) -> None:
    #     # The original photo, before ePiframe converts it for the display:
    #     # e.g. photo filters, effects. Mind the Raspberry Pi Zero: big photos
    #     # are slow to process.
    #     photo.image_magick.run([str(photo.path), "-paint", "3", str(photo.path)])

    # def postprocess_photo(self, photo: PhotoFile) -> None:
    #     # The converted photo, just before it is shown: e.g. text, frames.
    #     # It is already in the display size and colors (maybe black & white).
    #     from PIL import Image, ImageDraw
    #     with Image.open(photo.path) as source:
    #         image = source.copy()
    #     ImageDraw.Draw(image).text((10, 10), "Hello!", fill=0)
    #     image.save(photo.path)

    # -------------------------------------------------------------- tiles (2.4)
    # A tile in the grid on the photo, like a widget of a phone's home screen.
    # The user picks one of the sizes and its place on the Tiles page of the
    # WebUI; the plugin draws what fits that size. Set requires = "2.4".

    # def tile_sizes(self) -> list[TileSize]:
    #     # small (1 cell), wide (2x1), large (2x2), strip (a whole edge: the
    #     # photo is fitted into the rest of the display), cells (any rectangle
    #     # the user chooses; ePiframe 2.6: lay it out by tile.cells)
    #     return [TileSize.SMALL, TileSize.WIDE, TileSize.CELLS]

    # def draw_tile(self, tile: Tile) -> None:
    #     # tile.image is the tile's part of the photo (RGB): draw on it in place.
    #     # The Painter draws in the user's theme and the display's colors, with
    #     # texts that stay readable (shortened with "…", never too small).
    #     paint = Painter(tile)
    #     paint.card()  # the background: a card, or none with the clear theme
    #     left, top, right, bottom = paint.inner  # without the padding
    #     today = date.today()
    #     day = names.day_label(today, today, tile.language)  # "Today", "Dzisiaj"
    #     if tile.size is TileSize.SMALL:
    #         paint.fit((left, top, right, bottom), "12:34", bold=True)
    #     else:
    #         paint.fit((left, top, right, top + paint.scaled(0.4)), day, bold=True)
    #         paint.text((left, bottom), "next: 18:00", paint.scaled(0.2),
    #                    ink=Ink.MUTED, anchor="lb")

    # def tile_kinds(self) -> list[TileKind]:
    #     # ePiframe 2.7 (requires = "2.7"), instead of tile_sizes: several kinds
    #     # of tile, each placed on its own; draw_tile gets tile.kind. A kind
    #     # with options can be placed more than once, each tile with its values
    #     # in tile.settings (e.g. tile.settings["template"]).
    #     return [
    #         TileKind("today", "Today", [TileSize.SMALL, TileSize.CELLS]),
    #         TileKind("text", "Text", [TileSize.WIDE, TileSize.CELLS], [
    #             TileOption("template", "Template", "Hello", lines=True),
    #         ]),
    #     ]

    # ------------------------------------------------------ new data (2.4)
    # New data between photo changes, e.g. the next events of a calendar: the
    # service calls refresh at the times of schedule (and once at its start);
    # when it returns True, the overlays (postprocess_photo, the tiles) are put
    # on the photo again, without a new photo. Set requires = "2.4".

    # def schedule(self) -> Schedule | None:
    #     # every= (at least a minute) and/or at= times of the day: "7:00",
    #     # "sunrise", "sunset-0:30"; None: no refreshes (e.g. turned off)
    #     return Schedule(every=timedelta(minutes=30))

    # def refresh(self, frame) -> bool:
    #     # runs in the service: get the data, keep it in a file of the plugin
    #     # folder (the drawing runs in another process), say if it changed
    #     data = self.path / "data.json"
    #     new = '{"next": "18:00"}'  # e.g. downloaded
    #     if data.exists() and data.read_text() == new:
    #         return False
    #     data.write_text(new)
    #     return True

    # ------------------------------------------------------------- WebUI, API
    # (imports: from epiframe.web.api import api, from epiframe.web.extensions
    # import Action, Route, from dataclasses import dataclass)

    # @api("Hello", response=Hello)  # Hello: a dataclass, answered as JSON
    # def hello(self) -> Hello:
    #     # login, parameters (query=, path=, form=) and the OpenAPI document
    #     # come from @api; see docs/TUTORIAL.md step 5
    #     return Hello(f"Hello from {self.name}!")

    # def extend_api(self, frame) -> list[Route]:
    #     # new REST API endpoints, only under /api/
    #     return [Route("/api/hello", self.hello)]

    # def add_action(self, frame) -> list[Action]:
    #     # WebUI Tools buttons, also run with /api/action=<id>
    #     return [Action("hello", "Say Hello", self.say_hello, "bi bi-chat")]

    # ----------------------------------------------------------- service thread

    # def service_thread(self, frame, stop) -> None:
    #     # runs once in the background of the ePiframe service; return when the
    #     # service stops (stop is a threading.Event), e.g. check every minute:
    #     while not stop.wait(60):
    #         self.logger.info(f"Next photo {frame.next_update_text()}")

    # ---------------------------------------------------------------- WebUI pages
    # (imports: from flask import Blueprint, render_template, from
    # epiframe.web.extensions import MenuEntry, Website)

    # def add_website(self, frame) -> list[Website]:
    #     # new WebUI pages (a Flask blueprint) and their menu entries; the WebUI
    #     # asks for the login on them. Templates go to templates/<plugin_name>/
    #     # and extend "base.html" (see docs/TUTORIAL.md step 6)
    #     page = Blueprint("my_plugin", __name__, template_folder="templates")
    #     page.add_url_rule(
    #         "/my_plugin",
    #         view_func=lambda: render_template("my_plugin/page.html", plugin=self),
    #     )
    #     menu = [MenuEntry("My Plugin", "/my_plugin", "my-plugin-menu", "bi bi-star")]
    #     return [Website(page, menu)]
