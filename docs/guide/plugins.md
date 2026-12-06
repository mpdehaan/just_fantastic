# Writing plugins

A plugin brings songs into just_fantastic from one kind of address. just_fantastic
includes one plugin: it reads a single MIDI or score file (`.mid`, `.midi`,
`.abc`, `.xml`, `.musicxml`, `.mxl`, `.krn`) from an address you enter. A plugin
for another source, such as a site with its own song pages, is a short Python
file.

Plugins never search or browse on their own: they read the addresses they are
given. The app never shows which plugin read an address.

![Importing from addresses](/screenshots/library-import-urls.png)

## Where plugins live

just_fantastic loads plugins from, in order:

1. The folders in the environment variable `JUST_FANTASTIC_PLUGINS`, separated
   by `:` (`;` on Windows).
2. `~/.just_fantastic/plugins`, where plugin installers put plugin files. It
   may not exist.
3. Python packages that declare the entry point group `just_fantastic.plugins`
   (`mysite = "mypackage.plugins:plugins"` in `pyproject.toml`).

In a folder, every `.py` file whose name does not start with `_` is loaded, and
its `plugins()` function is called; it returns a list of plugin objects. Files
starting with `_` are helpers that plugins in the same folder can import
(`from _shared import ...`).

Plugins are identified by `name`: the first plugin loaded with a given name is
used, so the same file in two folders counts once. A plugin that fails to load
is reported and skipped; the app still starts.

| Variable | Effect |
| --- | --- |
| `JUST_FANTASTIC_PLUGINS=DIR:DIR` | Load plugins from these folders first. |
| `JUST_FANTASTIC_NO_PLUGINS=1` | Load no plugins except the built-in one (also `just_fantastic serve --no-plugins`). |
| `JUST_FANTASTIC_HIDE_PLUGIN_SONGS=1` | Hide songs that came in through a plugin other than the built-in one. |
| `JUST_FANTASTIC_CACHE=DIR` | Keep downloads in `DIR` (default `~/.cache/just_fantastic/downloads`). |

## The plugin interface (version 1)

```python
from just_fantastic.plugins import Plugin, PluginError
```

| Member | Purpose |
| --- | --- |
| `name` | A short unique name, used in logs. |
| `api_version` | The interface version the plugin was written for (`1`). A plugin for a newer version is refused. |
| `polite` | Hosts whose requests must be spaced out: `{"example.com": (10.0, (5.0, 10.0))}` waits 10 seconds plus 5 to 10 random seconds between requests. The app shows the wait as progress. |
| `matches(url)` | Whether the plugin reads this address. |
| `load(url, cache, part=None)` | Downloads what it needs through `cache` and returns a `just_fantastic.model.Song`. `part` is reserved. |
| `questions()` | Reserved for plugins that need to ask something before importing; returns `[]`. |

Raise `PluginError("message")` to report a problem in plain words; the app shows
the message as is. Any other exception is reported as a failed import.

### Downloading

Plugins download only through the `cache` they are given, never directly:

- `cache.get_text(url, relpath)` returns a page's text.
- `cache.get_file(url, relpath, headers=None)` returns the path of a downloaded
  file; `headers` adds HTTP headers to the request.

`relpath` is where the file is kept inside the cache, conventionally
`<plugin>/<song>/<file>`. Each file is downloaded once and kept; later imports
of the same address read it from the cache.

### Building the song

`just_fantastic.importer.load_score_file(path, title=..., artist=...)` turns a
MIDI or score file into a `Song`, estimating chords where the file has none.
A plugin that reads another format builds a `Song` from `just_fantastic.model`.

## Example

A plugin for a fictional site whose song pages, `https://example.com/songs/<id>`,
link to a MIDI file and name the song in the page title:

```python
# example_site.py, in a folder listed in JUST_FANTASTIC_PLUGINS
import re
from urllib.parse import urljoin, urlparse

from just_fantastic.importer import load_score_file
from just_fantastic.plugins import Plugin, PluginError

PAGE = re.compile(r"^https://example\.com/songs/([a-z0-9-]+)/?$")


class ExampleSite(Plugin):
    name = "example site"
    polite = {"example.com": (10.0, (5.0, 10.0))}

    def matches(self, url):
        return bool(PAGE.match(url))

    def load(self, url, cache, part=None):
        song_id = PAGE.match(url).group(1)
        page = cache.get_text(url, f"example-site/{song_id}/page.html")
        link = re.search(r'href="([^"]+\.mid)"', page)
        if not link:
            raise PluginError("this page has no MIDI file")
        midi_url = urljoin(url, link.group(1))
        name = urlparse(midi_url).path.rsplit("/", 1)[-1]
        midi = cache.get_file(midi_url, f"example-site/{song_id}/{name}")
        title = re.search(r"<title>(.*?)</title>", page)
        return load_score_file(midi, title=title.group(1).strip() if title else None)


def plugins():
    return [ExampleSite()]
```

## Testing offline

Give the cache a fake fetcher that returns stored pages and files, and nothing
touches the network:

```python
from just_fantastic.fetch import DiskCache


class FakeFetcher:
    def get_text(self, url):
        return open("tests/pages/song-1.html").read()

    def get_bytes(self, url, headers=None):
        return open("tests/files/song-1.mid", "rb").read()


def test_reads_a_song_page(tmp_path):
    song = ExampleSite().load("https://example.com/songs/song-1", DiskCache(tmp_path, FakeFetcher()))
    assert song.melody
```
