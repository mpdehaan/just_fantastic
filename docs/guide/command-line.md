# Command line

The same material can be made without the app:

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

## Study sheets

The study pages' PDFs can be made directly:

```sh
make study                     # every sheet, in output/study/
make -f Makefile.study help    # or one at a time
```

![Page 1 of a learn packet](/screenshots/learn-packet.png)
