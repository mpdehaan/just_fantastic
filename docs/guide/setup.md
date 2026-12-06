# Setup

just_fantastic runs on your own computer. It needs Python 3.10 or later, a
General MIDI SoundFont for sound, and, to build the app's pages, Node.js.

## Install and start

From the just_fantastic folder:

```sh
make soundfont
make app
```

- `make soundfont` downloads the free GeneralUser GS SoundFont (about 32 MB)
  into `~/soundfonts`, once; it does nothing if the file is already there.
  The app never downloads anything except a song you import by URL.
- `make app` installs the program in a virtual environment (`.venv`) and builds
  the app's pages the first time, then starts the app and opens it at
  `http://127.0.0.1:8765/`. Press Ctrl-C in the terminal to stop it.

`make help` lists the other commands.

## Public-domain collections (optional)

```sh
make collections
```

The collections script downloads public-domain and openly licensed song
collections, asking before each one and showing its license, and adds their
songs to the library under **Collections**. It runs only from the command
line, never in the app. See [Public-domain collections](/guide/collections).

| Option | Effect |
| --- | --- |
| `make app LIBRARY=DIR` | Keep the song library in `DIR` (default `~/just_fantastic_library`). |
| `make app PORT=N` | Serve on port `N` (default 8765). |

To render WAV files from the command line, also install FluidSynth
(`brew install fluid-synth` on macOS). Sheet music needs MuseScore.

A new library starts with one example song, *What Shall We Do with the Drunken
Sailor*, in the category **Traditional**.

![The Song Library with the example song](/screenshots/library.png)

## Settings

| Setting | Effect |
| --- | --- |
| `make app NO_PLUGINS=1` | Load only the built-in plugin; songs imported through other plugins are hidden until they are loaded again. |
| `JUST_FANTASTIC_CACHE=DIR` | Keep downloads in `DIR` (default `~/.cache/just_fantastic/downloads`). |
| `JUST_FANTASTIC_COLLECTIONS=DIR` | Keep downloaded collections in `DIR` (default `~/.cache/just_fantastic/collections`). |
| `JUST_FANTASTIC_PLUGINS=DIR:DIR` | Load plugins from these folders as well. See [Writing plugins](/guide/plugins#where-plugins-live). |
