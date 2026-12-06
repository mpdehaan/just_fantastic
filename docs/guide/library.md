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

- **From this computer**: drop files on the page or choose them. MIDI files
  (`.mid`, `.midi`) are the main format; MusicXML, ABC and Humdrum files work
  too.
- **From a URL**: the address of a single MIDI or score file. Installed
  [plugins](/guide/plugins) can read other kinds of address.

The title and artist come from the file when it names them, otherwise from the
file name; both can be renamed later.

## A song's page

Opening a song shows its piano roll, laid out like the printed learn packet:
rows of bars, a lane for each note of the key, notes colored by scale degree,
and the chords underneath. The play triangle plays the song; notes and chords
light up as they sound, and a playhead follows. Below the roll, each chord is
shown on a keyboard. See [The example song](/guide/example-song).
