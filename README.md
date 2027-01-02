# ePiframe_plugin

<picture>
	<source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo-dark.png">
	<img align="right" src="docs/assets/logo.png" alt="ePiframe_plugin logo">
</picture>

<img src="https://raw.githubusercontent.com/MikeGawi/ePiframe_plugin/badges/tests.svg" alt="tests"> <img src="https://raw.githubusercontent.com/MikeGawi/ePiframe_plugin/badges/coverage.svg" alt="coverage"> <img src="https://raw.githubusercontent.com/MikeGawi/ePiframe_plugin/badges/ruff.svg" alt="ruff"> <img src="https://raw.githubusercontent.com/MikeGawi/ePiframe_plugin/badges/mypy.svg" alt="mypy"> <img src="https://raw.githubusercontent.com/MikeGawi/ePiframe_plugin/badges/epiframe.svg" alt="ePiframe">

This code is a template to create new plugins for the [ePiframe](https://github.com/MikeGawi/ePiframe) photo frame.

Check [the list](#plugins-list) of available plugins!

**This version is for ePiframe 2.0 and newer (Plugin API v2; tiles and new data between photo changes: ePiframe
2.4).** Plugins written for ePiframe 1.x need to be updated - see
[Migrating a 1.x plugin](https://github.com/MikeGawi/ePiframe_plugin/blob/master/docs/SETUP.md#migrating-a-1x-plugin).

# What is it?

The plugin base class (part of ePiframe) exposes methods to add new functions to the photo frame, or even to the
Raspberry Pi itself, as ePiframe runs its own auto recovering service and a Flask based website and can trigger
system functions. A plugin gets typed access to ePiframe (configuration, logger, photo index entries, ImageMagick)
and its own configuration with validation, conversion, dependencies, value/type checks and WebUI rendering.

With these methods a plugin can extend ePiframe photo functions:
* Adds new photo sources and photo retrieving methods, e.g. a new image hosting site, a folder synced from a cloud
* Preprocesses the high quality photo before the conversion for the display, e.g. oil paint effect, photo filters
* Postprocesses the converted (to the display size and colors) photo before it is shown, e.g. text, frames, stamps
* Draws a tile in the grid on the photo, like a widget, in one look with the other tiles, e.g. the next events, the
  air quality (ePiframe 2.4)
* Refreshes its data between photo changes and has its overlay or tile drawn again on the same photo (ePiframe 2.4)

But also not strictly photo related functions:
* Extends API functions, e.g. a REST API returning hardware statistics, an API for a smart home server
* Adds new WebUI pages, e.g. a server control page, with an optional link in the WebUI menu and ePiframe styling
* Adds new action buttons in the WebUI Tools section, e.g. controlling devices, triggering system actions
* Adds new threads to the ePiframe service, e.g. frequently gathering data, scheduled triggers
* Logs in to a service with OAuth (e.g. Spotify) on its plugin page and reports its problems to the diagnostics,
  Home Assistant and Telegram, with ready helpers for the network and Google APIs (ePiframe 2.4)

# How to start?

Check the detailed [documentation](https://github.com/MikeGawi/ePiframe_plugin/blob/master/docs/SETUP.md) with
examples and the [tutorial](https://github.com/MikeGawi/ePiframe_plugin/blob/master/docs/TUTORIAL.md) and have fun!

# Contribution

Please follow these rules if you want to create your own plugin:
* Include screenshot of visual changes made by the plugin (if any)
* Add a short, one sentence, clear description what it does and put this data in the plugin class as well
* Add what external APIs/sites/modules/projects it uses and if they have limitations or price
* Include a detailed installation instruction, what needs to be installed and configured
* Add your plugin to [*catalog/plugins.json*](catalog/plugins.json) (see [the catalog](catalog/README.md) for the
  entries) and create a pull request - after the merge it appears in the table below and in the
  [plugin search](https://mikegawi.github.io/ePiframe_plugin/) automatically

# Plugins list

Search and filter the plugins by any column on the [plugin search page](https://mikegawi.github.io/ePiframe_plugin/).

<!-- plugins:start -->
| Plugin | Author | Description | Type | External services | ePiframe |
|--------|--------|-------------|------|-------------------|----------|
| [cryptocurrency_ePiframe](https://github.com/MikeGawi/cryptocurrency_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | Displays cryptocurrency price and percentage change on frame | Overlay | [CoinGecko API](https://www.coingecko.com/en/api) (free) | 2.0+ |
| [cartoon_ePiframe](https://github.com/MikeGawi/cartoon_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | Photo cartoon-like style preprocessing | Photo effect | None | 2.0+ |
| [decor_ePiframe](https://github.com/MikeGawi/decor_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | Display decorative frames and quotes on frame | Overlay | None | 2.0+ |
| [calendar_ePiframe](https://github.com/MikeGawi/calendar_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | The next events of Google Calendars in a tile | Tile, Action | [Google Calendar API](https://developers.google.com/calendar/api) (free, API key) | 2.6+ |
| [spotify_ePiframe](https://github.com/MikeGawi/spotify_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | The cover of the song playing on Spotify, on the whole display or in a tile | Tile, Service thread | [Spotify Web API](https://developer.spotify.com/documentation/web-api) (paid, API key) | 2.6+ |
| [immich_ePiframe](https://github.com/MikeGawi/immich_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | The photos of an Immich server: the whole library or chosen albums | Photo source | [Immich API](https://immich.app/docs/api) (free, API key) | 2.6+ |
| [nextcloud_ePiframe](https://github.com/MikeGawi/nextcloud_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | The photos of folders of Nextcloud or of another WebDAV server | Photo source | [Nextcloud WebDAV](https://docs.nextcloud.com/server/latest/developer_manual/client_apis/WebDAV/) (free, API key) | 2.6+ |
| [weather_ePiframe](https://github.com/MikeGawi/weather_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | The weather now, the next hours and days, a meteogram, the air, the pollen and the UV index in tiles | Tile, Action | [Open-Meteo](https://open-meteo.com/) (free) | 2.7+ |
| [info_ePiframe](https://github.com/MikeGawi/info_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | Texts from a template of fields in tiles: the day and time, the state of the frame, the photo | Tile | None | 2.7+ |
| [sky_ePiframe](https://github.com/MikeGawi/sky_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | The Moon in its phase in a tile and the star map of the sky over the frame as photos, offline | Tile, Photo source | None | 2.7+ |
| [polaroid_ePiframe](https://github.com/MikeGawi/polaroid_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | The photo as a turned polaroid with a handwritten caption or a passe-partout print, with a shadow and a pile | Photo effect | None | 2.7+ |
| [christmas_ePiframe](https://github.com/MikeGawi/christmas_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | Festive frames drawn round the photos in the Christmas season, with a greeting and a countdown to Christmas and the New Year | Photo effect | None | 2.7+ |
| [museum_ePiframe](https://github.com/MikeGawi/museum_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | Public domain works of art of The Met and the Cleveland Museum of Art as photos, with the title, the artist and the museum | Photo source | [The Met Collection API](https://metmuseum.github.io/) (free)<br>[Cleveland Museum of Art Open Access API](https://openaccess-api.clevelandart.org/) (free) | 2.6+ |
| [earth_ePiframe](https://github.com/MikeGawi/earth_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | The whole Earth of the day from NASA's EPIC camera on DSCOVR as a photo, with the place and the time | Photo source | [NASA EPIC API](https://epic.gsfc.nasa.gov/about/api) (free) | 2.6+ |
| [satellite_ePiframe](https://github.com/MikeGawi/satellite_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | The current Meteosat image of Europe from EUMETSAT as a photo: the clouds by day, the city lights by night | Photo source | [EUMETView WMS (EUMETSAT)](https://view.eumetsat.int/) (free) | 2.6+ |
| [wikipedia_ePiframe](https://github.com/MikeGawi/wikipedia_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | The picture of the day of Wikimedia Commons as a photo with its author and licence, the featured article and on this day of Wikipedia in tiles | Photo source, Tile | [Wikimedia REST API](https://www.mediawiki.org/wiki/Wikimedia_REST_API) (free) | 2.7+ |
| [todoist_ePiframe](https://github.com/MikeGawi/todoist_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | The open tasks of a Todoist filter or project in tiles, with their priorities and due dates | Tile, Action | [Todoist API](https://developer.todoist.com/api/v1/) (free, API key) | 2.7+ |
| [words_ePiframe](https://github.com/MikeGawi/words_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | A word of the day with its translation and an example in a tile: English and eight other languages | Tile | None | 2.7+ |
| [homeassistant_ePiframe](https://github.com/MikeGawi/homeassistant_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | The states of Home Assistant entities in tiles: temperatures, humidity, windows, locks, batteries, with a chart of the last day and the values over their limits marked | Tile, Website, Action | [Home Assistant REST API](https://developers.home-assistant.io/docs/api/rest/) (free, API key) | 2.7+ |
| [rain_ePiframe](https://github.com/MikeGawi/rain_ePiframe) | [MikeGawi](https://github.com/MikeGawi) | Where the rain comes round home: an OpenStreetMap map with soft clouds of the forecast or of the Meteosat satellite, rain and the next 24 hours, as a photo and as tiles, with an umbrella tile | Photo source, Tile | [Open-Meteo](https://open-meteo.com/) (free)<br>[OpenStreetMap tiles](https://operations.osmfoundation.org/policies/tiles/) (free)<br>[EUMETView WMS (EUMETSAT)](https://view.eumetsat.int/) (free) | 2.7+ |
| [Bible_ePiframe](https://github.com/motoxcrazy/Bible_ePiframe) | [motoxcrazy](https://github.com/motoxcrazy) | Displays a Verse of the Day on frame | Overlay | [OurManna API](https://www.ourmanna.com/verses/api/) (free)<br>[bible-api.com](https://bible-api.com/) (free) | 2.0+ |
<!-- plugins:end -->
