# Plugins

A plugin brings songs into just_fantastic from a kind of URL. just_fantastic
includes one: it reads a single MIDI or score file from an address you enter.
It never searches or browses sites. Other packages can add plugins for other
sources.

![Importing from a URL uses the installed plugins](/screenshots/library-import.png)

## Writing a plugin

A plugin subclasses `just_fantastic.plugins.base.Plugin`:

```python
from just_fantastic.plugins.base import Plugin

class MySitePlugin(Plugin):
    name = "my site"

    def matches(self, url: str) -> bool:
        return url.startswith("https://example.org/tunes/")

    def load(self, url, cache, part=None):
        page = cache.get_text(url, f"my-site/{...}/page.html")  # downloaded once, then cached
        ...
        return song  # a just_fantastic.model.Song
```

- `matches(url)` says whether the plugin reads an address.
- `load(url, cache)` returns a `Song`. All downloads go through `cache`, which
  keeps each file and never downloads it twice.
- `questions()` is reserved for plugins that need to ask the user something
  before importing; it returns an empty list for now.

## Registering it

Declare the plugin in your package's `pyproject.toml`; just_fantastic finds it
automatically:

```toml
[project.entry-points."just_fantastic.plugins"]
mysite = "mypackage.plugins:plugins"   # a function returning a list of plugins
```

A program can also call `just_fantastic.plugins.register(plugin)` directly.
Registered plugins are asked before the built-in one.
