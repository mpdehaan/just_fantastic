# Drum Styles

The typical grooves and fills of each style, on the same drum grid as the
[Drumming](/guide/drumming) section. Each style is a sheet: a contents page,
then a page per groove and one for the style's fill. The last sheet, **Drum
Solos**, builds solos from the rudiments.

![The Drum Styles overview](/screenshots/drum-styles.png)

| Sheets |
| --- |
| Rock, 60s Pop and Motown, Pop, Funk, R&B and Soul, Disco, House and Techno, Hip-hop, Reggae and Ska, Latin, Jazz, Blues, Country, Metal, Breakbeat and Drum & Bass, Afrobeat, Ballads, Drum Solos |

The overview has a card per style; the triangle on a card plays its first
groove. A style's contents page says what holds the style together, where it
came from and which drummers are known for it, with a card for each page and
the first groove on the grid.

![A style's contents page](/screenshots/drum-styles-sheet.png)

## A groove page

Each page has one groove (sometimes with another to compare), what to listen
for, and the grid with **Build it up** and **Try this**, as on the Drumming
pages. **From the research** appears only where a source confirmed a finding.

![A groove page](/screenshots/drum-styles-groove.png)

The grooves are generic teaching patterns of each style, not transcriptions
of records; no song or record is named. A groove marked **simplified** is a
fair outline that no source confirmed step by step: check it with a teacher or
a recording.

## Printing

Each style prints as its own PDF (`drum-styles-rock.pdf` and so on), opened
at the page on screen; the overview's print icon opens every style in one PDF.
From the command line:

```sh
python -m just_fantastic.study drum-styles-rock --output output/study/drum_styles_rock.pdf
python -m just_fantastic.study drum-styles --output output/study/drum_styles.pdf
```
