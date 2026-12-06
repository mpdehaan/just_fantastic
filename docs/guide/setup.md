# Setup

just_fantastic runs on your own computer. It needs Python 3.10 or later, a
General MIDI SoundFont for sound, and, to build the app's pages, Node.js.

## Install

From the just_fantastic folder:

```sh
pip install -e .
sh user_scripts/install_soundfont.sh
(cd web && npm ci && npm run build)
```

- `pip install -e .` installs the program and its Python dependencies.
- `install_soundfont.sh` downloads the free GeneralUser GS SoundFont (about
  32 MB) into `~/soundfonts`. It runs once and does nothing if the file is
  already there. just_fantastic itself never downloads anything except a song
  you import by URL.
- Node.js is needed only to build the pages in `web/`; it is not needed to run
  the app afterwards.

To render WAV files from the command line, also install FluidSynth
(`brew install fluid-synth` on macOS). Sheet music needs MuseScore.

## Start the app

```sh
just_fantastic serve
```

The app opens at `http://127.0.0.1:8765/`. Press Ctrl-C in the terminal to stop it.

| Option | Effect |
| --- | --- |
| `--library DIR` | Keep the song library in `DIR` (default `~/just_fantastic_library`). |
| `--port N` | Serve on port `N` (default 8765). |
| `--soundfont FILE` | Play with another SoundFont. |
| `--no-browser` | Do not open a browser window. |

A new library starts with one example song, *What Shall We Do with the Drunken
Sailor*, in the category **Traditional**.

![The Song Library with the example song](/screenshots/library.png)
