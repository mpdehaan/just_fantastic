# Song Library

The library holds your songs, organized in categories and subcategories. It is
a folder of folders on disk (`~/just_fantastic_library` by default; see
[Setup](/guide/setup)): each category is a folder, and each song a folder with
its notes (`song.json`), the file it was imported from, and its printed PDFs.

![A category in the library](/screenshots/library.png)

## Categories

- **New category** (or **New subcategory** inside a category) adds one.
- The sidebar's **Song Library** branch shows every category and song as a
  tree.
- **Rename** changes a category's or song's name; its folder is renamed to
  match.
- **Drag and drop** moves songs and categories: drag a song or a category (in
  the sidebar, in a category's song list, or a category's card) onto another
  category, or onto **Song Library** in the sidebar to move it to the top level.
  A category moves with everything in it.
- **Delete** removes a category (with everything in it) or a song, after a
  confirmation that says what will be deleted.

![Deleting asks first](/screenshots/library-delete.png)

## Favorites and search

- The **star** beside a song marks it as a favorite; press it again to unmark
  it. Stars appear in song lists, on the song's page and in the sidebar.
- The **search field** at the top of the library finds songs by title, artist,
  key or category, across the whole library.
- **Favorites only** limits the search to favorites; on its own, it lists every
  favorite.
- In the sidebar, **Favorites only** under Song Library hides everything that
  is not a favorite.

![Searching the library](/screenshots/library-search.png)

## Importing songs

**Import songs** adds songs to the current category.

![Importing songs](/screenshots/library-import.png)

- **From this computer**: drop files on the page or choose them, in any of the
  [supported formats](#supported-files).
- **From a URL**: addresses, one per line. Each line is marked *can be read* or
  *not recognized* as you type. The built-in plugin reads the address of a MIDI
  or score file; installed [plugins](/guide/plugins) can read other kinds of
  address.

![Importing from addresses](/screenshots/library-import-urls.png)

Addresses are imported in the background, one at a time. A progress panel lists
each address and what happened to it: waiting its turn, waiting for a pause a
site asks for (with a countdown), downloading, added, already in the library, or
not imported (with the reason). The panel can be closed while the import
continues; a small indicator in the corner shows progress and reopens it.
**Cancel the rest** stops the addresses not yet started. Each download is kept,
so an address is never downloaded twice, and an address already in the library
is skipped.

The title and artist come from the file when it names them, otherwise from the
file name; both can be renamed later.

## Supported files

| Format | Extensions |
| --- | --- |
| MIDI | `.mid`, `.midi` |
| ABC notation | `.abc` |
| MusicXML | `.xml`, `.musicxml`, `.mxl` |
| Humdrum | `.krn` |

The same formats can be imported from a file on this computer, from an address
on the web, or on the command line. The song's melody, chords (or estimated
chords, when the file has none), key and tempo are read from the file; the file
itself is kept with the song.

## A song's page

Opening a song shows its piano roll, laid out like the printed learn packet:
rows of bars, a lane for each note of the key, notes colored by scale degree,
and the chords underneath. The play triangle plays the song; notes and chords
light up as they sound, and a playhead follows. Click any note or chord in a
roll to hear it.

The selector above the roll switches between the parts of the learn packet,
each laid out like its printed page:

| View | Shows |
| --- | --- |
| **Whole song** | the piano roll of the whole song (the default) |
| **Sections** | the packet's piano-roll pages, one at a time: a page per section when the song has sections (Verse, Chorus…), with the page's scale keyboards at the top and its chords at the bottom. The play triangle plays just that page; **Loop** repeats it |
| **Chord Chart** | each chord in the order first played, on a keyboard |
| **Chord Changes** | each move between chords: blue keys stay, red keys move |
| **Chord Sequence** | every chord in order, a line per section, a scale keyboard wherever a key begins |
| **Scales** | the scales the song uses, one after another |

The accompaniment icon, beside the sounds icon, chooses how the chords play:
**As written** (the default), **Block chords** on every beat, or any style from
the [Accompaniment](/guide/accompaniment) section, grouped by sheet. The melody
always plays as written. Each chord takes the style's pattern, fitted to that
chord's root and quality (major or minor) by the same rule as the
accompaniment pages; the pattern keeps its place in the bar across chord
changes, so the rhythm runs on unbroken, and each note stops when its chord
ends. Swing styles play swung. The choice applies to every song and every play
triangle (including the library's lists and the Sections view), and is
remembered.

![Choosing an accompaniment style for a song](/screenshots/song-accompany.png)

**Simplified** switches every view to the simplified packet: plain triads and
an easy left hand, with the chord changes at the bottom of each page. The view,
page and switch are kept in the address (for example
`?view=pages&page=1&simple=1`) and remembered for each song. The print icon
lists the PDF matching the current view first.

![The Sections view](/screenshots/song-sections.png)

See [The example song](/guide/example-song).
