# Command line

The same material can be made without the app, from a MIDI, ABC, MusicXML or
Humdrum file (see [Supported files](/guide/library#supported-files)):

```sh
make song SONG=path/to/song.mid
make song SONG=https://example.com/some/tune.mid
```

Each song gets a folder, `output/<artist>/<song>/`, with:

| File | Contents |
| --- | --- |
| `packet/<song>__learn.pdf` | The learn packet: piano roll by section, chord chart, chord changes, chord sequence. |
| `packet/<song>__learn_simple.pdf` | The same with plain triads and an easy left hand. |
| `packet/<song>__chords.pdf`, `__key.pdf`, `__roll.pdf` | The chord chart, chord sequence and piano roll on their own. |
| `sound/<song>.midi`, `.wav` | MIDI (melody and chords) and audio (with FluidSynth). |
| `sound/<song>_orig.mid` | The original MIDI file. |
| `sheet/…` | Sheet music and lead sheets, with `--sheet-music` (needs MuseScore). |

`make song` runs `.venv/bin/just_fantastic SONG --output-directory output
--output-all`; run `.venv/bin/just_fantastic --help` for every option: choosing
outputs, simplified versions, transposing, black-and-white printing and more.

## Adding songs to the library

```sh
make import CATEGORY="Rock/1980s" URLS="https://example.com/songs/one.mid https://example.com/songs/two.mid"
```

This runs `.venv/bin/just_fantastic import URL... --category "Rock/1980s"`. The
category is given by name and made if it does not exist; each address is
reported as added, already in the library, or failed (with the reason). Options:
`--library DIR`, `--title` and `--artist` (one address only).

## Study sheets

The study pages' PDFs can be made directly:

```sh
make study                     # every sheet, in output/study/
make -f Makefile.study help    # or one at a time
```

![Page 1 of a learn packet](/screenshots/learn-packet.png)

## Public-domain collections

```sh
just_fantastic collections list
just_fantastic collections download [NAME...] [--yes] [--force-redownload] [--composer grieg]
just_fantastic collections add [NAME...] [--composer reels] [--library DIR]
```

`download` asks before each collection, showing its source and license; `add`
puts the downloaded songs in the library. `make collections` runs both. See
[Public-domain collections](/guide/collections).

