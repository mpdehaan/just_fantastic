# just_fantastic

> the band is just fantastic, that is really what we think -- Pink Floyd

just_fantastic is a music theory and song explorer, running on your own computer. 

Import your own MIDI or ABC files (MusicXML and Humdrum work too),
keep them organized, and turn each one into learning material: a piano roll,
lead sheets, chord charts and chord changes, all in color by scale degree,
ready to print. 

It also has study sheets for scales, chords, the circle of
fifths and accompaniment styles, a Songwriting section on song shapes,
hooks and choruses, with labs for building a hook, a Drumming section on
programming drums that sound like a person, on a drum grid you can play and change, and
Drum Styles: the typical grooves and fills of sixteen styles and drum solos, and
Arrangement: arranging public-domain tunes for a band on a score roll you can hear and change, and
Orchestration: writing for an orchestra with public-domain music by Beethoven, Bach, Mozart, Grieg, Dvořák and
Saint-Saëns. Press play on anything and hear it, with the
keys and notes lighting up as they sound.

just_fantastic works entirely on your own computer and is completely free software.

![The example song in just_fantastic: its piano roll lights up as it plays](docs/public/screenshots/song.png)

**Documentation:** [mpdehaan.github.io/just_fantastic](https://mpdehaan.github.io/just_fantastic/)

Status: early development.
Feature ideas are in [IDEAS.md](IDEAS.md); how it is built is in
[ARCHITECTURE.md](ARCHITECTURE.md).

## Getting started

You need Python 3.10 or later, Node.js (to build the app's pages) and `make`.
From this folder:

```sh
make soundfont   # once: the sounds (the free GeneralUser GS SoundFont, about 32 MB, into ~/soundfonts)
make app         # sets everything up the first time, then opens the app in your browser
```

`make help` lists everything else.

To fill the library with public-domain music, run the collections script:

```sh
make collections   # asks before downloading each collection, then adds its songs to the library
```

It is a command-line script; the app and its server never download
collections. See [Collections](https://mpdehaan.github.io/just_fantastic/guide/collections).

## The app

A sidebar opens and closes; its sections are **Scales**, **Chords**, **Circle
of 5ths**, **Circle of 5ths Scales**, **Accompaniment**, **Songwriting**, **Drumming**, **Drum Styles**, **Arrangement**, **Orchestration** and the
**Song Library**, each a tree of its pages. Every page has a print icon in its upper
right, everything that can be heard has a play triangle beside it, notes light
up as they play, and pressing any key plays it. The library is a folder of
folders (`~/just_fantastic_library`, or `make app LIBRARY=dir`): categories and
subcategories you name, songs imported from MIDI files or URLs, favorites and
search. The music icon beside each print icon chooses the instruments for the melody and the chords.

## Without the app

```sh
make song SONG=path/to/song.mid   # its learn packet, chord chart, MIDI and WAV, in output/
make study                        # every study sheet as a PDF, in output/study/
```

`make import CATEGORY="Rock/1980s" URLS="url url…"` adds songs to the library from
addresses (MIDI files, or pages an installed plugin reads).

Each song gets a folder with its learn packet (piano roll by section, chord
chart, chord changes, chord sequence), a simplified version, the MIDI and a
WAV (with FluidSynth). `SONG` can also be the address of a MIDI file.

## Documentation

```sh
make docs               # build the documentation site into web_docs/
make serve-docs         # show it in your browser
make docs-screenshots   # retake its screenshots (Google Chrome and pdftoppm)
```

## Working on just_fantastic

```sh
make test               # the tests (offline)
```

For working on the pages: `make app` once, then `.venv/bin/just_fantastic serve
--no-browser` and, in `web/`, `npm run dev` (it forwards `/api` to the server).
The command line itself is `.venv/bin/just_fantastic --help`.

## Plugins

A plugin brings songs in from a kind of URL. just_fantastic comes with one:
a single MIDI or score file from a URL you type; it never searches or browses
sites. Other packages can add plugins through the `just_fantastic.plugins`
entry point (see `src/just_fantastic/plugins/__init__.py`). The program
itself downloads nothing except a file you give it by URL, and the public-domain
collections when you run the collections script.

## Contributing & License

This is a GPLv3 application.  

Pull requests and GitHub issues are disabled.

This is a personal project, and it's going to be opinionated at times. I am not interested in collaborative development, code preferences, tech preferences, or criticism, but I enjoy ideas and conversation, 
and for feature ideas maybe I can ask Claude to implement them in a way others can share. Please do not use GitHub for conversation, bugs, or requests. My email address is below.

## Author

Michael DeHaan <michael @ michaeldehaan.net> 

home.laserllama.net 

laserllama.substack.com


