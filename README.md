# just_fantastic

> the band is just fantastic, that is really what we think -- Pink Floyd

A local app for learning music at the keyboard. Import your own MIDI files,
keep them organized, and turn each one into learning material: a piano roll,
lead sheets, chord charts and chord changes, all in color by scale degree,
ready to print. It also has study sheets for scales, chords, the circle of
fifths and accompaniment styles. Press play on anything and hear it, with the
keys and notes lighting up as they sound.

just_fantastic works entirely on your own computer and never downloads
anything.

Status: early development.
Feature ideas are in [IDEAS.md](IDEAS.md).

## The app

```sh
pip install -e .                      # from this folder; Python 3.10+
sh user_scripts/install_soundfont.sh  # once: the sounds
(cd web && npm ci && npm run build)   # once, and after changing web/ (needs Node.js)
just_fantastic serve                  # opens http://127.0.0.1:8765/ in your browser
```

A sidebar opens and closes; its sections are **Scales**, **Chords**, **Circle
of 5ths**, **Accompaniment** and the **Song Library**. Every page has a print
icon in its upper right (the same PDFs as below), everything that can be heard
has a play triangle beside it, notes light up as they play, and pressing any
key plays it. The library is a folder of folders (`~/just_fantastic_library`,
or `--library DIR`): categories and subcategories you name, songs imported
from MIDI files or URLs, all renamable. Sounds are piano for now.

For working on the pages: run `just_fantastic serve --no-browser` and, in
`web/`, `npm run dev` (it forwards `/api` to the server).

## Using it from the command line

```sh
pip install -e .                      # from this folder; Python 3.10+
sh user_scripts/install_soundfont.sh  # once: the sounds (GeneralUser GS, ~32 MB, into ~/soundfonts)

just_fantastic song.mid --output-directory output --output-all
just_fantastic https://example.com/some/tune.mid --output-all   # one file, by URL
make -f Makefile.study help                                     # the study sheets
```

Each song gets a folder with its learn packet (piano roll by section, chord
chart, chord changes, chord sequence), a simplified version, the MIDI and a
WAV (with FluidSynth). Sheet music needs MuseScore (`--sheet-music`).

## Plugins

A plugin brings songs in from a kind of URL. just_fantastic comes with one:
a single MIDI or score file from a URL you type; it never searches or browses
sites. Other packages can add plugins through the `just_fantastic.plugins`
entry point (see `src/just_fantastic/plugins/__init__.py`). The program
itself downloads nothing except a file you give it by URL.
