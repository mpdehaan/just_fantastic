# Writing plugins

A plugin brings songs into just_fantastic from one kind of address. Even the
program's own support for importing a MIDI or score file (`.mid`, `.midi`,
`.abc`, `.xml`, `.musicxml`, `.mxl`, `.krn`) from an address is a plugin,
written against the same interface as any other: it is the
[example below](#the-built-in-plugin). A plugin for another source is a short
Python file.

Plugins never search or browse on their own: they read the addresses they are
given.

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

A song imported through a plugin remembers which plugin it came from, and is
shown only while that plugin is loaded: `make app NO_PLUGINS=1` (or
`just_fantastic serve --no-plugins`) loads only the built-in plugin, and songs
from other plugins stay hidden until they are loaded again.

The built-in plugin is loaded the same way, from the `builtin` folder inside the
program (`src/just_fantastic/plugins/builtin/`). It works straight from the
installed program, is never copied into `~/.just_fantastic/plugins`, and stays on
when other plugins are turned off.

| Variable | Effect |
| --- | --- |
| `JUST_FANTASTIC_PLUGINS=DIR:DIR` | Load plugins from these folders first. |
| `JUST_FANTASTIC_CACHE=DIR` | Keep downloads in `DIR` (default `~/.cache/just_fantastic/downloads`). |

## The plugin interface (version 1)

```python
from just_fantastic.plugins import Plugin, PluginError
```

| Member | Purpose |
| --- | --- |
| `name` | A short unique name, used in logs. |
| `api_version` | The interface version the plugin was written for (`1`). A plugin for a newer version is refused. |
| `polite` | Hosts that ask for a pause between songs: `{"example.com": (10.0, (5.0, 10.0))}` waits 10 seconds plus 5 to 10 random seconds after a song's downloads, before the next song's first request to that host. The requests one song needs are not paused between. The app shows the wait as progress. |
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

## The built-in plugin

The plugin that imports a MIDI or score file from its address,
[`src/just_fantastic/plugins/builtin/file_by_url.py`](https://github.com/mpdehaan/just_fantastic/blob/main/src/just_fantastic/plugins/builtin/file_by_url.py),
in full:

<<< ../../src/just_fantastic/plugins/builtin/file_by_url.py

It recognizes an address by its file extension, downloads the file once into the
cache, and reads the song from it. A plugin for a site with song pages follows the
same pattern: `matches` recognizes the site's song addresses, and `load` reads the
page with `cache.get_text`, downloads the file it needs with `cache.get_file`, and
returns the `Song`.

## Testing offline

Give the cache a fake fetcher that returns stored files, and nothing touches the
network. A test of the built-in plugin:

```python
from just_fantastic.fetch import DiskCache
from just_fantastic.plugins import find_plugin


class FakeFetcher:
    def get_text(self, url):
        raise AssertionError(f"no page should be needed for {url}")

    def get_bytes(self, url, headers=None):
        return open("tests/files/tune.mid", "rb").read()


def test_reads_a_midi_file_by_its_address(tmp_path):
    url = "https://example.com/music/tune.mid"
    song = find_plugin(url).load(url, DiskCache(tmp_path, FakeFetcher()))
    assert song.melody
```
