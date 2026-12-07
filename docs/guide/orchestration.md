# Orchestration

Writing for an orchestra: the four families and where they sit, what each
instrument sounds like low, middle and high, how to space a chord and double a
tune, how an orchestra grows louder, and how to turn voices, a piano piece or a
string quartet into orchestral parts. Every example is public-domain music by a
named composer: Beethoven, Bach, Mozart, Grieg, Dvořák and Saint-Saëns.

![The Orchestration contents](/screenshots/orchestration.png)

| Chapter | Pages |
| --- | --- |
| The orchestra | The orchestra, Where the strings sit |
| The instruments | Strings, Woodwinds, The bottom of the orchestra, Low, middle and high |
| Building blocks | Spacing a chord, Doubling a tune, Textures |
| Getting louder | Adding instruments, The great build |
| Arranging for orchestra | From voices to orchestra, From piano to orchestra, A string quartet |
| One tune, several ensembles | One tune, several ensembles |
| Workshop | Workshop |

## The music

| Piece | Used for |
| --- | --- |
| Beethoven, Symphony No. 9: Ode to Joy | The whole orchestra; the four statements, from cellos and basses alone to everyone; doubling; one tune for several ensembles |
| Mozart, Eine kleine Nachtmusik | Strings and their seating; a texture change from octaves to a tune with accompaniment |
| Saint-Saëns, The Swan | The cello |
| Grieg, Morning Mood | Flute, then oboe an octave lower |
| Dvořák, Symphony No. 9, Largo | The English horn over muted strings |
| Grieg, In the Hall of the Mountain King | The bottom of the orchestra; a long build |
| Bach, a chorale from the St Matthew Passion | Four voices on strings, brass, woodwinds and everyone |
| Mozart, Piano Sonata K. 545 | A piano piece shared out to strings |
| Mozart, String Quartet K. 458 | Four solo players |

Where a page uses parts that were not read from a score (the harmony under Ode
to Joy, the chords under Morning Mood, the middle of the Mountain King's build),
it says so: *simplified* or *written here*.

![Adding instruments: Ode to Joy's four statements](/screenshots/orchestration-statements.png)

## The pages

Each page works like an Arrangement page: an example on the score roll, **Build
it up** and **Try this**, **M** and **S** to mute and solo, and a click on a part's
name to shade its instrument's range. Every part sounds from its seat on the
stage.

- **The orchestra** and **Where the strings sit** show the seating; click a
  player to hear that part alone. Eine kleine Nachtmusik plays with the violins
  together and with the violins left and right.
- **Low, middle and high** plays one tune in the clarinet's three registers.
- **Spacing a chord** plays the same chords wide at the bottom, muddy, and with
  an empty middle; **Doubling a tune** ends with a pair the wrong way round.
- **From piano to orchestra** has a close-up of Mozart's broken chords against
  the cellos' held notes.
- **One tune, several ensembles** carries on from the same place when you switch
  ensemble while it plays.

A whole string section plays on General MIDI's string-ensemble sound; solo
strings (The Swan's cello, the quartet) use the solo sounds.

![From piano to orchestra, with the close-up](/screenshots/orchestration-piano.png)

## The workshop

Pick a piece (a Bach chorale, Ode to Joy, Mozart's K. 545) and an ensemble
(strings, wind quintet, brass quintet, full orchestra, piano). Each voice of the
piece goes to one instrument, moved an octave only where the instrument can't
reach it. Change any part's instrument and octave, mute or solo it, and print the
result. Nothing is saved.

![The orchestration workshop](/screenshots/orchestration-workshop.png)

**From the research** appears only where a source confirmed the finding:
Rimsky-Korsakov's *Principles of Orchestration* (English edition 1922),
Forsyth's *Orchestration* (1914), *Open Music Theory*, and the scores read for
the excerpts.

## Printing

The print icon opens `orchestration.pdf` at the page on screen; **Print** above a
roll prints what's on screen. From the command line:

```sh
python -m just_fantastic.study orchestration --output output/study/orchestration.pdf
```
