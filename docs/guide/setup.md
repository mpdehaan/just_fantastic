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
  just_fantastic itself never downloads anything except a song you import by
  URL.
- `make app` installs the program in a virtual environment (`.venv`) and builds
  the app's pages the first time, then starts the app and opens it at
  `http://127.0.0.1:8765/`. Press Ctrl-C in the terminal to stop it.

`make help` lists the other commands.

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

Environment variables adjust where things are kept and which plugins load:
`JUST_FANTASTIC_CACHE` (where downloads are kept), `JUST_FANTASTIC_PLUGINS`,
`JUST_FANTASTIC_NO_PLUGINS` and `JUST_FANTASTIC_HIDE_PLUGIN_SONGS`. See
[Writing plugins](/guide/plugins#where-plugins-live).
