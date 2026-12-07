# Architecture

How just_fantastic is built: the web app in the browser, the Python server
behind it, and the importers and plugins that bring songs in. The
[guide](https://mpdehaan.github.io/just_fantastic/) explains how to use the
program; this page is for readers of its code. Every file named here is in the
repository at [github.com/mpdehaan/just_fantastic](https://github.com/mpdehaan/just_fantastic).

## Overview

just_fantastic is one Python package (`src/just_fantastic/`) and one web app
(`web/`). The package does the music: it reads songs into a single model, works
out scales, chords and voicings, draws the printed PDFs, writes MIDI and WAV, and
serves all of it to the browser. The web app draws the same pages on screen,
plays them through a SoundFont synthesizer in the browser, and lights up each
note as it sounds.

Everything runs on the user's computer. The server listens on `127.0.0.1`
only (the sections below name the files behind each part of the diagram); the program downloads nothing except songs the user imports from an
address, and those through a cache that keeps every file for good. The
public-domain collections are downloaded by a separate command-line script,
never by the app or the server.

```mermaid
flowchart TB
    APP["<b>Web app</b><br/>in the browser"]
    SERVER["<b>Python server</b><br/>FastAPI on 127.0.0.1"]
    STUDY["<b>Study sheets</b><br/>scales to songwriting"]
    LIB[("<b>Song library</b><br/>folders of song.json")]
    PLUGINS["<b>Plugins</b><br/>built in + plugin folders"]
    CACHE[("<b>Download cache</b>")]
    IMPORTER["<b>Importer</b><br/>MIDI, ABC, MusicXML, krn"]
    OUT["<b>Outputs</b><br/>PDF, MIDI, WAV"]
    MODEL["<b>Song model and theory</b>"]
    COLL["<b>Collections script</b><br/>command line only"]

    APP -- "JSON over HTTP" --> SERVER
    SERVER --> STUDY
    SERVER --> LIB
    SERVER -- "an address" --> PLUGINS
    SERVER -- "a file" --> IMPORTER
    SERVER -- "print" --> OUT
    PLUGINS --> CACHE
    PLUGINS --> IMPORTER
    STUDY --> MODEL
    IMPORTER --> MODEL
    OUT --> MODEL
    COLL -- "downloads" --> CACHE
    COLL -- "songs" --> LIB
```

## The song model

Every source becomes a `Song` (`model.py`), and every output is made from a
`Song`. A song is a list of melody notes and chords, each timed in quarter-note
beats from the start, with key changes, tempo changes, time signatures,
sections and repeats. Notes and chords keep their spelling in the key (Eb, not
D#) and chords their roman numerals. `song_to_dict` and `song_from_dict` save a
song as `song.json`, the form the library keeps.

Sources never know about outputs and outputs never know about sources, so a new
importer gets every output, and a new output works for every song.
`theory.py` holds scales, spelling and roman numerals; `transpose.py` moves a song
to another key; `arrange.py` makes the simplified versions (plain triads, an easy
left hand); `repeats.py` finds repeated bars so printed pages show them once.

## The web app

`web/` is a Vue 3 single-page app written in TypeScript and built with Vite. Its
build goes into the Python package (`src/just_fantastic/server/static/`), which
serves it; `npm run dev` serves it from source instead, forwarding `/api` to a
running server.

- **The sidebar** (`App.vue`, `NavNode.vue`, `nav.ts`) is a tree of every page.
  The study sections' branches come from `/api/nav`, the library's from
  `/api/library`; which branches are open is remembered in the browser. The
  current page's branch opens by itself.
- **Pages** (`views/`) fetch their data from the server and draw it with shared
  components. A page sits in `PageFrame.vue`, which gives it the printed pages'
  header and a print icon that opens the matching PDF. Pages are laid out at the
  PDFs' proportions and zoomed to fit the window (`App.vue`).
- **Drawings** are SVG: `Keyboard.vue` draws a keyboard exactly as the PDFs do
  (black keys 0.6 as wide and 0.62 as tall as white ones) and plays any key that
  is pressed; the piano rolls (`AccRoll.vue`, `SongRoll.vue`), the circle of
  fifths (`CircleWheel.vue`) and the chord cells follow the PDFs' layouts.
  Clicking a note or chord in a roll sounds it (`playCell`, which doesn't stop
  other playback). The song page (`SongPage.vue`) switches between views of the
  learn packet (`SongLearnPages.vue`, `SongChartView.vue`, `SongChangesView.vue`,
  `SongSequenceView.vue`, `SongScalesView.vue`), the view kept in the address.
  Colors come from the server (`/api/palette`), so screen and paper match.
- **Sound** (`audio/engine.ts`) runs spessasynth_lib, a General MIDI SoundFont
  synthesizer, in an AudioWorklet, with the same SoundFont the WAV files use,
  fetched from the server. A page hands it a list of timed notes; it feeds them
  to the synthesizer a quarter of a second ahead of time, so stopping silences
  everything at once, and records which keys and notes are sounding for which
  part of the page (its *owner*). Components read that to light up. Starting
  any playback stops the one before. Notes belong to the melody or the chords,
  each on its own channel with its own General MIDI instrument, chosen with the
  music icon beside every page's print icon (`SoundButton.vue`) and remembered
  in the browser.
- **Other chords and accompaniment styles.** The Accompaniment pages share one
  chosen chord (`accChord.ts`, picked with `AccChordPicker.vue`, kept in
  `?chord=`); the page asks `/api/accompaniment/<sheet>?chord=Dm` and the
  server moves every style there with `accompaniment.fit_to_chord`, its words
  too: the notes and chords they name are written in brackets (`[C]–[G]–[E]–[G]`)
  and `fit_text` rewrites them for the chord (the PDFs print them as written). On song
  pages the accompaniment icon (`AccompanyButton.vue`, `accompany.ts`) picks
  how the chords play: as written, block chords, or a style; every song play
  button then asks `/api/library/song/accompany` for the chords part
  (`accompaniment.accompany_song`: each chord fits the style's pattern to its
  root and quality, the pattern running on across chord changes) and plays the
  melody as written.
- **The library pages** (`LibraryView.vue`, `Library*.vue`, `Song*.vue`) list
  categories and songs, search, favorites, renaming, moving by drag and drop
  (`libraryDrag.ts`, also in the sidebar), deleting with a confirmation, and
  importing; `importJobs.ts` follows an import running in the
  background and shows its progress.

```mermaid
sequenceDiagram
    actor You
    participant Page as A page (e.g. a chord cell)
    participant Engine as audio/engine.ts
    participant Synth as SoundFont synthesizer
    participant Draw as Keyboard / piano roll

    You->>Page: press the play triangle
    Page->>Engine: play(owner, notes with times and ids)
    Engine->>Engine: stop whatever was playing
    Engine->>Synth: load the SoundFont (first time only)
    loop every 40 ms
        Engine->>Synth: notes due in the next 0.25 s
    end
    Engine-->>Draw: which keys and note ids sound now, for this owner
    Draw-->>You: those keys and notes glow
```

## The Python server

`server/app.py` builds the FastAPI app (`just_fantastic serve`). Its routes are
grouped by section, each in its own module:

| Module | Serves |
| --- | --- |
| `study_api.py` | The colors, the Scales pages, and the study PDFs for printing (`/api/print/study/<sheet>`), made once per run. |
| `chords_api.py`, `circle_api.py`, `accompaniment_api.py` | The Chords, Circle of 5ths and Accompaniment pages, computed by the same functions that draw their PDFs. |
| `songwriting_api.py` | The Songwriting pages, their examples as notes to play (over any accompaniment), the hook labs' operations, and a lab's rows printed (`/api/print/songwriting-lab`). |
| `drums_api.py` | The Drumming pages, every groove (`/api/drums/groove/<id>`), the notes a grid plays (`POST /api/drums/events`: swing, offsets, humanize, rolls, flams, chokes, optional chords in an accompaniment style), and a grid printed as it is (`/api/print/drum-grid`). |
| `nav_api.py` | The sidebar's tree of study pages. |
| `library.py`, `library_api.py` | The song library (below), a song's notes for the screen, its chords played in an accompaniment style (`/song/accompany`), and its PDFs, made on demand in the song's `print/` folder. |
| `learn_api.py` | The song page's views: every part of the learn packet (its piano-roll pages split by section, chord chart, chord changes, chord sequence, scales), plain or simplified. |
| `imports.py` | Importing from addresses in the background: one worker, one address at a time, a status for each. |
| `/api/soundfont` | The SoundFont file for the browser. |

**The page data is the PDFs' data.** The study pages are not described twice:
the API modules call `study.py`, `circle_of_fifths.py` and `accompaniment.py`,
which build the same scale blocks, chord voicings, progressions and
accompaniment patterns that `reportlab` draws into the PDFs, and return them as
JSON for the browser to draw. The song page's views work the same way: `learn_api.py`
asks `piano_roll.draw_learn_pages` for its page plan (`plan=`, which draws
nothing), and takes each page's chords from `chord_strip_items` /
`change_strip_items`, the Chord Sequence from `key_guide.chord_timeline_layout`,
and the chord chart and changes from `chord_chart` and `chord_changes`.

**The library** is plain folders, with no database. A category is a folder
(its display name in `.category.json`); a song is a folder holding `song.json`
and the file it was imported from. Paths are checked so nothing outside the
library can be reached. Songs' summaries are kept in memory until their
`song.json` changes, so large libraries list quickly. A new, empty library gets
the example song once, from `src/just_fantastic/examples/drunken_sailor.abc`; a
`.seeded` file in the library remembers that it was added.

**Printing** runs the same output code as the command line: `build.py` holds the
list of outputs and makes them for a song (`build_song`), into the song's
`print/` folder; `outputs/` holds one module per kind of file (`piano_roll.py`
for the learn packet, `chord_chart.py`, `key_guide.py`, `midi.py`, `wav.py`
through FluidSynth, `sheet_music.py` through MuseScore), sharing page parts in
`pdf.py` and colors in `palette.py`. `cli.py` runs the same code from the
command line (`just_fantastic song.mid --output-all`).

## Importers and plugins

**One importer reads every file format.** `importer.load_score_file` reads a
MIDI (`.mid`, `.midi`), ABC (`.abc`), MusicXML (`.xml`, `.musicxml`, `.mxl`) or
Humdrum (`.krn`) file with music21 and builds a `Song`: it picks the melody
line (skipping drum tracks, preferring a track named for the melody), reads
chord symbols or estimates chords bar by bar, and for MIDI evens out note
lengths and spells notes from the key. Files chosen in the import dialog, files
on the command line, files downloaded by a plugin, and the example song all go
through it.

**Plugins bring songs in from addresses.** A plugin (`plugins/base.py`) says
whether it reads an address (`matches`) and reads it (`load`), downloading only
through the cache it is given. `plugins/__init__.py` finds them: first the
folders in `JUST_FANTASTIC_PLUGINS`, then `~/.just_fantastic/plugins`, then
installed packages' entry points, and always the built-in folder
`plugins/builtin/`. The one built-in plugin, `file_by_url.py`, reads a single
MIDI, ABC, MusicXML or Humdrum file from its address; it is an ordinary plugin
file, loaded the same way as any other. A plugin that fails to load is reported
and skipped. `just_fantastic serve --no-plugins` loads only the built-in plugins.

**Downloads happen once.** `fetch.py`'s `DiskCache` keeps every downloaded file
under `~/.cache/just_fantastic/downloads`, keyed by a path the plugin chooses,
and never fetches it again. A plugin can ask for its sites' requests to be
paused (`polite`): the pause is taken once per song, after its downloads and
before the next song's first request to that site, never between the requests
one song needs (`fetch.one_song`); the import shows the wait as progress.

**Songs remember where they came from.** An imported song's `song.json` keeps
its address (`source`) and, for a plugin other than the built-in one, the
plugin's name (`plugin`). Such a song is shown only while that plugin is loaded,
and an address already in the library is skipped instead of imported twice.

```mermaid
sequenceDiagram
    actor You
    participant Dialog as Import dialog
    participant Jobs as server/imports.py
    participant Registry as plugins/__init__.py
    participant Plugin as A plugin
    participant Cache as DiskCache (fetch.py)
    participant Importer as importer.py
    participant Library as library.py

    You->>Dialog: paste addresses, one per line
    Dialog->>Jobs: /api/library/import/check
    Jobs->>Registry: does any plugin read this address?
    Dialog->>Jobs: /api/library/import/urls (category, addresses)
    loop each address, one at a time
        Jobs->>Library: already imported? (its source) then skip
        Jobs->>Registry: find_plugin(address)
        Registry->>Plugin: load(address, cache)
        Plugin->>Cache: get_file / get_text (waits if the site asks)
        Cache-->>Plugin: the file, downloaded once and kept
        Plugin->>Importer: load_score_file(file)
        Importer-->>Plugin: Song
        Plugin-->>Jobs: Song
        Jobs->>Library: add_song(category, song, source, plugin)
    end
    Dialog->>Jobs: poll the job's status
    Jobs-->>Dialog: queued, waiting, downloading, added, skipped or failed, per address
```

## The collections script

`collections/` downloads whole public-domain collections and adds their songs to
the library. It runs only from the command line (`just_fantastic collections`,
`make collections`); nothing in the server imports it.

- `sources.py`: the collections (name, source address, license) and the
  downloader. It asks `fetch.download` for each archive, keeps only the files a
  reader needs in `~/.cache/just_fantastic/collections/<name>/`, and marks the
  folder complete. A collection marked complete is never fetched again; with
  `--force-redownload` the new download goes into a side folder that replaces
  the old one only once it has finished.
- `cli.py`: `list`, `download` (shows each collection's source and license and
  asks before downloading; `--yes` for scripted runs; without a terminal it
  skips) and `add`.
- `catalog.py`: every song in a downloaded collection (composer, title, key)
  from file headers, cached in `.index.json`.
- `readers.py`: one catalog entry into a `Song`, and its original file (a
  score file, or one tune cut out of a book of tunes as ABC).
- `to_library.py`: songs into `Collections/<collection>/<composer>/<song>`,
  each with `song.json` and `original.<ext>`; `.collections_index.json` in the
  library records what was added, so a rerun adds only new songs.

## The study sheets

`study.py` makes the scales and chords sheets; `circle_of_fifths.py` the circle,
its key pages, the poster, the chord wheel and the progressions;
`accompaniment.py` the accompaniment sheets, each style a list of timed notes
per hand (`Style`, `Hit`), with one module per sheet (`accompaniment_organ.py`,
`accompaniment_jazz.py` and the rest). The same objects draw the PDFs, become
the app's pages, and play: an accompaniment style's notes are what the app's play
triangle plays and what its MIDI example holds. Every style is written over C;
`fit_to_chord` moves it to any root, major or minor (notes by the root's
interval to the nearer octave; for the other quality the 3rd, 6th and 7th above
the root move a half step; chord symbols rebuilt by the same rule), and
`accompany_song` plays a song's chords in a style. `songwriting.py` holds the
Songwriting pages (their text, examples and `songwriting.pdf`):
the examples are public-domain tunes in `songwriting_tunes.py` (written in C
from The Public Domain Song Anthology's CC0 lead sheets) and a short song made
up for the pages, played over any accompaniment through `accompany_song`.
`songwriting_labs.py` is the labs' music: melodies as scale steps, the motif
operations and plans, the decorations of a skeleton, Temperley's (2008)
expectation model, the stock figures fitted to a 12-bar blues, the
words-to-rhythm setting, and the workshop's readouts; the API calls it for
every lab press, and `web/src/components/sw/` draws the pages and labs.
`drums.py` is the drum grid's model, shared by the Drumming pages and the
Drum Styles sheets: a `Groove` is a grid (steps per bar, beats, bars) of `Hit`s,
each a General MIDI drum note, a step, a velocity, the limb that plays it, and
optionally a roll (`repeat` 2 to 4), a flam or a choke; a groove also carries its
tempo range, swing, suggested kit, per-row offsets in ms, its Build it up
`layers` and its Try this changes (`TryThis`: rows replaced, swing, offsets).
Grooves are written in the research notes' grid notation and read by
`parse_grid`/`groove`, so a grid in `notes/drumming/` can be pasted into code
as it is; `join` puts grooves end to end (fills, songs), `register` adds one to
`GROOVES`, and `load_all` imports every `drum_*.py` module beside it, which is
where the Drum Styles sheets add theirs. `events` turns a groove into the notes
the browser plays (swing first, then the offsets, then humanize; a flam is a
grace note 25 ms before, a roll splits the step, a choke cuts the ring at the
end of the step, a ritardando and a fade work on the last bars), and
`playability` lists anything one drummer with two hands and two feet couldn't
play (a test runs it over every groove and every Try this). `drumming.py` holds
the Drumming pages and `drumming.pdf` (grids drawn with each row's limb, hits
shaded by loudness); `web/src/components/drums/` draws them: `DrumGrid.vue` is
the grid (editing, tools, loudness lane, mute and solo, offsets, playhead and
lit hits), used by every page, the song, and the workshop.
`drum_styles.py` is the Drum Styles section: a `Sheet` per style (its contents
page: what the style is, where it came from, drummers known for it, and a
`drumming.Page` per groove and fill), the overview, the API's data
(`/api/drum-styles`, `/api/drum-styles/<sheet>`, `/api/drum-styles/<sheet>/page/<page>`,
shaped like the Drumming pages' so `DrumPage.vue` draws both), a PDF per sheet
(`drum-styles-<sheet>`) and one of them all (`drum-styles`). Each sheet is a module
`drum_<sheet>.py` that registers its grooves and calls `add_sheet`; `drum_rock.py`
is the model the others follow. `DrumStylesView.vue` routes the overview
(`DrumStylesOverview.vue`), a sheet's contents (`DrumStyleContents.vue`) and its pages. The drum kit is the
sounds panel's Drums tab (a GS program on channel 10, remembered).
`ensemble.py` is the model for music in several parts, shared by the Arrangement
and Orchestration sections: `INSTRUMENTS` (family, General MIDI
program, full and best range as sounding MIDI numbers, transposition; the ranges
follow the checked table in `notes/arrangement/verify-arrangement.md`), notes in a
short text notation (`notes`: `C4:1 [C4 E4 G4]:2 r:.5`), chord symbols and voicings,
bass and chord parts made from chords (`bass_line`, `chord_part`), and an
`Arrangement`: its `Part`s (a name, an instrument, notes), a drum groove from
`drums.py` looped under them, Build it up `layers` and Try this `Change`s (another
instrument, octaves, mutes, new notes). `range_problems` lists notes an instrument
can't play (a test runs it over every arrangement and every Try this);
`outside_comfort` lists notes outside its best range. `events` gives the browser a
track per part (program, pan, volume) and the timed notes. `stages.py` holds the
seating charts (orchestra both ways, string quartet, band, band with horns, big
band); a part's pan comes from its seat. `arrangement_tunes.py` holds the tunes (When the Saints, Jingle Bells),
written by a script from the anthology's CC0 lead sheets. `arranging.py` is the
An arrangement's drums may change through the song (`drum_changes`: spans of beats, each its own groove; the full band's march grooves are registered in `arranging.py`). An arrangement may ask for a close-up (`zoom`: drum rows and parts on a step grid for two bars; `arranging.zoom_data`, drawn by `ZoomGrid.vue` and `draw_zoom`). Arrangement section: arrangements built from the tunes (answers in the tune's long
notes, a horn background line in contrary motion with close-position parts under it,
a cello countermelody, a three-horn riff in every bar (`horn_riff`); `declash` thins chord notes that rub against the tune), the pages, the workshop's bands (`workshop(tune, band)`, made on request
as `workshop:<tune>:<band>`), and `arrangement.pdf` (each page's first example as a
roll). What's on screen travels as a small `Spec` (an id, a Try this, the
workshop's instruments, octaves and mutes); `server/arrange_api.py` serves the
pages, an arrangement as the screen shows it, its notes (`/api/ensemble/events`)
and a print of it (`/api/print/ensemble?spec=`). The page machinery serves both sections from a `Book`
(`arranging.BOOKS`: label, chapters, pages, the workshop's id prefix and choices, the contents page's example);
`orchestration.py` registers its book: the pieces (Ode to Joy, Eine kleine Nachtmusik, The Swan, Morning Mood, the
Largo, the Mountain King from `notes/arrangement/excerpts.md`; a Bach chorale, K. 545 and K. 458 from the score
library's public-domain scores), the arrangements, the pages, and the workshop (`orch:<piece>:<ensemble>`: each voice
moved by octaves only where its instrument can't reach it). A whole string section is a `violin1`/`violin2`/`violas`/
`cellos`/`basses` instrument on General MIDI's string-ensemble program; solos use the solo programs. An arrangement's
`lead` skips the silent start of a pickup bar, and 6/8 counts beats in eighths (`beat_unit` 8).
`ArrangementView.vue` serves `/arrangement` and `/orchestration` (its `section` prop), and `orchestration.pdf` is
written by `write_book`. `web/src/components/arrange/`
draws them: `ScoreRoll.vue` (every part on one pitch axis, legend with mute, solo,
instrument and octave, the selected instrument's range shaded, playhead and lit
notes) and `StageMap.vue`. The sound engine's `playTracks` puts each part on its
own channel with its program, pan and volume, and puts the chosen instruments back
before any other playback.
`Makefile.study` makes every sheet as a PDF.

## Tests and documentation

`tests/` runs offline (`make test`): no test touches the network, and the MIDI
file a test needs is written by the test. A test checks that every node of the sidebar tree
(`/api/nav`) has an address naming a page that exists; `make check-nav`
(`web/scripts/check-nav.mjs`) clicks every node in headless Chrome, at a laptop
and a full-screen window size, and checks each opens its page. `tests/test_boundary.py` checks that
only `fetch.py` imports networking code and that every source file carries the
license header.

The documentation site is VitePress in `docs/`, built into `web_docs/`
(`make docs`) and published to the `gh-pages` branch (`make publish-docs`). Its
screenshots are taken by `docs/screenshots.py`: it starts the app on a fresh
library with only the built-in plugin and only the example song shown, and
photographs each page with headless Chrome using a throwaway profile.
