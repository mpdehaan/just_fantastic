# Arrangement

Arranging a tune for a band: who plays what, where they stand, and how that
changes through a song. The examples arrange When the Saints Go Marching In
(and Jingle Bells, for verse and chorus), public-domain tunes from the CC0
Public Domain Song Anthology, for a small band you can hear, take apart and
change.

![The Arrangement contents](/screenshots/arrangement.png)

| Chapter | Pages |
| --- | --- |
| The band | The band, Four jobs and a riff |
| Bass | Bass lines, Bass and kick drum |
| Chords | Playing the chords, Leaving room |
| Answers and countermelodies | Answers in the gaps, A countermelody |
| Horn section | Horns in octaves, Horns in harmony and stabs |
| Through a song | Verse and chorus |
| The full band | A marching band, Clear or busy, Chorus by chorus |
| Workshop | Arrangement workshop |

## The full band

The last chapter arranges When the Saints for a marching band: piccolo, flutes,
clarinets, alto saxes, horns, trumpets, trombones, euphonium, tuba, bells,
snare, bass drum and cymbals, seated as a concert band. Three versions play
against each other:

- **Clear**: the tune in the trumpets and clarinets with the flutes an octave
  up, short soft off-beats, and the euphonium answering only in the tune's long
  notes.
- **Busy**: every section moving and loud, the tune left in the middle. Try
  this quiets everything else to show the tune is still there.
- **Chorus by chorus**: four times through, a layer added each time (clarinets
  alone, then trumpets and off-beats, then the full band, then piccolo and
  euphonium lines around the tune), ending on a stinger.

The drums change through the song, and the march beat (snare, bass drum on 1
and 3, cymbals with it, lightly) runs at 120.

![A marching band](/screenshots/arrangement-full-band.png)

## The score roll

Each example is drawn on a score roll: every part on one pitch axis, in its own
color, so you can see which part is high, which is low, and where parts
collide. The chord names run above the roll, and a song's sections above them.

- **Close up**: where the drums and a part lock together (bass lines, the bass and
  the kick drum, comping, horn stabs, the riff), two bars are drawn again under the
  roll on a step grid, a column per sixteenth note (per triplet when the music
  swings): each drum on its own line, each part as a small roll so you can see its
  notes move, and the columns where a note lands on the drum shaded. Its play
  button loops just those bars.
- **Build it up** brings the parts in one at a time; **Try this** changes one
  thing (another instrument, an octave, a part moved or muted).
- **M** and **S** mute or solo a part.
- Hover over the roll to see the note under the mouse named under the roll's
  right edge (E5, say), and which parts are playing it.
- Click a part's name to shade its instrument's range: pale for every note it
  can play, darker for where it sounds best. Notes outside the darker band are
  outlined, and the roll warns about any note outside the full range.
- Each part sounds from its place on the stage, left to right.

![The band, on the roll and on the stage](/screenshots/arrangement-band.png)

On the band page a stage shows where each player usually stands, seen from the
audience; click a player to hear that part alone.

## The workshop

Pick a tune and a band (rock, acoustic, a band with horns, a
jazz combo), and the workshop writes a starting arrangement. Change any part's
instrument and octave, mute or solo it, and print the result. Nothing is saved.

![The arrangement workshop](/screenshots/arrangement-workshop.png)

**From the research** appears only where a source confirmed the finding; the
instrument ranges follow a checked table (Rimsky-Korsakov's *Principles of
Orchestration*, 1922, and other sources noted in the research).

## Printing

The print icon opens `arrangement.pdf` at the page on screen; **Print** above a
roll prints what's on screen (an example or the workshop, with the stage). From
the command line:

```sh
python -m just_fantastic.study arrangement --output output/study/arrangement.pdf
```
