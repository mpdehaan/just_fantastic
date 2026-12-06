# Public-domain collections

The collections script downloads whole collections of public-domain and openly
licensed music (lead sheets, folk tunes, classical scores) and adds their songs
to the Song Library. It is a command-line script: the app and its server never
download collections.

## Download and add

From the just_fantastic folder:

```sh
make collections                          # every collection, asking before each one
make collections NAMES="joplin nottingham" # only these
make collections-list                     # what there is, with sources and licenses
```

Before each download the script shows the collection, where it is downloaded
from, its license and its rough size, and asks:

```text
joplin: Scott Joplin (KernScores) - piano rags
  source:  https://codeload.github.com/craigsapp/joplin/tar.gz/main
  license: public-domain music; Humdrum encoding by Craig Stuart Sapp
  size:    about 1 MB
  Download it? [y/N]
```

Pressing Enter (or anything but `y`) skips it. Collections already downloaded
are not asked about or downloaded again. After downloading, the songs are added
to the library.

| Option | Effect |
| --- | --- |
| `NAMES="a b"` | Only these collections (names as in the table below). |
| `YES=1` | Download without asking, for scripted runs. Without it, and without a terminal to answer in, every download is skipped. |
| `FORCE_REDOWNLOAD=1` | Download the collections again even though they are already here (still asking first, unless `YES=1`). The old copy is replaced only once the new download has completed. |
| `COMPOSER=x` | For Mutopia, the composer whose pieces to fetch (`grieg`); when adding, only that composer or tune type (`reels`). |
| `LIBRARY=DIR` | The library to add to (default `~/just_fantastic_library`). |

The same from the command line:

```sh
just_fantastic collections list
just_fantastic collections download [NAME...] [--yes] [--force-redownload] [--composer grieg]
just_fantastic collections add [NAME...] [--composer reels] [--library DIR]
```

Collections are kept in `~/.cache/just_fantastic/collections` (or
`--dir DIR`, or `JUST_FANTASTIC_COLLECTIONS=DIR`).

## In the library

Songs go under the category **Collections**, then the collection, then the
composer or tune type:

```text
Collections/
  Scott Joplin/
    Scott Joplin/
      The Entertainer/
        song.json
        original.krn
  Nottingham Music Database/
    Jigs/ ...
```

Each song's folder holds a copy of its own file (`original.krn`,
`original.abc`, `original.mxl` …); a tune from a book of tunes is cut out into
an ABC file of its own. Running the script again adds only songs not added
before, and a song you delete is not added back. Songs that cannot be read are
listed in `errors.txt` in the collections folder (or the file named by
`JUST_FANTASTIC_ERRORS`).

The Session's 23,000 tunes are added only when named
(`make collections NAMES=thesession COMPOSER=reels`). Mutopia has no single
download: name a composer, and each piece's MIDI file is downloaded when its
song is added.

## The collections and their licenses

| Name | Collection | License |
| --- | --- | --- |
| `song-anthology` | Public Domain Song Anthology, lead sheets of old popular songs | CC0 (waived by David Berger and Chuck Israels) |
| `openewld` | OpenEWLD, open Wikifonia lead sheets | Public-domain scores; MIT for the database |
| `nottingham` | Nottingham Music Database, English and American folk tunes in ABC | GPL-3.0 (cleaned by Jukedeck) |
| `thesession` | The Session, Irish and other session tunes in ABC | Published openly by The Session for reuse; the tunes are traditional |
| `joplin` | Scott Joplin piano rags (KernScores) | Public-domain music; Humdrum encoding by Craig Stuart Sapp |
| `chopin-mazurkas` | Chopin mazurkas (KernScores) | Public-domain music; Humdrum encoding by Craig Stuart Sapp |
| `haydn-piano-sonatas` | Haydn piano sonatas (KernScores) | Public-domain music; Humdrum encoding by Craig Stuart Sapp |
| `mozart-piano-sonatas` | Mozart piano sonatas (KernScores) | Public-domain music; Humdrum encoding by Craig Stuart Sapp |
| `beethoven-piano-sonatas` | Beethoven piano sonatas (KernScores) | Public-domain music; Humdrum encoding by Craig Stuart Sapp |
| `bach-chorales` | Bach 370 chorales (KernScores) | CC BY-NC-SA 4.0, edited by Craig Stuart Sapp |
| `mutopia` | The Mutopia Project, engraved public-domain scores | Public domain or Creative Commons, piece by piece |

Each collection's license applies to its files and to the songs made from
them; the Bach chorales may not be used commercially.
