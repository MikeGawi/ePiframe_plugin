# Plugin catalog

The list of ePiframe plugins: [*plugins.json*](plugins.json) is the only place to edit. From it come the
"Plugins list" table of the [main README](../README.md#plugins-list) and the
[plugin search page](https://mikegawi.github.io/ePiframe_plugin/), where the plugins can be searched, filtered
and sorted by every column.

ePiframe 2.4 and newer read it too: *Plugins* → *Install* in the WebUI installs a plugin of the list with one click.
It downloads the ZIP archive of the default branch of the repository, so a plugin can be installed there when its
repository is on GitHub (`https://github.com/<owner>/<repository>`), has *_plugin.py* in its root and `name` is the
folder name the plugin needs (other entries are left out of the installer). An update keeps `config.cfg` and the
data files the plugin wrote in its folder (files the new version does not have, except Python code).

> Creating a plugin from this template? Delete the *catalog* folder and *.github/workflows/catalog.yml* in your
> copy: they only serve the list in this repository.

## Adding a plugin

1. Add an entry at the end of the `plugins` list in *plugins.json*:

   ```json
   {
     "name": "my_plugin",
     "url": "https://github.com/me/my_plugin",
     "author": "me",
     "author_url": "https://github.com/me",
     "description": "One sentence: what the plugin does",
     "types": ["overlay"],
     "services": [
       {"name": "Some API", "url": "https://example.com/api", "key": true, "paid": false}
     ],
     "epiframe": "2.0"
   }
   ```

2. Create a pull request with this one file. Its check tells you when an entry is wrong (to check it before,
   run `python3 catalog/catalog.py --check`: Python 3.11 or newer, nothing to install).
3. After the merge the README table and the search page are updated automatically.

## Entries

| Entry | Required | Value |
|-------|:--------:|-------|
| `name` | yes | The plugin folder name (letters, digits and `_`), usually the repository name |
| `url` | yes | The plugin's page (`https://`) |
| `author` | yes | Author's name or login |
| `author_url` | no | Author's page (`https://`) |
| `description` | yes | One clear sentence, the same as `description` in the plugin class |
| `types` | yes | What the plugin does, one or more of the types below |
| `services` | yes | External APIs or sites the plugin uses while it runs, `[]` for none: `name`, `url`, `key` (`true` when the user needs an API key or an account) and `paid` (`true` when it costs money; `false` also for a free plan with limits, describe them in the plugin's README) |
| `epiframe` | yes | The minimal ePiframe version as `MAJOR.MINOR`, e.g. `2.0`; the same as `requires` in the plugin class (ePiframe 2.4 or newer checks it) |

| Type | The plugin... |
|------|---------------|
| `overlay` | draws on the converted photo (text, frames, stamps) |
| `tile` | draws a tile in the grid on the photo, like a widget (ePiframe 2.4: `"epiframe": "2.4"`) |
| `effect` | changes the photo before the conversion (filters, styles) |
| `source` | brings photos from a new place |
| `website` | adds pages to the WebUI |
| `action` | adds buttons to the WebUI Tools |
| `api` | adds REST API endpoints |
| `thread` | runs a task in the background of the ePiframe service |

## The search page

*site/* is a static page (no libraries, no external requests) that reads *plugins.json*. The
[workflow](../.github/workflows/catalog.yml) checks the catalog on every pull request; after every push to master it
writes the README table (`python3 catalog/catalog.py`), commits it when it changed and publishes the page with
GitHub Pages. To preview the page locally:

```sh
python3 catalog/catalog.py --serve   # http://localhost:8000/
```
