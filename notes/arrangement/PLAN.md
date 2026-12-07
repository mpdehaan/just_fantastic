# Arrangement and Orchestration: plan and status

## Aim
Show how music is spread across a band or an orchestra: where each instrument sits (on
stage and in pitch), what each part does, and how a piano piece or a tune with chords
becomes a band or orchestral arrangement. It teaches by playing: every example can be
heard, with parts muted, soloed and added one at a time. Nothing a user makes is saved.

## Decisions (7 December 2026)
- 79 A: two sections, **Arrangement** (bands) then **Orchestration**, as Drumming and
  Drum Styles are split.
- 80: ear games are not in the first version; they are on IDEAS.md, with an ear
  training app.
- 81 A: parts are shown as a multi-part piano roll in the existing look; no staff
  notation.
- 82 B: print only, no MIDI download. MIDI export from any piano roll is on IDEAS.md.
- 83 A: a research pass first, written into this folder with verify passes as for
  Drumming; only verified claims are attributed on pages.
- 84 A: built after Drum Styles.
- 87 B: Drum Styles is built first, as 84 A said.
- 91 A: real public-domain music, the composer named. The owner asks for the basic,
  well-known tunes most people know rather than obscure pieces (no ragtime).
- 92 A: workshops change each part's instrument, octave, mute and solo, with Build it up
  and Try this; no drawing notes.
- 93 A: shared tools and Arrangement first, shown to the owner, then Orchestration.
- 94 A: parts are panned to their seats by default.
- Pieces chosen (all US public domain): Simple Gifts (Shaker tune, 1848; the owner's
  suggestion; arranged fresh, never after the well-known 20th-century setting), Ode to
  Joy (Beethoven, 1824), Für Elise (Beethoven), the opening of Mozart's K. 545, Canon in
  D (Pachelbel), Amazing Grace, When the Saints Go Marching In, Jingle Bells, a Bach
  chorale. No made-up songs in either section (owner, 7 December 2026): verse-chorus form
  is taught on public-domain songs that have both (Jingle Bells, Oh! Susanna).
  The owner also asks for variety: a different well-known classical piece wherever it
  shows the point best, e.g. In the Hall of the Mountain King (Grieg, 1875: the
  crescendo), Morning Mood (Grieg: flute and oboe trading the tune), the Largo of the New
  World Symphony (Dvořák, 1893: English horn) and The Swan (Saint-Saëns, 1886: cello) on
  the instrument pages, Eine kleine Nachtmusik (Mozart: strings and seating). Short
  excerpts, entered by hand and checked against public-domain scores.
- 86 (all sections): teach generic styles; no copyrighted song or record is named or
  reproduced. Examples are public-domain pieces (US: published before 1931), never made up.

## Proposed design (7 December 2026; for the owner to confirm)

### Shared tools (built first; both sections use them)
- **ensemble.py**, the model, as drums.py is for drums: every instrument (family, General
  MIDI program, sounding range, comfortable range, written transposition, seat and pan,
  family color, from the verify pass's range table); a **part** (an instrument and its
  notes); an **arrangement** (parts, tempo, meter, a drum groove from Drum Styles, section
  marks, Build it up layers, Try this changes such as another instrument, an octave up,
  a part muted, the chord respaced). A **range check**, like the drums' playability check:
  a test runs it over every ready-made arrangement, and notes outside an instrument's
  comfortable range appear only in examples made to show it.
- **Playback**: up to 15 instruments at once, each on its own channel with its program
  and its pan (from its seat), plus drums on channel 10. Doubled players share a channel.
- **Score roll** (one lane per instrument, colored by family, like the drum grid): the
  lane shades the instrument's comfortable range, its extremes, and notes it can't play;
  mute and solo per lane; Build it up and Try this; a playhead and lit notes; click a
  note to hear it.
- **Stage map**: seating charts (orchestra with violins together, violins left and right,
  string quartet, rock band, horn section, big band); seats light while they sound; click
  a seat to hear that instrument alone.
- **Range keyboard**: Keyboard.vue with an instrument's range painted on it, written and
  sounding for transposing instruments.
- Printing: each page prints as the app shows it (rolls and stage maps drawn like the
  drum grids), a PDF per section.

### Material (decision 86 and the owner: public domain only)
- Well-known public-domain tunes (see decision 91): entered by hand as melody and chords,
  or read from the scores installed with the score library (a Bach chorale, K. 545).
- Songs from the user's own library in the workshops, with parts made by the
  accompaniment engine.

### Arrangement (bands)
1. The band: stage maps (rock band, horn section, big band) and a pitch map of every
   instrument's range stacked on one keyboard.
2. The jobs: beat, bass, chords (harmonic filler), melody, and a signature riff (the
   novelty layer), built up one at a time over a well-known tune.
3. Bass: roots on the 1, roots and fifths, walking, locking with the kick.
4. Chords: block, strummed, sparse and busy comping, pads; two chord instruments leaving
   room (the overlap shaded).
5. Answers and countermelodies: the melody's gaps highlighted, answers placed in them.
6. Horn section: sizes, unison to a stab, thirds and sixths under the tune, hits on the
   drums' accents.
7. Through a song: an arrangement timeline (sections against instruments, each cell on
   or off): sparse verse, building pre-chorus, full chorus, breakdown, bigger last chorus.
8. Workshop: a library song, a band, a style per role; mute, solo, swap; print.

### Orchestration
1. The orchestra: families, the two seatings (heard panned), section sizes.
2. The instruments: a page per family; each instrument's range and registers to hear
   (low, middle, high), and transposing instruments written against sounding.
3. Spacing: wide low and close high, against a muddy chord and an empty middle.
4. Doubling: unison pairs, octave pairs as buttons (one reversed, to hear it wrong).
5. Textures: one line, melody and accompaniment, independent lines, antiphony,
   dovetailing.
6. A crescendo: strings, then woodwinds, then brass; a colour held back.
7. Chorale to orchestra: a Bach chorale for strings, brass choir, woodwinds, then tutti
   with doublings.
8. Piano to orchestra: the K. 545 opening split into melody, bass and the Alberti
   figure, then translated (held strings and a moving viola, the tune on violins and
   flute); the pedal as held notes.
9. A string quartet: four real lines, each soloable.
10. One tune, several ensembles: the hymn for strings, wind quintet, brass choir and full
    orchestra, switchable while it plays.
11. Workshop: a chorale, the hymn or a library song; an ensemble; give each layer to an
    instrument; range warnings; print.

## Status
- First research pass done (7 December 2026): five files here, listed in notes/README.md.
  Next: a verify pass on what it left open (see the end of each file).
- Nothing built.

## Built (7 December 2026)

Arrangement (bands), 13 pages, as decision 93 A asks, before Orchestration:

- `ensemble.py` (parts, instruments, ranges, notes notation, chords, the range check),
  `stages.py` (seating; parts are panned to their seats, 94 A), `arrangement_tunes.py`
  (Simple Gifts, When the Saints, Jingle Bells, from the CC0 anthology), `arranging.py`
  (pages, arrangements, workshop, PDF), `server/arrange_api.py`, the score roll and
  stage in `web/src/components/arrange/`, multi-track playback in the sound engine.
- Ranges follow `verify-arrangement.md`. The tests hold every part, every Try this and
  every workshop band inside the full range. Rimsky-Korsakov's best ranges are narrow
  (the flute's starts at D5), so notes outside them are flagged on screen, not failed
  by the tests (a change from the design's "only in examples made to show it").
- The workshop's bands: rock, acoustic, with horns, jazz combo. Library songs in the
  workshop are not built yet.
- Orchestration waits for the owner to see Arrangement (93 A). Its excerpts are being
  transcribed from public-domain scores into `excerpts.md`.

## The owner's first look (7 December 2026)

- Simple Gifts dropped: it "has no chance of becoming a band song". Every band example is
  now When the Saints (Jingle Bells stays for verse and chorus); the workshop has the two.
- Parts that sat out every other bar felt wrong. A bug did it to the strum (a chord longer
  than a bar was strummed in its first bar only); the riff and the horns did it by design
  (horns only in the tune's long notes). Now: the strum covers every bar, the riff is a
  boogie figure in every bar, and the horns play a soft background all the way through
  (a chord-note line in contrary motion, with close parts under it), quieter than the
  voice. A test checks no part drops out for a bar, and that backgrounds stay under the
  voice and never make a semitone, major seventh or tritone against it.
- The trumpet answers clashed: in the singer's range and too bright. Answers are now a
  trombone an octave lower and softer; the trumpet is a Try this, to hear the difference.
- 98 A: the two Grieg pieces in Orchestration use the notes of Grieg's piano
  arrangements, their instrument parts marked simplified, until the orchestral score is
  read.

## The owner's second look (7 December 2026)

- The boogie riff ran up and down the chord and clashed: replaced by rock and roll's
  root-fifth/root-sixth figure on two low strings, swung, over a shuffle (the sixth left out
  where it rubs against the tune). The owner suggested a riff would rather be horns.
- "On the off-beats" had a ska groove whose open hi-hat hit with every chord: the keyboard
  sounded like one keyboard-and-cymbal instrument, and the tune is not ska. Now it is the
  plain two-beat of the other examples (oom-pah).
- Audit of every example and Try this: chord notes a semitone or tritone from the tune are
  thinned (declash, as a player would leave them out), bass passing notes that rub move to
  the nearest note that doesn't; the stabs' lower horns skip notes that rub; "Give each its
  own place" moved the piano above the tune, against the page's own lesson, and now splits
  the room between bass and tune. What remains on purpose: the clash examples on Leaving
  room, the trumpet answers and "Louder than the singer".
- 100 A: close-ups for Bass lines, Comping, Horn stabs, Four jobs. 101 A: workshop close-up
  in IDEAS.md.
- 102 B: the guitar riff sounded country and twangy; the riff is now three horns
  (fifth, sixth, fifth: two quick notes off the beat and a held one, in every bar, under
  the voice, chord notes underneath).
- The close-ups drew each part on one line, hiding a walking bass's motion: part rows are
  now a small roll (each note at its pitch). That showed the clash-thinning moving a bass
  note off its chord (B♭ under G7); a moved bass note now stays a chord note.
- 103 A: a last Arrangement chapter, "The full band": When the Saints for a marching band
  (piccolo, flutes, clarinets, saxes, trumpets, horns, trombones, tuba, bells, snare, bass
  drum, cymbals), Build it up from one trumpet, a seating chart, a tuba-and-bass-drum close-up.
  104 A: research first (notes/arrangement/marching-band.md). The owner: some marching band
  arrangements are so busy they stop sounding like the tune, others keep it clear; play a
  couple of contrasting variations if the research supports them.
- Built: "The full band" chapter (A marching band, Clear or busy, Chorus by chorus) from
  marching-band.md; a New Orleans street-band version is a possible fourth.
- 105 B: big band goes on the ideas list; Orchestration is next.
- 106 A: Orchestration as designed (7 chapters: the orchestra; the instruments; building
  blocks; crescendo; arranging for orchestra; one tune, several ensembles; workshop), with
  verify-orchestration.md's corrections. 107 A: GM string ensemble for sections, the solo
  violin for solos and the quartet, said on the page. 108 B: all seven chapters in one go.
- Built 2026-12-07: Orchestration, 17 pages in 7 chapters (orchestration.py), 32 examples,
  the workshop (chorale, Ode to Joy, K. 545 for strings, wind quintet, brass quintet, full
  orchestra, piano). Parts read from no score are labelled simplified or "written here";
  the Mountain King build keeps one tempo so the instruments can be heard being added.
