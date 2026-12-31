<h1>ePiframe_plugin Documentation</h1>

Documentation of the **Plugin API v2** for **ePiframe 2.0** and newer (tiles and new data between photo changes:
**ePiframe 2.4**). Plugins written for ePiframe 1.x don't work with ePiframe 2.0 - see
[Migrating a 1.x plugin](#migrating-a-1x-plugin).

# Table of Contents
<!--ts-->
   * [Contribution](#contribution)
      * [Additional hints](#additional-hints)
   * [Get started](#get-started)
   * [Structure](#structure)
      * [Files](#files)
      * [The plugin class](#the-plugin-class)
      * [Minimum ePiframe version](#minimum-epiframe-version)
      * [Plugin methods overview](#plugin-methods-overview)
      * [When the methods are called](#when-the-methods-are-called)
      * [Errors](#errors)
   * [Plugin methods](#plugin-methods)
      * [Adding photo source](#adding-photo-source)
         * [Retrieving the photo file](#retrieving-the-photo-file)
      * [Photo preprocessing](#photo-preprocessing)
      * [Photo postprocessing](#photo-postprocessing)
      * [Tiles](#tiles)
         * [Drawing kit](#drawing-kit)
      * [New data between photo changes](#new-data-between-photo-changes)
      * [WebUI, API and service methods](#webui-api-and-service-methods)
      * [Sensors in Home Assistant](#sensors-in-home-assistant)
   * [Plugin helpers](#plugin-helpers)
      * [Problems](#problems)
      * [Network](#network)
      * [Google APIs](#google-apis)
      * [OAuth login](#oauth-login)
   * [Creating configuration](#creating-configuration)
      * [Configuration entries](#configuration-entries)
      * [Configuration file](#configuration-file)
      * [Renamed entries](#renamed-entries)
   * [Testing](#testing)
      * [Unit tests](#unit-tests)
      * [CI and badges](#ci-and-badges)
   * [Plugin installation](#plugin-installation)
      * [Python packages](#python-packages)
      * [Plugins execution order](#plugins-execution-order)
   * [Migrating a 1.x plugin](#migrating-a-1x-plugin)
   * [Examples](#examples)
   * [License](#license)
   * [Tutorial](#tutorial)
<!--te-->

# Contribution

Please follow these rules if you want to create your own plugin:
* Include screenshot of visual changes made by the plugin (if any)
* Add a short, one sentence, clear description what it does and put this data in the plugin class as well
* Add what external APIs/sites/modules/projects it uses and if they have limitations or price
* Include a detailed installation instruction, what needs to be installed and configured
* List the Python packages the plugin needs (other than ePiframe's own) in *requirements.txt* in the plugin folder
  ([Python packages](#python-packages))
* Add plugin details in [this table](https://github.com/MikeGawi/ePiframe_plugin#plugins-list) and create a pull request

## Additional hints

* Keep in mind that most ePiframes work on a Raspberry Pi Zero, so include information what hardware is needed if
  this setup is not enough
* Allow users to configure as many options of the plugin as possible, e.g. if the plugin puts text somewhere, allow
  the user to pick the position, color, font size, etc.
* Keep the plugin configuration backward compatible, like ePiframe does (see [Renamed entries](#renamed-entries)),
  or describe what needs to be changed manually after an update
* A plugin that needs the network should still let the frame work without it (log a warning, skip the extra)

# Get started

* Start a new project with the GitHub [*ePiframe_plugin*](https://github.com/MikeGawi/ePiframe_plugin) project
  template and give it a name - it is also the plugin folder name, so use only letters, digits and `_` (no dots,
  dashes or spaces: ePiframe imports the plugin as a Python module); delete the *catalog* folder and
  *.github/workflows/catalog.yml* in it - they only serve the plugin list of the template repository
* Inside `_plugin.py` fill in the basic data: `name`, `author`, `description`, `site`, `info`
* Override the methods the plugin needs (all of them are optional)
* Create the plugin configuration: [entries](#configuration-entries) in `settings()` and the
  [configuration file](#configuration-file)
* [Test](#testing) the plugin with ePiframe
* Add plugin details in [the table](https://github.com/MikeGawi/ePiframe_plugin#plugins-list) and create a pull
  request - it will appear on the main site

Requirements: ePiframe 2.0 or newer (Python 3.11+).

# Structure

The plugin base class is part of ePiframe (`epiframe.plugins.base.Plugin`) and the plugin class inherits from it.
ePiframe finds the plugins in its `plugins` folder, loads them and calls the plugin methods in different phases of
its work - only the methods the plugin overrides.

A plugin uses ePiframe through the `epiframe` package, e.g.:

| Module                             | What for                                                                                 |
|------------------------------------|------------------------------------------------------------------------------------------|
| `epiframe.plugins.base`            | `Plugin` (the base class), `PhotoFile` (the photo passed to the processing methods)      |
| `epiframe.config.property`         | `ConfigProperty`, `PropertyType`, `CrossCheck` - [configuration entries](#configuration-entries) |
| `epiframe.photos.model`            | `Photo(id, source, created)` - a photo of a [photo source](#adding-photo-source)          |
| `epiframe.processing.imagemagick`  | `ImageMagick` runner (`run([...])`, `size()`, `image_format()`), `ImageMagickError`      |
| `epiframe.sources.local`           | `LocalSource` - listing photo files of a folder, `create_directory`                      |
| `epiframe.core.network`            | `download_file(url, destination, timeout)` (atomic), `check_internet()`                  |
| `epiframe.core.media_types`        | `EXTENSIONS`, `TYPE_TO_EXTENSION`, `EXTENSION_TO_TYPE`, `MIME_PREFIX`                    |

Other files of the plugin are imported as `plugins.<plugin_folder>.<module>`, e.g.
`from plugins.my_plugin.helpers import something`.

## Files

```
plugins
└── plugin_name
    ├── _plugin.py
    ├── config.cfg
    ├── requirements.txt   (optional)
    ├── default
    │   └── config.default
    ├── __init__.py        (the tests and mypy: the folder is a package)
    ├── pyproject.toml     (the settings of the tests and checks)
    └── tests              (the tests, not used on the frame)
```

The `plugins` folder is in the ePiframe folder (or where the `EPIFRAME_PLUGINS_DIR` environment variable points).
*plugin_name* is the plugin folder: letters, digits and `_` only.

| File               | Description                                                                      |
|--------------------|----------------------------------------------------------------------------------|
| *_plugin.py*       | the plugin: `class Plugin(epiframe.plugins.base.Plugin)`                         |
| *config.cfg*       | plugin configuration (changed by the user)                                       |
| *config.default*   | default configuration, used to restore and validate the entries                  |
| *requirements.txt* | optional: Python packages the plugin needs ([Python packages](#python-packages)) |

Initially *config.cfg* and *config.default* should be the same. A plugin can have more files (modules, fonts,
images, templates...) - `self.path` is its folder.

## The plugin class

```python
from epiframe.config.property import ConfigProperty, PropertyType
from epiframe.plugins.base import PhotoFile
from epiframe.plugins.base import Plugin as PluginBase


class Plugin(PluginBase):
    name = "My plugin"  # required
    author = "Me"
    description = "One sentence about what this plugin does"
    site = "https://github.com/me/my_plugin"
    info = "License, used services, etc."
    requires = "2.0"  # the oldest ePiframe it works with (ePiframe 2.4+ checks it)

    def settings(self) -> list[ConfigProperty]:
        return [*super().settings(), ConfigProperty("size", PropertyType.INTEGER)]

    def postprocess_photo(self, photo: PhotoFile) -> None:
        ...
```

Available in every plugin method:

| Attribute            | Description                                                                                     |
|----------------------|-------------------------------------------------------------------------------------------------|
| `self.config`        | the plugin configuration: `self.config.get("entry")`, `self.config.getint("entry")`            |
| `self.global_config` | ePiframe configuration ([config.cfg](https://github.com/MikeGawi/ePiframe/blob/master/src/epiframe/config/config.default)), read only: `get()`, `getint()` |
| `self.logger`        | a `logging.Logger` writing to the ePiframe log: `self.logger.info("text")`, `.warning()`, `.error()` |
| `self.path`          | `pathlib.Path` of the plugin folder                                                             |
| `self.source`        | the name of the plugin's photo source (`"plugin:<plugin_folder>"`)                              |
| `self.enabled`       | the `is_enabled` entry                                                                          |

The plugin doesn't need an `__init__`. If it has one, it must call `super().__init__(context)` first.

## Minimum ePiframe version

`requires` is the oldest ePiframe the plugin works with, as `MAJOR.MINOR` (the same as `epiframe` of its
[catalog](../catalog/README.md) entry): `"2.4"` for [tiles](#tiles) and [new data](#new-data-between-photo-changes),
`"2.2"` for the safe margins of `PhotoFile`, `"2.0"` otherwise. ePiframe 2.4 and newer don't load a plugin that needs a
newer version: the log and the *Plugins* page of the WebUI say "it needs ePiframe 2.4 or newer, this is v2.3.1: update
ePiframe" instead of an error from a missing method. Older ePiframe versions ignore it.

## Plugin methods overview

Photo methods:

| Method              | Description                                                             |
|---------------------|-------------------------------------------------------------------------|
| `source_photos`     | all photos of a new photo source                                        |
| `source_changes`    | the changes of a big photo source since the last time (2.6)             |
| `fetch_photo`       | retrieving the file of the photo picked from that source                |
| `preprocess_photo`  | editing the original photo before it is converted for the display       |
| `postprocess_photo` | editing the converted photo just before it is shown                     |
| `tile_sizes`, `draw_tile` | a tile in the grid on the photo (2.4)                             |
| `tile_kinds`        | several kinds of tile instead of `tile_sizes`, with settings per tile (2.7) |
| `schedule`, `refresh` | new data between photo changes: the overlays are drawn again (2.4)     |

WebUI, API and service methods (`extend_api`, `add_action`, `add_website`, `service_thread`) are described in
[WebUI, API and service methods](#webui-api-and-service-methods), `sensors` (2.7) in
[Sensors in Home Assistant](#sensors-in-home-assistant).

The 1.x method `change_photos_list` doesn't exist anymore: ePiframe 2.0 doesn't load the whole photo list (a
library can have hundreds of thousands of photos) - sorting, filtering and picking are done in its photo index.

## When the methods are called

ePiframe runs in several processes (see
[ePiframe architecture](https://github.com/MikeGawi/ePiframe/blob/master/docs/ARCHITECTURE.md)): the service
(threads for the schedule, the WebUI, the Telegram bot), a short-lived **photo update** process for every photo
change and a process for every display refresh. Every process loads the plugins itself (the folders with
`_plugin.py`, in the order of `plugins/order.cfg`) and calls only the methods a plugin overrides, plugin after
plugin in that order.

A photo change (`epiframe prepare` started by the service, or `epiframe` / `epiframe test` by hand):

```mermaid
sequenceDiagram
    autonumber
    participant S as ePiframe service
    participant U as photo update process
    participant P as your plugin
    S->>U: start (every slide interval, or "next photo")
    U->>P: settings() - with every load of the plugins
    U->>P: source_photos() - the photos of your source
    Note over U: the photos of all sources are in the photo index:<br/>filter, pick one
    U->>P: fetch_photo(photo, directory, name) - only if it is your photo
    Note over U: auto-orientation of the original, a copy of it
    U->>P: preprocess_photo(photo) - the copy of the original
    Note over U: ImageMagick: size, colors, dithering
    U->>P: postprocess_photo(photo) - the converted photo
    U->>P: draw_tile(tile) - your tile (2.4)
    Note over U: the weather stamp
    U-->>S: the converted photo is ready
    Note over S: the service shows it on the display
```

| Method | Process | When |
|---|---|---|
| `settings` | every process that loads the plugins | with every load of the plugins |
| `source_photos` | photo update | every photo change: its result replaces the photos of your source in the index |
| `source_changes` | photo update, background indexing | the whole listing page by page in the background (nice 19), then the changes at every photo change (2.6) |
| `fetch_photo` | photo update | when a photo of your source is picked (without it the photo `id` is the file path) |
| `preprocess_photo` | photo update | before the conversion, on a copy of the original (also `epiframe test-convert`, `redisplay`) |
| `postprocess_photo` | photo update | after the conversion, before the weather stamp; also when the overlays are drawn again (2.4) |
| `tile_sizes` or `tile_kinds`, `draw_tile` | photo update, service (WebUI *Tiles* preview) | `draw_tile` after `postprocess_photo`, at every photo change and when the overlays are drawn again (2.4; `tile_kinds` 2.7) |
| `schedule`, `refresh` | service | `refresh` once at the start of the service, then at the times of `schedule` (2.4) |
| `extend_api`, `add_website` | service (WebUI thread) | once, when the WebUI starts |
| `add_action` | service | once, when the WebUI or the Telegram bot first needs the commands (2.0, 2.1: when the WebUI starts) |
| `service_thread` | service | once, from the start of the service until it stops |
| `sensors` | service (Home Assistant thread) | once, when the plugin is enabled and Home Assistant is on; the values about every minute (2.7) |

* The photo methods run in a new process for every photo change, so a changed `_plugin.py` or plugin
  configuration is used from the next photo change on.
* The WebUI and the service read `extend_api`, `add_action`, `add_website` and `service_thread` only when they
  start: after installing, enabling or changing a plugin with these methods, restart the service (`sudo systemctl
  restart ePiframe`, or *Restart Service* in the WebUI Tools).
* A photo change has a time limit (the slide interval, then it is stopped) and the frame shows the busy icon while
  it runs: keep the photo methods short and do slow work (downloads, syncing) in advance, e.g. in
  `service_thread`.

## Errors

* An error in a photo method (an exception) is logged and stops the current photo change - raise when the photo
  can't be shown correctly.
* For optional extras (e.g. a price from a web API) catch the error, log it with `self.logger.warning(...)` and
  return: the photo is shown without the extra.
* A plugin that can't be loaded (e.g. an import error, a 1.x plugin) is logged and skipped - the frame keeps working.
* An exception in `refresh`, `draw_tile` or `service_thread` is logged and shown as a problem of the plugin until
  the method works again (2.4); report your own problems too: [Problems](#problems).
* An invalid configuration value is reported by `epiframe check-config` and in the WebUI.

# Plugin methods

## Adding photo source

* **Method to override:** `source_photos(self) -> Iterable[Photo]`
* **Usage cases:** a new image hosting site, a folder synced from a cloud or another computer, etc.
* **Returns:** all photos of the source as `Photo(id, self.source, created)`
* **Current functionality of ePiframe:** a local folder and Google Drive folders

`Photo` (from `epiframe.photos.model`):

| Field     | Description                                                                                   |
|-----------|-----------------------------------------------------------------------------------------------|
| `id`      | identifies the photo within the source: a path, an URL, an id of the hosting site             |
| `source`  | always `self.source` - ePiframe uses it to find the plugin of a picked photo                  |
| `created` | `datetime` of the photo (e.g. EXIF date or file time) - used for sorting and date filtering   |

The method is called on every frame refresh. ePiframe stores the photos in its photo index and writes only the
changes (new, removed, changed photos), so returning the whole list is fine. The photos of a disabled plugin are
removed from the index.

ePiframe works only on the photo list, not on the files: only the photo picked for the display is retrieved (see
[below](#retrieving-the-photo-file)). Keep `source_photos` fast and light - it runs on a Raspberry Pi Zero; don't
download photos here.

Example (photos of a folder, with the help of ePiframe's `LocalSource`):

```python
import dataclasses

from epiframe.core.media_types import EXTENSIONS
from epiframe.photos.model import Photo
from epiframe.sources.local import LocalSource


def source_photos(self) -> list[Photo]:
    # LocalSource lists photo files (known extensions), created = file time;
    # the photos get this plugin's source name
    folder = LocalSource(self.config.get("photos_folder"), False, EXTENSIONS)
    return [dataclasses.replace(p, source=self.source) for p in folder.photos()]
```

Example (a web API):

```python
from datetime import datetime

import requests


def source_photos(self) -> list[Photo]:
    response = requests.get("https://example.com/api/photos", timeout=10)
    response.raise_for_status()  # an error stops this photo change (see the note)
    return [
        Photo(item["url"], self.source, datetime.fromisoformat(item["taken"]))
        for item in response.json()
    ]
```

__*NOTE:*__ An error in `source_photos` is logged and stops the photo change. If the frame should keep showing the
photos found before (e.g. without network), catch the error, log a warning and return the photos you can.

### A big photo source: the changes since the last time

* **Method to override (instead of `source_photos`):** `source_changes(self, token: str | None) -> SourceChanges`
* **Usage cases:** a server with a big library (Immich, Nextcloud, a hosting site) that can't be listed whole at
  every photo change on a Raspberry Pi Zero
* **Returns:** `SourceChanges(photos, removed, token, more)` (from `epiframe.plugins.base`)
* **Since:** ePiframe 2.6 (set `requires = "2.6"`)

ePiframe synchronizes such a source like Google Drive:

1. **The whole listing** (`token=None`), in the background indexing (nice 19): when there is no token yet, the
   plugin's configuration changed, the plugin raised `ListAgain` or a week has passed. Return a page of the photos,
   the `token` of the next page and `more=True`; the last page has `more=False` and the token for the changes. ePiframe
   stores every page in a small transaction with the token of the next one, so a stopped listing goes on from its last
   page; at its end the listing becomes the photos of your source in one transaction.
2. **The changes** (the token of the last time) at every photo change: the new and changed photos in `photos`, the
   ids of the removed ones in `removed`, and the new `token`. Keep it quick: it runs before every photo change.

`ListAgain` (from `epiframe.plugins.base`): raise it when the token can't be used any more (it expired, or the
server can only say *something changed*): ePiframe lists the whole source again in the background. An exception
keeps the photos of your source in the index (an unreachable server is not "all photos removed"), and so does an
empty whole listing while the index has photos of the source. The token is any text you choose (e.g. JSON).

`Photo` may carry `details` (`epiframe.photos.model.Details`: the time taken, the size of the upright photo, the
latitude and longitude) when the source knows them: the photo info stamp shows them and two portrait photos can
stand side by side (`photo_pairs`). Photos without details are shown as well.

Example (a server that lists the photos updated after a time):

```python
import json

from epiframe.plugins.base import SourceChanges


def source_changes(self, token: str | None) -> SourceChanges:
    state = json.loads(token) if token else {"page": 1, "since": ""}
    if "page" in state:  # the whole listing, page by page
        found = self.server.photos(page=state["page"])
        photos = [self.photo(item) for item in found.items]
        since = max([state["since"], *(item.updated for item in found.items)])
        if found.next_page:
            following = {"page": found.next_page, "since": since}
            return SourceChanges(photos, token=json.dumps(following), more=True)
        return SourceChanges(photos, token=json.dumps({"since": since}))
    found = self.server.updated_after(state["since"])  # the changes
    return SourceChanges(
        [self.photo(item) for item in found if not item.deleted],
        [item.id for item in found if item.deleted],
        token=json.dumps({"since": max([state["since"], *(i.updated for i in found)])}),
    )
```

The official [immich_ePiframe](https://github.com/MikeGawi/immich_ePiframe) (an update time) and
[nextcloud_ePiframe](https://github.com/MikeGawi/nextcloud_ePiframe) (ETags of the folders and `ListAgain`) are
complete examples with tests.

### Retrieving the photo file

* **Method to override:** `fetch_photo(self, photo: Photo, directory: Path, name: str) -> Path`
* **Usage cases:** downloading the picked photo, getting it from a sync, etc.
* **Returns:** the path of the file: `directory / (name + "." + extension)`
* **Current functionality of ePiframe:** copying from the local folder, downloading from Google Drive

The method is called only for photos of this plugin's source, when one of them is picked for the display; from
ePiframe 2.6 also ahead of time, for the prefetch queue of the next photos and the pool of the photos shown offline
(see `cache_photos` below).

Without `fetch_photo` ePiframe copies the local file `photo.id` itself (and finds its extension), so a source of
local files needs nothing more.

Example (download):

```python
from pathlib import Path

from epiframe.core.network import download_file


def fetch_photo(self, photo: Photo, directory: Path, name: str) -> Path:
    return download_file(photo.id, directory / f"{name}.jpg", timeout=30)
```

`download_file` writes to a temporary file first, so no broken photo is left after a network error. Its
`session` argument takes a `requests.Session` with the authentication of your server (e.g. from
`epiframe.plugins.network.new_session()`: time limits, retries).

`cache_photos` (a class attribute, ePiframe 2.6): `True` by default, the fetched files may be kept ahead (the
prefetch queue) and for the offline pool. Set `cache_photos = False` when `fetch_photo` makes a new picture every
time (a star map, a web camera, a chart of today): ePiframe then fetches it only at its turn and never shows an old
one offline.

```python
class Plugin(PluginBase):
    cache_photos = False  # a new picture at every fetch
```

## Photo preprocessing

* **Method to override:** `preprocess_photo(self, photo: PhotoFile) -> None`
* **Usage cases:** photo filters and effects on the original, high quality photo, e.g. cartoon style, oil paint
* **Returns:** nothing - edit the file `photo.path` in place
* **Current functionality of ePiframe:** auto-orientation of the photo

`PhotoFile` (from `epiframe.plugins.base`), passed to both processing methods:

| Field                | Description                                                                                     |
|----------------------|-------------------------------------------------------------------------------------------------|
| `photo.path`         | `Path` of the photo file to edit in place                                                       |
| `photo.photo`        | the `Photo` from the index, or `None` (the `test-convert` and `convert` commands work on a given file)  |
| `photo.width`        | display width in pixels (`image_width` of ePiframe)                                             |
| `photo.height`       | display height in pixels (`image_height` of ePiframe)                                           |
| `photo.horizontal`   | `False` for a vertical frame                                                                    |
| `photo.rotation`     | rotation of a vertical frame: `90` or `270`                                                     |
| `photo.image_magick` | ImageMagick runner: `run([arguments])`, `size(file)`, `image_format(file)`; raises `ImageMagickError` |
| `photo.margins`      | the display edges hidden by the frame's mount (ePiframe 2.2+): `left`, `top`, `right`, `bottom` in pixels as the viewer sees the frame, all `0` when not set; `margins.bounds(size)` gives the safe area of the upright photo |
| `photo.info`         | the photo info (ePiframe 2.7+, `PhotoInfo` of `epiframe.photos.info`, or `None`): `taken` (a `datetime` or `None`), `place`, `caption` (texts, empty when unknown), `second` (the info of the second photo of a pair, else `None`); only what the photo info stamp shows, unless the plugin sets `photo_info = True` (below) |
| `photo.area`         | the size `(width, height)` of the upright photo in the converted picture (ePiframe 2.7+): the display without the strips of tiles, the outside of the photo area and the safe margins kept by the photo; `None` before 2.7 |
| `photo.config`       | the ePiframe settings of this conversion (ePiframe 2.7+, `get(name)`, `getint(name)`): in the WebUI preview of another display they have its settings; read the display settings (`display_type`, `epaper_color`, ...) from here, not from `self.global_config`; `None` before 2.7 |

`photo_info` (a class attribute, ePiframe 2.7): `False` by default. With `photo_info = True` ePiframe gets the whole
photo info for the processing methods: the place (reverse geocoding, it needs the network) and the caption even when
the photo info stamp doesn't show them. Set it only when the plugin shows them (e.g. a caption under the photo), and
`requires = "2.7"`.

A plugin that makes a new picture around the photo (a mat, a frame, a collage) makes it of the shape of `photo.area`
(e.g. at that size): the conversion then only scales it, without cutting or padding it.

Example (ImageMagick effect):

```python
def preprocess_photo(self, photo: PhotoFile) -> None:
    # resizing to the display size first makes the effect much faster
    photo.image_magick.run(
        [str(photo.path), "-resize", f"{photo.width}x{photo.height}",
         "-paint", "3", str(photo.path)]
    )
```

ImageMagick gets an argument list (no shell), so paths with spaces work.

__*NOTE:*__ To process only the photos of this plugin's source:
`if photo.photo is None or photo.photo.source != self.source: return`

**_❗ IMPORTANT ❗_** Processing big, high quality photos is very resource consuming - ePiframe usually works on a
Raspberry Pi Zero.

References:
* [Cartoon plugin](https://github.com/MikeGawi/cartoon_ePiframe)

## Photo postprocessing

* **Method to override:** `postprocess_photo(self, photo: PhotoFile) -> None`
* **Usage cases:** adding text, frames, watermarks to the photo converted for the display
* **Returns:** nothing - edit the file `photo.path` in place
* **Current functionality of ePiframe:** the weather stamp

The photo is already in the display size and colors (e.g. black & white for an e-Paper display). On a vertical
frame the file is stored turned by `photo.rotation` - draw on the upright photo and turn it back.

The frame's mount may hide the edges of the display: keep text and stamps inside the safe area that the user sets
in the WebUI (*Settings → Display → Calibrate display margins*, ePiframe 2.2+), like the weather stamp and the
status icons do. `photo.margins.bounds(image.size)` returns `(left, top, right, bottom)` of the safe area of the
upright photo; with no margins set it is the whole photo.

Example (text in the corner):

```python
from PIL import Image, ImageColor, ImageDraw, ImageFont


def postprocess_photo(self, photo: PhotoFile) -> None:
    with Image.open(photo.path) as source:
        image = source.copy()
    if not photo.horizontal:  # draw on the upright photo
        image = image.transpose(
            Image.Transpose.ROTATE_90 if photo.rotation == 90 else Image.Transpose.ROTATE_270
        )
    font = ImageFont.truetype(str(self.path / "fonts/MyFont.ttf"), 20)
    left, top, _, _ = photo.margins.bounds(image.size)  # the safe area (2.2+)
    ImageDraw.Draw(image).text(
        (left + 10, top + 10),
        "Hello!",
        font=font,
        fill=ImageColor.getcolor("white", image.mode),  # in the photo's color mode
        stroke_width=2,
        stroke_fill=ImageColor.getcolor("black", image.mode),
    )
    if not photo.horizontal:  # turn back
        image = image.transpose(
            Image.Transpose.ROTATE_270 if photo.rotation == 90 else Image.Transpose.ROTATE_90
        )
    image.save(photo.path)
```

References:
* [Cryptocurrency plugin](https://github.com/MikeGawi/cryptocurrency_ePiframe) - text in a corner, a web API
* [Decor plugin](https://github.com/MikeGawi/decor_ePiframe) - images over the photo, quotes

## Tiles

* **Methods to override:** `tile_sizes(self) -> list[TileSize]` and `draw_tile(self, tile: Tile) -> None`
* **Usage cases:** information on the photo, like the widgets of a phone's home screen: the next events, the air
  quality, a clock, a strip with a calendar beside the photo
* **Returns:** `tile_sizes` the sizes the plugin can draw; `draw_tile` nothing - draw on `tile.image` in place
* **Current functionality of ePiframe:** the weather stamp can be a tile (`[Weather] position=4`)
* **ePiframe:** 2.4 (`requires = "2.4"`); `TileSize.CELLS` and `tile.cells`: 2.6 (`requires = "2.6"`);
  `tile_kinds`, `tile.kind` and `tile.settings`: 2.7 (`requires = "2.7"`, see [Several kinds of tile](#several-kinds-of-tile))

The display is a grid of cells of a fixed size in pixels (`[Display] tile_cell`, e.g. 160 px: 5x3 cells at 800x480,
fewer on a small display), inside the safe margins. A plugin declares the sizes it can draw; the user picks one and
its place on the *Plugins → Tiles* page of the WebUI (one tile per plugin, two tiles never share a cell):

| `TileSize` | Cells | E.g. a calendar |
|---|---|---|
| `SMALL` | 1x1 | "Today: 2 events" |
| `WIDE` | 2x1 | today and tomorrow |
| `LARGE` | 2x2 | the next days |
| `STRIP` | a whole column or row at an edge; the photo is fitted into the rest | the full list |
| `CELLS` | any rectangle the user chooses on the *Tiles* page (2.6), e.g. 3x2 or 1x3 | as many days as fit |

**Offer `CELLS` in every new plugin** and lay the content out by `tile.cells` (its columns and rows), not by the name
of the size: then one drawing fits every rectangle, e.g. the days side by side when the tile is wide, one long list
when it is tall. Size the texts by one cell (`min(tile.width // columns, tile.height // rows)`), not by the whole
tile: `paint.scaled()` follows the height of the tile, too big in a tall one. `check_plugin` of
`epiframe.plugins.testing` draws a `CELLS` tile of several shapes (1x1, 3x2, 1x3, 4x1, 5x3).

`draw_tile` gets a `Tile`:

| Attribute | Description |
|---|---|
| `tile.image` | the tile's part of the upright photo (RGB; a strip: the background color): draw on it, keep its size |
| `tile.size` | the `TileSize` the user picked (one of `tile_sizes`) |
| `tile.edge` | the edge of a strip (`Edge.LEFT`, `TOP`, `RIGHT`, `BOTTOM`), `None` for the other sizes |
| `tile.cells` | the columns and rows of the grid it takes, e.g. `(3, 2)` (a strip: as long as the grid) (2.6) |
| `tile.kind` | the key of its kind (`tile_kinds`, 2.7); empty for a plugin with `tile_sizes` |
| `tile.settings` | the settings of this tile by name (2.7): the user's values, the defaults where none |
| `tile.photo` | the photo on the frame (`Photo` of the index), `None` for `epiframe test-convert` / `convert` |
| `tile.theme` | the look the user chose (`light`, `dark`, `clear`) in the colors of the display |
| `tile.language` | the language of the names of days and months (`[General] language`, e.g. `pl`) |
| `tile.width`, `tile.height` | the size in pixels |

ePiframe puts the tile back on the photo, turned for a vertical frame and in the colors of the display (without
dithering: draw with the colors of the theme). A tile that fails (an exception) is logged and left out; the photo is
shown anyway. Draw from data the plugin already has (a file kept by [refresh](#new-data-between-photo-changes)): the
drawing runs at every photo change and in the preview of the *Tiles* page.

```python
from datetime import date

from epiframe.plugins.base import Plugin as PluginBase
from epiframe.tiles import names
from epiframe.tiles.model import Tile, TileSize
from epiframe.tiles.paint import Painter
from epiframe.tiles.theme import Ink


class Plugin(PluginBase):
    name = "Today"
    requires = "2.4"

    def tile_sizes(self) -> list[TileSize]:
        return [TileSize.SMALL, TileSize.WIDE]

    def draw_tile(self, tile: Tile) -> None:
        paint = Painter(tile)
        paint.card()
        left, top, right, bottom = paint.inner
        today = date.today()
        if tile.size is TileSize.SMALL:
            paint.fit((left, top, right, bottom), str(today.day), bold=True)
            return
        title = names.date_text(today, tile.language, weekday=True).capitalize()
        paint.fit((left, top, right, top + paint.scaled(0.3)), title, bold=True, center=False)
        paint.badge((left + 6, bottom - 6), "2 events", paint.scaled(0.15), anchor="lb")
```

### Several kinds of tile

A plugin made for ePiframe 2.7 (`requires = "2.7"`) can offer several **kinds** of tile instead of `tile_sizes`, e.g.
the weather now, the next days in a strip and a meteogram, all drawn from the data `refresh` got once. Each kind is a
row of its own on the *Tiles* page (*Plugin: Kind*), with its own sizes. A kind with **options** (settings of one
placed tile) can be placed more than once, each tile with its own values (*Add a tile*); a kind without options has
one tile.

```python
from epiframe.tiles.model import Tile, TileKind, TileOption, TileSize


def positive(value: str) -> None:
    if not value.isdigit() or int(value) < 1:
        raise ValueError("a whole number from 1")


class Plugin(PluginBase):
    name = "Weather"
    requires = "2.7"

    def tile_kinds(self) -> list[TileKind]:
        return [
            TileKind("now", "Now", [TileSize.SMALL, TileSize.WIDE, TileSize.CELLS]),
            TileKind(
                "days",
                "Next days",
                [TileSize.STRIP, TileSize.CELLS],
                [
                    TileOption("days", "Days", "3", check=positive),
                    TileOption("shown", "Shown", "rain", ["rain", "wind", "uv"], multiple=True),
                    TileOption("title", "Title", "{city}", lines=True, help="Fields in braces"),
                ],
            ),
        ]

    def draw_tile(self, tile: Tile) -> None:
        if tile.kind == "days":
            days = int(tile.settings["days"])
            shown = tile.settings["shown"].split(",")  # "" when none is chosen
            ...
```

* `TileKind(key, name, sizes, options)`: `key` a lowercase identifier (`tile.kind`), unique in the plugin; `name` for
  people; `sizes` as `tile_sizes` (at least one, offer `CELLS`).
* `TileOption(name, label, default, choices, multiple, lines, help, check)`: `name` a lowercase identifier (the key of
  `tile.settings`); without `choices` a text (`lines=True`: a text area of several lines, e.g. a template); with them a
  list to pick one (`multiple=True`: any of them, comma separated); `check(value)` raises `ValueError` with what is
  wrong (shown on the *Tiles* page, nothing saved). The default must pass.
* A setting the plugin doesn't have any more is left out of `tile.settings`; a new one gets its default: keep the
  names of the settings between the versions of the plugin.
* `tiles.cfg` keeps such a tile in the section `[<folder>/<kind>]` (a second one `[<folder>/<kind> 2]`), the settings as
  `option.<name>`. An older ePiframe leaves these tiles out.
* `check_plugin` of `epiframe.plugins.testing` draws every size of every kind with the default settings;
  `make_tile(size, kind="days", settings={"days": "5"})` gives a tile of a kind for your own tests.

### Drawing kit

One look for all tiles: `epiframe.tiles.paint.Painter(tile)` draws in the tile's theme, with the bundled fonts (Noto
Sans SemiCondensed, regular and bold, with the letters of all European languages) and keeps the texts readable on
e-Paper (never smaller than 12 px, shortened with "…" when they don't fit, outlined on the photo with the clear theme).

| Painter | Description |
|---|---|
| `paint.card()` | the background: a white card with a border (`light`), a black card (`dark`), none (`clear`) |
| `paint.inner` | `(left, top, right, bottom)` of the tile without the padding: where the content goes |
| `paint.padding` | the padding in pixels (it follows the tile's size) |
| `paint.scaled(part)` | a size in pixels: `part` of the tile's height (at least 12): one drawing fits every display |
| `paint.text(place, text, size, bold=, ink=, anchor=)` | a text at `place` ([Pillow anchors](https://pillow.readthedocs.io/en/stable/handbook/text-anchors.html), e.g. `mm` for the middle); returns its box |
| `paint.fit(box, text, bold=, ink=, largest=, center=)` | a text as big as it fits in `box`, shortened if needed; returns the size |
| `paint.lines(box, texts, size, bold=, ink=)` | texts one below the other, as many as fit; returns how many |
| `paint.badge(place, text, size, ink=, anchor=)` | a pill with a text (a count, "now") |
| `paint.picture(image, box)` | a picture (a cover, a photo) cut to fill `box`; ePiframe dithers it like the photo on e-Paper |
| `paint.icon(place, glyph, size, ink=)` | a [Weather Icons](https://erikflowers.github.io/weather-icons/) glyph (`epiframe.weather.stamp.ICONS` maps the OpenWeather codes) |

The colors (`ink=`) come from the theme: `Ink.TEXT`, `Ink.MUTED` (second text: dates, units; gray where the display
has grays) and `Ink.ACCENT` (what stands out: today, a warning; red on a red e-Paper, yellow on a yellow one, gray on
a 4-gray one). An accent that can't be read on the card (yellow on white) is drawn in the text color. For drawing of
your own, `tile.theme` has the colors (`text`, `muted`, `accent`, `background`, `outline`) and `epiframe.fonts` the
fonts (`text_font(size, bold)`, `icon_font(size)`). The tile is put on the converted photo without dithering, so the
texts stay sharp: paste pictures with `paint.picture`, not `tile.image.paste` (that one turns a cover into black and
white blots on e-Paper).

Names of days and months in the user's language (`epiframe.tiles.names`; `en`, `pl`, `de`, `fr`, `es`, `it`, `nl`,
`pt`, `cs`):

| Function | `en` | `pl` |
|---|---|---|
| `day_name(day, tile.language)` | Monday | poniedziałek |
| `day_name(day, tile.language, short=True)` | Mon | pon |
| `month_name(day, tile.language)` | December | grudzień |
| `date_text(day, tile.language)` | 14 December | 14 grudnia |
| `date_text(day, tile.language, weekday=True)` | Monday, 14 December | poniedziałek, 14 grudnia |
| `day_label(day, today, tile.language)` | Today, Tomorrow or the day name | Dzisiaj, Jutro or the day name |

## New data between photo changes

* **Methods to override:** `schedule(self) -> Schedule | None` and `refresh(self, frame) -> bool`
* **Usage cases:** the overlay or the tile shows data that changes more often than the photo (the next events, the
  air quality, a price)
* **Returns:** `schedule` when to call `refresh`; `refresh` whether the picture of the plugin changed
* **ePiframe:** 2.4 (`requires = "2.4"`)

The service calls `refresh` once at its start, then at the times of `schedule`: `Schedule(every=timedelta(minutes=30))`,
`Schedule(at=("7:00", "sunset"))` (the times of the day as in ePiframe's `start_times`: `sunrise`, `sunset-0:30`) or
both; `None` - no refreshes (e.g. turned off in the plugin's settings). `refresh` runs in the service: get the data,
keep it in a file in the plugin folder (the drawing runs in the photo update process) and return `True` when the picture
changes. ePiframe then draws the overlays again (`postprocess_photo`, the tiles, the weather) on the same photo: all
changed plugins together, within the working hours and not more often than every `overlay_interval` minutes (on
e-Paper every refresh makes the panel flash; `0`: only with the next photo). An exception in `refresh` is logged and reported as a
[problem](#problems) of the plugin. [Network](#network) has a session with time limits and retries and keeps the
last data for the time without the internet.

```python
import json
from datetime import timedelta

from epiframe.plugins.schedule import Schedule


def schedule(self) -> Schedule | None:
    return Schedule(every=timedelta(minutes=30))


def refresh(self, frame) -> bool:
    events = self.download_events()  # your code
    data = self.path / "events.json"
    new = json.dumps(events)
    if data.exists() and data.read_text() == new:
        return False
    data.write_text(new)
    return True
```

## WebUI, API and service methods

| Method                              | Returns                                                                     |
|-------------------------------------|-----------------------------------------------------------------------------|
| `extend_api(self, frame)`           | a list of `Route(url, method)` - new REST API endpoints under `/api/`       |
| `add_action(self, frame)`           | a list of `Action(id, label, function, icon)` - WebUI Tools buttons, also run with `/api/action=<id>` and (ePiframe 2.2+) Telegram bot commands |
| `add_website(self, frame)`          | a list of `Website(blueprint, menu)` - new WebUI pages (a Flask blueprint) and their menu entries `MenuEntry(name, url, id, icon)` |
| `service_thread(self, frame, stop)` | nothing - the method runs once as a thread of the ePiframe service          |

`frame` is the frame (`epiframe.service.frame.Frame`: configuration, photo files, `next_photo()`, `reboot()`…).
`Route`, `Action`, `Website` and `MenuEntry` come from `epiframe.web.extensions`.

API methods are declared with the `@api` decorator of `epiframe.web.api`: it requires the login (or a user's API
key), reads the parameters into dataclasses (wrong values are answered with HTTP status 400 and
`{"error": "<message>"}`), answers returned dataclasses as JSON and adds the method to ePiframe's OpenAPI document
(`/api/openapi.json`). Routes outside `/api/` or without `@api` are skipped. See
[tutorial step 5](TUTORIAL.md#step-5-extending-api).

Since ePiframe 2.2 every WebUI user has a level (`viewer`, `control`, `admin`), also for the user's API key. A
plugin endpoint needs `admin` unless it names a lower level: `@api(..., level=Level.VIEWER)` for one that only
reads something, `Level.CONTROL` for one that changes the photo or the display (`Level` from
`epiframe.web.extensions`). Users of a lower level get HTTP status 403. Pass `level` only to ePiframe 2.2 or
newer.

Since ePiframe 2.2 a browser request from another site that changes something is refused (HTTP status 403), so a
link on another site can't make a user's browser run it. `POST` (and other methods) always count as changes; a
`GET` endpoint that changes something (like ePiframe's `/api/action=`) says so with `@api(..., changes=True)`.
Pass `changes` only to ePiframe 2.2 or newer.

A tool button:
```python
from epiframe.service.frame import Frame
from epiframe.web.extensions import Action


def add_action(self, frame: Frame) -> list[Action]:
    return [Action("lightoff", "Turn Light Off", self.light_off, "bi bi-lightbulb")]
```

Since ePiframe 2.2 an action is one of the frame's commands:
* With an `id` that is a Telegram command name (lowercase letters, digits and `_`, at most 32 characters, e.g.
  `lightoff`) it is also a command of the Telegram bot (`/lightoff`) and in the bot's menu.
* Optional `description` (the bot's help and menu, `/api/get_commands`; default: the label) and `level`
  (`Level.VIEWER`, `Level.CONTROL` - the default - or `Level.ADMIN` from `epiframe.web.extensions`: what running
  it needs).
* An `id` that ePiframe or another plugin already uses (e.g. `next`) is skipped with an error in the log.

```python
from epiframe.web.extensions import Action, Level

Action(
    "lightoff",
    "Turn Light Off",
    self.light_off,
    "bi bi-lightbulb",
    description="Turn the light next to the frame off",
    level=Level.CONTROL,
)
```

Pass `description` and `level` only to ePiframe 2.2 or newer: 2.0 and 2.1 don't know them.

WebUI pages are [Flask Blueprints](https://flask.palletsprojects.com/en/stable/blueprints/) returned in
`Website(blueprint, menu)` objects. `menu` lists the menu entries `MenuEntry(name, url, id, icon)`: the menu text,
the link path (the entry is highlighted on that page and the pages under it), a CSS class of the link and a
[Bootstrap Icons](https://icons.getbootstrap.com/) class. Since ePiframe 2.2 the pages need the `admin` level
unless `Website(blueprint, menu, level=Level.VIEWER)` (or `Level.CONTROL`) says otherwise; the menu entries are
shown only to users who may open them (a `MenuEntry(..., level=...)` can ask for a higher level than its website).
```python
from flask import Blueprint, render_template

from epiframe.service.frame import Frame
from epiframe.web.extensions import MenuEntry, Website


def add_website(self, frame: Frame) -> list[Website]:
    page = Blueprint("my_plugin", __name__, template_folder="templates")

    @page.route("/my_plugin")
    def show() -> str:
        return render_template("my_plugin/show.html", text=self.config.get("text"))

    menu = [MenuEntry("My plugin", "/my_plugin", "my-plugin-menu", "bi bi-star")]
    return [Website(page, menu)]
```

* The pages need the login like ePiframe's own: the WebUI adds the check (and, since 2.2, the level) to every
  plugin blueprint (when users are set up) - no `@login_required` in the plugin. Endpoints of the plugin that its
  pages call need the same level as the pages (or a lower one).
* Routes are full paths: use ones ePiframe doesn't have (e.g. starting with the plugin name). Blueprint names must
  be unique in the WebUI.
* Templates (in the plugin's *templates/<plugin_name>/* folder, so their names don't clash with ePiframe's or other
  plugins' templates) extend `base.html` - the ePiframe page frame with the menu, the status bar, the light and dark
  theme, Bootstrap 5.3, Bootstrap Icons and htmx - and fill its blocks `title`, `content` and optionally `head`
  (call `{{ super() }}`) and `scripts`. Pages with jQuery scripts can extend `layout.html` instead (the same frame
  plus jQuery).
* Forms (ePiframe 2.2+): the WebUI already refuses changes coming from other sites (for plugin pages too). For a
  `POST` form also add the token of the session and check it in the view (HTTP status 400 without it):
  ```html
  <form method="post">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}"/>
      ...
  </form>
  ```
  ```python
  from epiframe.web.csrf import check_csrf

  @page.route("/my_plugin/save", methods=["POST"])
  def save() -> Any:
      check_csrf()
      ...
  ```
  htmx requests of `base.html` pages and jQuery requests of `layout.html` pages send the token in the
  `X-CSRFToken` header themselves; other scripts read it from `<meta name="csrf-token">`. A script of a plugin
  page that calls an ePiframe REST API endpoint that changes something (e.g. `/api/action=next`) must send it,
  otherwise the request is refused (HTTP status 403).
* Static files of the plugin: `Blueprint(..., static_folder="static", static_url_path="/my_plugin/static")` and
  `url_for('my_plugin.static', filename='...')` (without `static_url_path` ePiframe's `/static/` hides them).
* A 1.x `add_website` (other arguments, a list of blueprints returned) is logged as an error and its pages are
  skipped; the rest of the WebUI works.

The [tutorial](TUTORIAL.md#step-6-adding-website) (step 6) builds a page step by step.

A service thread runs once, in the background of the ePiframe service (also `epiframe service web` / `telegram`), from
its start until it stops; the `epiframe` commands (`epiframe test`, a photo change...) don't run it. `stop` is a
`threading.Event` set when the service stops (`systemctl stop`, Ctrl+C, *Restart Service* in the WebUI): return
then - the service waits 10 seconds at most for all its threads. Use `stop.wait(seconds)` instead of `time.sleep`
so the thread ends at once. An exception is logged and ends the thread (it is not started again). `frame` gives
the thread the frame's actions, e.g. `frame.next_photo()` (asks the service for a photo change), `frame.redisplay()`
(shows the current photo again), `frame.busy` (a photo change is running).
```python
from threading import Event

from epiframe.service.frame import Frame


def service_thread(self, frame: Frame, stop: Event) -> None:
    while not stop.wait(60):  # every minute until the service stops
        self.logger.info(f"Next photo {frame.next_update_text()}")
```

ePiframe asks for the routes, buttons, pages and threads when the service (or its WebUI) starts: restart the service
after a plugin is installed, turned on or off, or its code changed (*Tools - Restart Service* in the WebUI or `sudo
systemctl restart ePiframe`).

## Sensors in Home Assistant

ePiframe 2.7 (`requires = "2.7"`) shows the frame in Home Assistant over MQTT (`[Home Assistant] use_mqtt`, see the
[ePiframe guide](https://github.com/MikeGawi/ePiframe/blob/master/INSTALL.md#home-assistant)); the actions of a plugin
are already buttons of the frame there. `sensors` adds read-only sensors of the plugin to the frame's device, e.g. the
outdoor PM2.5 of the [weather plugin](https://github.com/MikeGawi/weather_ePiframe):

```python
from epiframe.plugins.sensors import Sensor


def sensors(self) -> list[Sensor]:
    return [
        Sensor(
            "pm2_5",  # unique in the plugin: letters, digits, _ and -
            "Outdoor PM2.5",  # clear on its own under the frame's device
            lambda: self.read_kept("pm2_5"),  # the value now, None: unknown
            unit="µg/m³",
            device_class="pm25",
            state_class="measurement",  # history graphs of a number
        ),
    ]
```

* `unit`, `device_class`, `state_class` and `icon` (`mdi:...`) are those of a
  [Home Assistant sensor](https://www.home-assistant.io/integrations/sensor/); a text with a few values is
  `device_class="enum"` with `options=(...)`, a technical one `diagnostic=True`.
* `sensors` is called once; the values are read in the service about every minute: read what `refresh` or
  `service_thread` keeps (a file in the plugin folder), don't ask a service there. An exception is logged and the
  value is *unknown*.
* The entity id is made of the folder and the key (`sensor.<frame>_plugin_weather_pm2_5`): keep the key when the
  plugin changes. Enabling or disabling the plugin in the WebUI adds or removes its sensors without a restart.
* To still load on an older ePiframe, import `Sensor` inside `sensors`: an older ePiframe never calls it.

# Plugin helpers

ePiframe 2.4 (`requires = "2.4"`) gives plugins ready parts for what most of them need.

## Problems

`self.report_problem(text)` says that the plugin doesn't work (no connection, an expired login), `self.report_success()`
that it works again. A problem is shown at once on the *Diagnostics* page of the WebUI, in `epiframe doctor` (with the
time of the last success) and in the problem entity of Home Assistant; a Telegram message (`notify_chat_id`) comes
when it has lasted an hour - a short outage of the internet sends nothing. `notify_after=timedelta()` sends it at once,
for what doesn't end by itself:

```python
from datetime import timedelta

self.report_problem("The login has expired: log in again on the plugin page", notify_after=timedelta())
```

The methods work in every process (the service, the photo update). ePiframe ends only the problems it reported
itself (an exception), when the method works again; yours end with `report_success()`.

In the tests the problems go to a file of the test ([Unit tests](#unit-tests): the fixtures of
`epiframe.plugins.testing`): `ProblemStore().problems()` shows what the plugin reported.

## Network

`epiframe.plugins.network`:

* `new_session()` (or `prepare(session)` for a session you have) - every request gets a time limit (30 s), a `GET`
  is tried again after a connection error or an answer 429 / 5xx (after 1 s and 2 s) and ePiframe's User-Agent;
* `get_json(session, Request(url, params, headers, secrets))` - the JSON and its ETag; the errors are `NetworkError`
  (`HttpError` with `.status`) without the keys and tokens of the address (`?key=`, `appid=`, `token=`, a
  `Bearer` header and the `secrets` given are hidden);
* `fetch_json(session, request, DataCache(self.path / "data.json"))` - keeps the data with their time and ETag (an
  unchanged answer isn't downloaded again); without a connection it gives the kept data with `.error` set, to draw
  them with "as of" (`epiframe.tiles.names.as_of_text(fetched, language)`, in the languages of ePiframe) and to report
  the problem.

The logger of the plugin (`self.logger`) hides the keys of addresses too.

```python
from epiframe.plugins.network import DataCache, NetworkError, Request, fetch_json, new_session


def refresh(self, frame) -> bool:
    request = Request(API_URL, {"lat": "52.2", "appid": self.config.get("api_key")})
    try:
        fetched = fetch_json(new_session(), request, DataCache(self.path / "air.json"))
    except NetworkError as error:  # no data kept yet
        self.report_problem(str(error))
        return False
    if fetched.error:
        self.report_problem(f"The last data of {fetched.fetched:%H:%M}: {fetched.error}")
    else:
        self.report_success()
    return self.picture_changed(fetched.data)  # your code
```

## Google APIs

`epiframe.plugins.google` reads Google APIs with the service account key of ePiframe: `key_file(own, self.global_config)`
is the plugin's own key file or, when it is empty, `drive_key_file` of ePiframe (one Cloud project, one key);
`service_account(path, scopes)` gives an authorized session (with the time limits and retries of
[Network](#network)) and the e-mail of the account, to share with it what the plugin reads. A `GoogleKeyError` says what
is wrong, also when the file is an OAuth client (`credentials.json`) instead of a service account key. Example: the
[Calendar plugin](https://github.com/MikeGawi/calendar_ePiframe).

## OAuth login

For a service that needs the login of the user (e.g. Spotify) override `oauth_login(self)` and return an `OAuthLogin`
of `epiframe.plugins.oauth`. The plugin page in the WebUI gets a *Login* tab: it opens the login page of the service and
the user pastes the address the browser went to after the login (the frame has no address the service could go back
to); the tokens are kept in `oauth_token.json` in the plugin folder (readable only by ePiframe, not in the settings
nor in the support bundle) and refreshed when they expire.

```python
from datetime import timedelta

from epiframe.plugins.oauth import LoginNeeded, OAuthLogin, Provider


def oauth_login(self) -> OAuthLogin | None:
    client_id = self.config.get("client_id")
    if not client_id:
        return None  # the tab asks to fill in the settings first
    provider = Provider(
        "Spotify",
        "https://accounts.spotify.com/authorize",
        "https://accounts.spotify.com/api/token",
        client_id,
        "http://127.0.0.1:8888/callback",  # the Redirect URI of the app of the service
        scopes=("user-read-currently-playing",),
    )
    return OAuthLogin(provider, self.path)


def refresh(self, frame) -> bool:
    login = self.oauth_login()
    try:
        token = login.access_token() if login else ""
    except LoginNeeded as error:
        self.report_problem(str(error), notify_after=timedelta())
        return False
    ...  # requests with the header Authorization: Bearer <token>
```

PKCE is used; give `client_secret=` for a service that also needs the secret of the app (a `PASSWORD` setting).

# Creating configuration

The configuration of a plugin is validated like ePiframe's own: types, ranges, possible values, dependencies. The
WebUI renders the settings from the same description. Two things are needed:
* [Configuration entries](#configuration-entries) - the `settings()` method
* [Configuration file](#configuration-file) - `default/config.default` and `config.cfg`

Check the configuration (of ePiframe and all plugins) with:

```epiframe check-config```

## Configuration entries

`settings()` returns the entries that need validation as `ConfigProperty` objects. It must contain `is_enabled`,
so start with `super().settings()`. Entries of the default file that are not listed are plain text values.

```python
from epiframe.config.property import ConfigProperty, CrossCheck, PropertyType


def settings(self) -> list[ConfigProperty]:
    return [
        *super().settings(),  # is_enabled
        ConfigProperty("position", PropertyType.INTEGER, possible=[0, 1, 2, 3]),
        ConfigProperty("font", PropertyType.INTEGER, min_value=8, dependency="is_enabled"),
        ConfigProperty("font_color", possible=["white", "black"]),
        ConfigProperty("quotes", not_empty=False),
        ConfigProperty("border", dependency="random_border", dependency_value="0"),
        ConfigProperty("api_key", PropertyType.PASSWORD),
    ]
```

`ConfigProperty(name, type, ...)` parameters:

| Parameter          | Default    | Description                                                                                         |
|--------------------|------------|-----------------------------------------------------------------------------------------------------|
| `name`             | _required_ | name of the entry in the configuration file                                                         |
| `type`             | `STRING`   | `PropertyType` (below): validation and the WebUI field                                              |
| `not_empty`        | `True`     | `False` allows an empty value                                                                       |
| `dependency`       | `None`     | the entry is used only when this BOOLEAN entry is `1`...                                            |
| `dependency_value` | `None`     | ...or, if given, only when the `dependency` entry has this value (ePiframe 2.3+: one of these values, e.g. `("photo", "auto")`) |
| `min_value`        | `None`     | minimum of a numeric entry                                                                          |
| `max_value`        | `None`     | maximum of a numeric entry                                                                          |
| `possible`         | `()`       | the allowed values (also a select box in the WebUI)                                                 |
| `length`           | `None`     | number of values of a list entry (with `delimiter`)                                                 |
| `delimiter`        | `None`     | separator of a list entry, e.g. `","`                                                               |
| `check`            | `None`     | function `check(value)` raising an exception for an invalid value (a raised `Warning` is only a warning) |
| `cross_check`      | `None`     | `CrossCheck(function, [names])`: `function(values)` checks several entries together, e.g. a start/end pair |
| `convert`          | `None`     | function converting the value when the file is loaded (e.g. an old value format); the result is saved |
| `reset_needed`     | `False`    | the WebUI shows "restart needed" after a change                                                     |

An entry that is not used (its dependency is off) is not validated.

`PropertyType` values:

| Type          | Description                                                              |
|---------------|--------------------------------------------------------------------------|
| `STRING`      | text (default)                                                           |
| `FILE`        | a path that must exist                                                   |
| `INTEGER`     | whole number, with `min_value`/`max_value`                               |
| `FLOAT`       | real number, with `min_value`/`max_value`, e.g. `-0.5`, `120.8`          |
| `BOOLEAN`     | `0` or `1`                                                               |
| `STRING_LIST` | text values separated by `delimiter`                                     |
| `INT_LIST`    | whole numbers separated by `delimiter`                                   |
| `PASSWORD`    | text masked in the WebUI                                                 |

__*NOTE:*__ Get values with `self.config.get(name)` (text) and `self.config.getint(name)` (numbers, booleans).
ePiframe's own values: `self.global_config.get(name)` - see
[ePiframe config.default](https://github.com/MikeGawi/ePiframe/blob/master/src/epiframe/config/config.default).

## Configuration file

Fill in *<plugin_name>/default/config.default* with the entries and copy it to *<plugin_name>/config.cfg* (the
default file restores default values, the other one is changed by the user).

```
; Lines starting with "; " are comments for people reading the file (not shown in the WebUI).
; The file is in the INI format: sections in [brackets] and name=value entries.
; Names must be unique in the whole file.

[General]

# Enable the plugin.
; Lines starting with "# " above an entry are its help text in the WebUI (joined into one line).
# Default: 1 (on)
is_enabled=1
```

* `# ` lines above an entry: its description in the WebUI - say what it does, the possible values and the default
* `; ` lines: remarks for people reading the file only

__*NOTE:*__ New entries of the default file are added to *config.cfg* with their default values; entries are
matched by name, so moving an entry to another section works too.

## Renamed entries

To rename an entry and keep old *config.cfg* files working, list it in `LEGACY`:

```python
from epiframe.config.base import LegacyEntry


class Plugin(PluginBase):
    LEGACY = (LegacyEntry("old_name", "new_name", convert_function),)  # str for no conversion
```

The old value is converted and saved under the new name.

# Testing

Test the plugin well before the release - it runs on someone's working frame.

* Put the plugin into the `plugins` folder of a test ePiframe (stop the
  [service](https://github.com/MikeGawi/ePiframe/blob/master/INSTALL.md#service-control) of a working frame first)
  or point `EPIFRAME_PLUGINS_DIR` to a test folder.
* `epiframe check-config` checks the plugin configuration.
* `epiframe test` runs a whole photo change without the display (also on a non-Pi computer) - the log shows
  the plugin methods; the result is `photo.bmp`.
* `epiframe test-convert <photo>` runs the processing on a given file (`photo.photo` is `None`).
* More in the [ePiframe command line](https://github.com/MikeGawi/ePiframe/blob/master/INSTALL.md#command-line).

Remember that:
* ePiframe works with high quality HDMI displays and with e-Paper displays with a limited color palette and size
* the frame can be horizontal or vertical
* ePiframe usually works on a Raspberry Pi Zero - the code must be light on resources
* the frame can be triggered from the WebUI, Telegram bot, command line and the ePiframe service
* the WebUI has a dark theme - custom colors outside the Bootstrap color schema may not work there
* other plugins may work on the same frame
* the configuration must stay backward compatible after a plugin update ([Renamed entries](#renamed-entries))

## Unit tests

The template comes with tests in `tests/` and the tool settings in `pyproject.toml` (ruff, mypy, pytest, the coverage
threshold). They run in the ePiframe environment (ePiframe 2.4+ has the test fixtures for plugins), with the plugin in
the `plugins` folder of an ePiframe source checkout, as on a frame:

```
git clone https://github.com/MikeGawi/ePiframe.git && cd ePiframe && uv sync
git clone https://github.com/<you>/<plugin>.git plugins/<plugin_name>
cd plugins/<plugin_name>
uv run --project ../.. pytest --cov          # tests and the coverage threshold
uv run --project ../.. ruff check . && uv run --project ../.. ruff format --check .
cd .. && uv run --project .. mypy --config-file <plugin_name>/pyproject.toml -p <plugin_name>
```

Set `epiframe_plugin` in `pyproject.toml` to the plugin folder name (and in `known-first-party`): the tests import the
plugin as that package, so its relative imports work. `tests/conftest.py` loads the fixtures of
`epiframe.plugins.testing`:

| Fixture / function | What it gives |
|--------------------|---------------|
| `make_plugin(**entries)` | the plugin in a copy of its folder, enabled, the default configuration with `entries` set |
| `make_photo(display="epaper", vertical=False, margins=None, info=None, area=None)` | a `PhotoFile` of a sample converted photo: `"epaper"` (800x480, black and white), `"gray"`, `"hdmi"` (1024x600 RGB); `info`: its `PhotoInfo`, `area`: its size in the converted picture (2.7, by default the upright display) |
| `make_tile(size, edge, theme, language)` | a `Tile` to draw on, in the theme and language given |
| `global_config` | ePiframe's configuration with its defaults: `global_config.set("language", "pl")` |
| `check_plugin(plugin, make_tile)` | the checks every plugin should pass: the metadata, `requires`, the configuration valid, every tile size drawn in every theme |

The problems the plugin reports go to a file of the test, never to ePiframe's data folder. The generic test of the
template (`check_plugin`) fails only when something every plugin needs is broken: keep it and add the tests of your own
code. Mock the network (`requests_mock` is in the ePiframe environment): the tests must not need the internet.

The template's threshold is 80 % of the lines and branches (`fail_under` in `pyproject.toml`): enough to test the logic
of the plugin without testing every error of the network.

## CI and badges

`.github/workflows/plugin.yml` calls the shared workflow of this repository
(`MikeGawi/ePiframe_plugin/.github/workflows/plugin-ci.yml@master`): on every pull request and push it checks the
plugin with ruff, mypy and pytest on Python 3.11 and 3.13 against ePiframe (`epiframe-ref`, `master` by default), and on a
push to the default branch it puts the badges into the `badges` branch of the plugin. It runs only in the template
repository: to turn it on in your plugin remove its `if:` line and set `plugin:` to the plugin folder name. Inputs:
`apt-packages` (e.g. `imagemagick` for a plugin that runs it), `python-versions`, `badges`.

The badges for the README of the plugin:

```html
<img src="https://raw.githubusercontent.com/<you>/<plugin>/badges/tests.svg" alt="tests">
<img src="https://raw.githubusercontent.com/<you>/<plugin>/badges/coverage.svg" alt="coverage">
<img src="https://raw.githubusercontent.com/<you>/<plugin>/badges/ruff.svg" alt="ruff">
<img src="https://raw.githubusercontent.com/<you>/<plugin>/badges/mypy.svg" alt="mypy">
<img src="https://raw.githubusercontent.com/<you>/<plugin>/badges/epiframe.svg" alt="ePiframe">
```

# Plugin installation

The plugin documentation should describe ([contribution](#contribution)):
>* What external APIs/sites/modules/projects it uses and if they have limitations or price
>* Include a detailed installation instruction, what needs to be installed and configured

The basic steps are the same for all plugins:
* ePiframe 2.4 and newer: *Plugins - Install* in the WebUI installs the plugins of the
  [catalog](../catalog/README.md) (and updates them, keeping their *config.cfg* and data files); by hand:
  clone/download/extract the plugin to *<ePiframe_path>/plugins/<plugin_folder>* (letters, digits and `_` only);
  with the ePiframe DEB package the plugins folder is */var/lib/epiframe/plugins* (owned by the `epiframe` user: use
  `sudo -u epiframe git clone ...`)
* If the plugin has a *requirements.txt*: install its Python packages with `sudo ./install.sh --plugins` in the
  ePiframe folder, or `sudo dpkg-reconfigure epiframe` with the DEB package ([Python packages](#python-packages))
* Configure the plugin in *<plugin_folder>/config.cfg* or in the ePiframe WebUI under *Plugins - <plugin_name>*
* Check the configuration in the WebUI or with `epiframe check-config`
* Restart the service (*Restart now* on the WebUI *Plugins* pages from ePiframe 2.4, *Tools - Restart Service*, or
  `sudo systemctl restart ePiframe`): its WebUI pages, API methods, Tools buttons and service threads appear after the
  restart (the photo hooks work from the next photo change)

## Python packages

ePiframe runs in its own Python environment (a virtual environment in *<ePiframe_path>/.venv*), so packages
installed with `sudo pip3 install` (1.x instructions) are not visible to it, and Raspberry Pi OS blocks system wide
pip installs anyway. A plugin that needs Python packages lists them in *requirements.txt* in its folder (pip
format, one package per line):

```
qrcode>=7.4
```

* Leave out what ePiframe already has: Pillow, requests, Flask, numpy, ...
  (see [*pyproject.toml*](https://github.com/MikeGawi/ePiframe/blob/v2/pyproject.toml)).
* Don't pin exact versions: the packages are installed within the versions ePiframe uses (its *uv.lock*). A
  requirement that conflicts with them is refused and nothing is installed (the error says why).
* Prefer pure Python packages or packages with wheels for the Raspberry Pi: on 32-bit Raspberry Pi OS (Pi Zero)
  the installer also uses [piwheels](https://www.piwheels.org/), anything else is built on the Pi (slow, needs a
  compiler).

The user installs them with `sudo ./install.sh --plugins` in the ePiframe folder after adding the plugin, then
restarts the service (`sudo systemctl restart ePiframe`). `./install.sh --update` installs them again (the update
rebuilds the Python environment). A plugin whose packages are missing is skipped with an error in the log. System
programs (`apt` packages) are not covered: describe them in the plugin documentation.

## Plugins execution order

Plugins changing the photo can overlap, e.g. a frame can be drawn over a text of another plugin. The execution order
is kept in *plugins/order.cfg* (one `plugins.<plugin_folder>` per line), created on the first run with new plugins.
Change the order there or in the WebUI under *Plugins - Execution Order*.

# Migrating a 1.x plugin

| ePiframe 1.x                                                            | ePiframe 2.0                                                                     |
|-------------------------------------------------------------------------|----------------------------------------------------------------------------------|
| `from modules.base.pluginbase import PluginBase`                        | `from epiframe.plugins.base import Plugin as PluginBase`                         |
| `__init__(self, path, pid_manager, logging, global_config)`             | no `__init__` needed (`self.path`, `self.logger`, `self.global_config` are set)  |
| `class PluginConfigManager(ConfigBase)` + `load_settings()` / `self.SETTINGS` | `def settings(self) -> list[ConfigProperty]` (starting with `super().settings()`) |
| `ConfigProperty("x", self, prop_type=ConfigProperty.INTEGER_TYPE, minvalue=1)` | `ConfigProperty("x", PropertyType.INTEGER, min_value=1)`                    |
| `notempty`, `maxvalue`, `checkfunction`, `resetneeded`                  | `not_empty`, `max_value`, `check`, `reset_needed`                                |
| `dependency=["entry", value]`                                           | `dependency="entry", dependency_value=value`                                     |
| `special=ConfigProperty.Special(function, [names])`                     | `cross_check=CrossCheck(function, [names])`                                      |
| `self.main_class` (in the config class)                                 | `self` (settings are a method of the plugin)                                     |
| `legacy_convert()`                                                      | `LEGACY = (LegacyEntry(old, new, convert),)`                                     |
| `self.logging.log(text)`                                                | `self.logger.info(text)` (or `.warning()`, `.error()`)                           |
| `from misc.constants import Constants`                                  | `epiframe.core.media_types` (`EXTENSIONS`, `TYPE_TO_EXTENSION`, ...)             |
| `Connection.download_file(...)`                                         | `epiframe.core.network.download_file(url, destination, timeout)`                 |
| `add_photo_source(id_label, ...)` returning a pandas DataFrame, `self.SOURCE` | `source_photos()` returning `Photo(id, self.source, created)` objects        |
| `add_photo_source_get_file(photo, path, filename, ...)`                 | `fetch_photo(photo, directory, name) -> Path`                                    |
| `change_photos_list(...)`                                               | removed (the photo index sorts, filters and picks)                               |
| `preprocess_photo(original_photo, is_horizontal, convert_manager, photo, ...)` | `preprocess_photo(photo: PhotoFile)`                                      |
| `postprocess_photo(final_photo, width, height, is_horizontal, convert_manager, photo, ...)` | `postprocess_photo(photo: PhotoFile)`                         |
| `ConvertManager().get_image_size(binary, file, Constants.FIRST_FRAME_GIF)` | `photo.image_magick.size(file)`                                               |
| `self.global_config.getint("rotation")` for vertical frames             | `photo.horizontal`, `photo.rotation`                                             |
| ePiframe fonts in `static/fonts` (relative to the working folder)      | your font in the plugin (`self.path / "fonts/..."`) or ePiframe's stamp font `epiframe.weather.stamp.TEXT_FONT` |
| `UsersManager` in the web methods                                       | `epiframe.users.store.Users`                                                     |
| `add_website(self, web_manager, users, backend)` returning blueprints, `web_manager.add_menu_entries([...])` | `add_website(self, frame)` returning `[Website(blueprint, [MenuEntry(...)])]` |
| `@login_required` on the plugin pages                                   | not needed (the WebUI asks for the login on plugin pages)                        |
| page templates: `$(".<menu-id>").addClass("link-light")` to highlight the menu entry | not needed (ePiframe highlights the entry of the page)              |
| page templates extending `layout.html`                                  | `base.html` (no jQuery, Bootstrap 5.3) or `layout.html` (with jQuery)             |

The [example plugins](#examples) were migrated this way - compare their 1.x and 2.0 versions.

# Examples

* [Cryptocurrency Information](https://github.com/MikeGawi/cryptocurrency_ePiframe) - postprocessing, a web API
* [Frames and Quotes](https://github.com/MikeGawi/decor_ePiframe) - postprocessing, images and fonts of the plugin
* [Photo Filters](https://github.com/MikeGawi/cartoon_ePiframe) - preprocessing with ImageMagick

# License

The default license of the ePiframe_plugin base code is the
[LGPL-2.1 License](https://github.com/MikeGawi/ePiframe_plugin/blob/master/LICENSE). The plugin author chooses
the license of the plugin, with one condition: ePiframe is licensed under the
[GPL-3.0](https://github.com/MikeGawi/ePiframe/blob/master/LICENSE), and a plugin imports it (`epiframe.plugins`,
the drawing kit, the test fixtures) and runs inside it, so a plugin that is shared with others must have a
license compatible with the GPL-3.0, e.g. LGPL-2.1 (like this template), GPL-3.0, MIT, BSD or Apache-2.0, not a
closed (proprietary) one. The licenses of the components the plugin uses (libraries, fonts, images, data, services)
must be respected too, and their notices kept with the plugin where they require it. The plugin code stays its
author's: ePiframe claims no part of it and takes no responsibility for its functionality.

# Tutorial

The [tutorial](https://github.com/MikeGawi/ePiframe_plugin/blob/master/docs/TUTORIAL.md) gathers all steps needed to
implement a plugin with many different functions.
