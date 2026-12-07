# Arrangement notes: orchestral excerpts for the orchestration lessons

Short excerpts of six public-domain pieces, for lessons on who plays the tune and
what goes on underneath. Transcribed 2026-12-07 (first pass). Marks as in
`instruments-and-ranges.md`, applied here per excerpt:

- **VERIFIED**: every note was read from a public-domain score named below
  (a LilyPond source read as text, or a scan read at high magnification; for scans,
  staff-line and notehead positions were also measured in pixels where the eye
  was unsure).
- **PARTLY VERIFIED**: the notes were read from a score, but not from the
  orchestral score (for example, the composer's own piano arrangement), or only
  part of the excerpt was read. The note says which part.
- **UNVERIFIED**: no score was read. Nothing is given.

**Note format.** Sounding pitch, middle C = C4. Tokens `pitch:beats`, beats in
quarter notes (`C4:1` quarter, `F#5:.5` eighth, `Bb3:1.5` dotted quarter);
`r:beats` rest; `[C4 E4 G4]:2` chord; `|` bar line. Tied notes are written as one
longer note. Grace notes and ornaments are left out unless stated. Chord symbols
are ours (JUDGMENT) unless the note says they were read from the harmony.

**Sources not used.** IMSLP's own pages answered with a bot check, so no file was
fetched from IMSLP directly; scans came from Wikimedia Commons and the Internet
Archive, and typeset sources from the Mutopia Project (LilyPond text). All
downloads went to a scratch folder outside the project.

---

## 1. Beethoven, Symphony No. 9, finale: the "Freude" theme

**Sources read.**
- First edition of the full score: Mainz: B. Schott's Söhne, [1826], plate 2322.
  Scan on Wikimedia Commons, "Beethoven - Symphonie Nr.9, Partiturerstausgabe 1826.pdf"
  (pages 101–102 of the print, PDF pages 103–104):
  https://commons.wikimedia.org/wiki/File:Beethoven_-_Symphonie_Nr.9,_Partiturerstausgabe_1826.pdf
- Cross-check, with bar numbers: Eulenburg study score of the fourth movement,
  plate E.E. 3611 (early 20th century; Commons dates the work, not the print),
  "Beethoven op125,4 score modern.pdf", printed pages 271–274:
  https://commons.wikimedia.org/wiki/File:Beethoven_op125,4_score_modern.pdf
- First published 1826 (the Schott first edition above). VERIFIED (title page
  description on Commons; plate number on the pages read).

**Excerpt: the first statement, bars 92–115 (24 bars). VERIFIED.**
Both editions agree on every note and rhythm. Cellos and double basses alone,
*p*, in unison (the basses sound an octave lower than written; pitches below are
the cello's).

- Marking: *Allegro assai*, half note = 80 (printed in both editions).
- Time: alla breve (2/2); beats below are counted in quarter notes, so the
  tempo is quarter = 160.
- Key: D major. No pickup.

```
F#3:2 G3:1 A3:1 | A3:1 G3:1 F#3:1 E3:1 | D3:2 E3:1 F#3:1 | F#3:1.5 E3:.5 E3:2 |
F#3:2 G3:1 A3:1 | A3:1 G3:1 F#3:1 E3:1 | D3:2 E3:1 F#3:1 | E3:1.5 D3:.5 D3:2 |
E3:2 F#3:1 D3:1 | E3:1 F#3:.5 G3:.5 F#3:1 D3:1 | E3:1 F#3:.5 G3:.5 F#3:1 E3:1 | D3:1 E3:1 A2:1 F#3:1 |
F#3:1 F#3:1 G3:1 A3:1 | A3:1 G3:1 F#3:1 E3:1 | D3:2 E3:1 F#3:1 | E3:1.5 D3:.5 D3:2 |
E3:2 F#3:1 D3:1 | E3:1 F#3:.5 G3:.5 F#3:1 D3:1 | E3:1 F#3:.5 G3:.5 F#3:1 E3:1 | D3:1 E3:1 A2:1 F#3:1 |
F#3:1 F#3:1 G3:1 A3:1 | A3:1 G3:1 F#3:1 E3:1 | D3:2 E3:1 F#3:1 | E3:1.5 D3:.5 D3:1 A3:1
```

Points worth teaching, as printed:
- Bars 92 and 96 begin with a **half note** F#3 (the two repeated F#s of the
  sung tune are one note here), but bars 104 and 112 have four quarters
  F#–F#–G–A.
- Bar 103 (and 111) ends D–E–low A–F#: the F# is slurred into the next bar.
- The last bar (115) ends D3 then A3, a lead-in to the second statement.

Implied harmony (JUDGMENT; the statement is unaccompanied, so no chords were
read): bars 1–3 D, bar 4 A; bars 5–7 D, bar 8 D; bars 9–12 roughly A–D–A–A.
Better to show no chords on this excerpt in the app, since the point is a bare
melody.

**Who plays the first statements.** VERIFIED (Eulenburg pp. 271–273, checked
against the 1826 edition for the first two).
1. Bar 92: cellos and basses alone, *p*, the whole orchestra silent.
2. Bar 116: violas and cellos in unison, an octave higher (from F#4), *p*,
   arco; first bassoon plays a countermelody above them; the double basses
   leave the tune and play a separate bass line (*sempre p*).
3. Bar 140: first violins take the tune (*p dolce*); second violins add a
   running eighth-note countermelody; violas, cellos and basses accompany; the
   bassoons add short phrases between.
4. Bar 164: full orchestra, *f*: the tune in the woodwinds (flutes on top,
   oboes, clarinets and bassoons in harmony) with horns and trumpets, timpani
   marking the beat, and the strings in short off-beat chords and a
   rhythmic bass.

## 2. Grieg, *Peer Gynt* Suite No. 1, "In the Hall of the Mountain King"

**Sources read.**
- Grieg's own piano arrangement (the suite "adapted for concert performance and
  arranged for pianoforte by the composer"), as typeset by the Mutopia Project
  from The University Society, 1918; LilyPond source read as text:
  https://www.mutopiaproject.org/ftp/GriegE/O46/Dans_l_antre_du_roi_de_la_montagne/Dans_l_antre_du_roi_de_la_montagne.ly
- The orchestral full score (Leipzig: C. F. Peters, [1888], plate 7188) exists
  in scans, but none could be fetched (IMSLP bot check; no other copy found on
  Commons or the Internet Archive). The orchestral facts below come from an
  encyclopedia article.
- First publication of the orchestral suite: Peters, [1888], plate 7188, per the
  IMSLP work page's file list. VERIFIED (secondary).

**Excerpt: the theme, bars 2–9 of the piano arrangement. PARTLY VERIFIED**
(notes VERIFIED from Grieg's piano arrangement; the orchestral octave and
doubling are not verified).

- Marking: *Alla marcia e molto marcato*; the Mutopia file adds quarter = 138
  (an editor's figure, not checked against the print), later *Più vivo*
  quarter = 154 and *sempre stretto sin al fine*.
- Time 4/4, key B minor. Bar 1 is a held *p* octave F#3/F#4 with a fermata;
  the theme starts on the downbeat of bar 2 (no pickup).
- Every note staccato, *pp*.

```
B1:.5 C#2:.5 D2:.5 E2:.5 F#2:.5 D2:.5 F#2:1 | E#2:.5 C#2:.5 E#2:1 E2:.5 C2:.5 E2:1 |
B1:.5 C#2:.5 D2:.5 E2:.5 F#2:.5 D2:.5 F#2:.5 B2:.5 | A2:.5 F#2:.5 D2:.5 F#2:.5 A2:2 |
B2:.5 C#3:.5 D3:.5 E3:.5 F#3:.5 D3:.5 F#3:1 | E#3:.5 C#3:.5 E#3:1 E3:.5 C3:.5 E3:1 |
B2:.5 C#3:.5 D3:.5 E3:.5 F#3:.5 D3:.5 F#3:.5 B3:.5 | A3:.5 F#3:.5 D3:.5 F#3:.5 [A2 A3]:2
```

- The piano arrangement plays the second four bars an octave higher than the
  first. For the app, either keep that (it shows the climb in register) or put
  all eight bars in one octave; the orchestral octave is UNVERIFIED.
- Chords (JUDGMENT, from the left hand, which alternates B0–F#1 quarters, then
  D1–A1 in bar 5): bars 2–4 Bm (the E#/C♮ chromatic notes over it), bar 5 D;
  same for bars 6–9.

**Who plays it and how the piece builds.**
VERIFIED (secondary: English Wikipedia, "In the Hall of the Mountain King",
read 2026-12-07): the theme starts slowly and quietly in the lowest registers,
in cellos, double basses and bassoons; it is then varied and transposed up a
fifth (F# major); the two groups of instruments move through different octaves
until they meet at the same pitch; the tempo speeds up to a prestissimo end,
louder and more frantic.
Read in the piano arrangement (VERIFIED): bars 10–17 are the theme moved up a
fifth (F#–G#–A#–B–C#…); the theme returns *pp*, then in the treble, then with
octaves and chords; *cresc.* and *mf* in the middle; *Più vivo* with *sempre
stretto sin al fine*; it ends *ff*.
Not verified: which orchestral instruments enter when, and the horn and string
accompaniment (UNVERIFIED; needs the Peters full score).

## 3. Grieg, *Peer Gynt* Suite No. 1, "Morning Mood" (Morgenstimmung)

**Sources read.**
- Grieg's own piano arrangement of the suite, Schirmer's Library vol. 205,
  "edited and fingered by Louis Oesterle", copyright 1899 by G. Schirmer
  (printed page 3). Scan: University of Toronto copy on the Internet Archive,
  https://archive.org/details/31761045200615 (also on Commons as
  "First Peer Gynt suite. Op. 46 (IA 31761045200615).pdf").
- The orchestral score could not be fetched (as in section 2).

**Excerpt: bars 1–8, the tune. PARTLY VERIFIED** (notes VERIFIED from the piano
arrangement; which instrument plays which bar is not verified from a score).

- Marking: *Allegretto pastorale*, dotted quarter = 60 (printed in the
  Schirmer edition; may be the editor's). *p dolce*.
- Time 6/8, key E major. No pickup.
- Grace notes before bars 2, 3, 6 and 7 are left out.

```
B5:.5 G#5:.5 F#5:.5 E5:.5 F#5:.5 G#5:.5 | B5:.5 G#5:.5 F#5:.5 E5:.5 F#5:.25 G#5:.25 F#5:.25 G#5:.25 |
B5:.5 G#5:.5 B5:.5 C#6:.5 G#5:.5 C#6:.5 | B5:.5 G#5:.5 F#5:.5 E5:1 r:.5 |
B4:.5 G#4:.5 F#4:.5 E4:.5 F#4:.5 G#4:.5 | B4:.5 G#4:.5 F#4:.5 E4:.5 F#4:.25 G#4:.25 F#4:.25 G#4:.25 |
B4:.5 G#4:.5 B4:.5 C#5:.5 G#4:.5 C#5:.5 | D#5:.5 B#4:.5 A#4:.5 G#4:1 r:.5
```

- Bars 1–4 and 5–8 are the same phrase, the second an octave lower, until the
  last bar turns: bar 4 falls to E (home), bar 8 to G# through B# and A#
  (a turn to the key of G#, the mediant). In the piano version an inner
  voice (B4, C#5, D#4…) holds dotted quarters under the tune in bars 3–4 and
  7–8; the left hand holds sustained E-major chords in bars 1–2 and 5–6
  (voicing not transcribed).
- Chords (JUDGMENT): bars 1–2 E, bars 3–4 E (with passing C#m colour), bars
  5–6 E, bar 7 E, bar 8 G#.
- Instruments: the familiar scoring is flute for bars 1–4 and oboe answering
  in bars 5–8 over sustained strings, but that was not read in a score here.
  UNVERIFIED. The octave of each instrument in the orchestra is also
  unverified (the piano arrangement may not keep it).

## 4. Dvořák, Symphony No. 9 "From the New World", Largo: the English horn theme

**Sources read.**
- Mutopia Project edition typeset by Keith OHara from the Simrock first edition
  (N. Simrock, Berlin, 1894); LilyPond source read as text, and the typeset
  score PDF (Mvt2_Largo) read page by page:
  https://www.mutopiaproject.org/ftp/DvorakA/O95/Sym9/
  The typesetting is licensed CC BY-SA 3.0; the notes themselves are public
  domain (we copy pitches and rhythms, not the engraving).
- First published 1894 (Simrock), per the Mutopia header. VERIFIED (secondary).

**Excerpt: the English horn theme, bars 7–18 (the first 8 bars are 7–14).
VERIFIED.**

- Marking: *Largo*; the Mutopia file gives quarter = 52 (check against the
  Simrock print before printing the figure; use about 52).
- Time 4/4, key D-flat major. Bars 1–4 are the wind and brass chorale; muted
  strings enter in bar 5; the English horn enters on the downbeat of bar 7
  (no pickup).
- English horn in F, written a fifth higher; the source's written notes
  (C5 Eb5 Eb5 C5 Bb4 Ab4 …) are given here at sounding pitch. *p*.

```
F4:.75 Ab4:.25 Ab4:1 F4:.75 Eb4:.25 Db4:1 | Eb4:.75 F4:.25 Ab4:.75 F4:.25 Eb4:2 |
F4:.75 Ab4:.25 Ab4:1 F4:.75 Eb4:.25 Db4:1 | Eb4:.5 F4:.5 Eb4:.75 Db4:.25 Db4:2 |
Bb4:.75 Db5:.25 Db5:1 C5:.5 Ab4:.5 Bb4:1 | Bb4:.5 Db5:.5 C5:.5 Ab4:.5 Bb4:2 |
Bb4:.75 Db5:.25 Db5:1 C5:.5 Ab4:.5 Bb4:1 | Bb4:.5 Db5:.5 C5:.5 Ab4:.5 Bb4:2 |
F4:.75 Ab4:.25 Ab4:1 F4:.5 Eb4:.5 Db4:1 | Eb4:.75 F4:.25 Ab4:.75 F4:.25 Eb4:2 |
F4:.75 Ab4:.25 Ab4:1 Db5:.75 Eb5:.25 F5:1 | Eb5:.75 Db5:.25 Eb5:.5 Bb4:.5 Db5:2
```

(Bar 15 differs from bar 7 in rhythm: F4 Eb4 are two eighths, not dotted.)

**Accompaniment, bars 7–14: muted strings (*con sordino*), *ppp*/*pp*. VERIFIED.**
Read from the source and the typeset score (pitches checked against the image).

| Bar | Violin I | Violin II | Viola (div.) | Cello (div.) | Bass | Chord (ours) |
|---|---|---|---|---|---|---|
| 7 | F4:2 Db4:2 | Db4:2 Ab3:2 | [F3 Ab3]:2 F3:2 over Db3:4 | [Db2 Ab2]:4 | Db2:1 r:3 | Db |
| 8 | C4:4 | Ab3:4 | [Eb3 Gb3]:4 | [Db2 Ab2]:4 | rest | Ab7/Db |
| 9 | Db4:4 | Ab3:2 A3:2 | F3:4 over Db3:2 F3:2 | Ab2:2 Db3:2 over Db2:2 F2:2 | rest | Db, Db+/F |
| 10 | Db4:1 Ab3:3 | Bb3:1 C4:1 Db4:2 | Gb3:2 F3:2 over Gb3:2 Db3:2 | Db3:1 Ab2:1 Ab2:2 over Gb2:1 Ab2:1 Db2:2 | rest | Gb, Ab7, Db |
| 11–14 | Db4:4 (held) | Bb3:2 Ab3:1 Bb3:1 / Bb3:1 Ab3:1 Bb3:2 (twice) | Db3:4 (held) | Gb2:4 (held) | rest | Gb |

- Bars 11–14 add the clarinets (in B-flat, both in unison, *p*), moving under
  the English horn in the same rhythm a tenth below. Sounding:
  `Gb3:.5 Bb3:.5 Bb3:1 Ab3:.5 F3:.5 Gb3:1 | Gb3:.5 Bb3:.5 Ab3:.5 F3:.5 Gb3:2` (twice),
  then Ab3:.5 in bar 15. VERIFIED.
- Teaching point: the strings are muted, very soft, mostly whole and half
  notes, all below the English horn (top string note Db4–F4 while the tune
  sits F4–Db5); the basses drop out after bar 7, so the texture is light.

## 5. Saint-Saëns, *The Carnival of the Animals*, "The Swan" (Le Cygne)

**Sources read.**
- *Le carnaval des animaux, grande fantaisie zoologique*, study score, Paris:
  Durand, 1922 (University of Toronto copy), No. 13 "Le Cygne", printed
  pages 45–46 (PDF pages 59–60): https://archive.org/details/31761052133014
- First published 1922 (Durand; the suite was held back in the composer's
  lifetime). "Le Cygne" alone was published earlier (cello and piano), not used
  here. VERIFIED (catalogue record; the 1922 date on the item).

**Excerpt: bars 1–8, solo cello. VERIFIED.**
Cello in tenor clef in the score; pitches measured against the staff lines
where the scan was unclear.

- Marking: *Andantino grazioso*; no metronome mark in this score. Suggested
  quarter = 72 (JUDGMENT).
- Time 6/4, key G major. Bar 1 is piano alone; the cello enters on the
  downbeat of bar 2, *p*.

```
r:6 |
G4:1 F#4:1 B3:1 E4:1 D4:1 G3:1 |
A3:2.5 B3:.5 C4:2 r:1 |
E3:2 F#3:.5 G3:.5 A3:.5 B3:.5 C4:.5 D4:.5 E4:.5 F#4:.5 |
B4:3.5 r:2.5 |
G4:1 F#4:1 B3:1 E4:1 D4:1 G3:1 |
A#3:2.5 B3:.5 C#4:3 |
F#3:1.5 G#3:.5 A#3:.5 B3:.5 C#4:.5 D4:.5 E4:.5 F#4:.5 G#4:.5 A#4:.5
```

- Bar 3: the half-note A3 is tied to an eighth A3, written above as A3:2.5;
  same in bar 7 (A#3). Bar 5: dotted half B4 tied to an eighth, then an eighth
  rest and two quarter rests. Bar 6 repeats bar 2 (its first note measured
  between G4 and A4 on the scan; read as G4, matching bar 2).
- Bars 7–8 turn toward B minor (A#, C#, G#: the rising scale in bar 8 leads to
  B).

**Accompaniment, bars 1–2. VERIFIED.** Two pianos, *pp*, pedal.
- Piano 1, right hand: rippling sixteenths, the figure B3 D4 B4 G4 six times
  a bar: `B3:.25 D4:.25 B4:.25 G4:.25` ×6.
- Piano 1, left hand: broken-chord eighths `G2:.5 D3:.5 G3:.5 D3:.5 G2:.5 D3:.5`
  twice a bar (slurred over the bar).
- Piano 2: a rolled chord on beat 1 (right hand [B3 D4], left hand [G2 D3]) and
  a wide rolled G-major chord in the right hand on beat 4 (top about B5;
  exact voicing not transcribed), quarter rests between.
- Chord: G in bars 1–2. Later bars' harmony not read (the piano figures change
  with the harmony from bar 3).

## 6. Mozart, *Eine kleine Nachtmusik*, K. 525, first movement, bars 1–8

**Sources read.**
- Mutopia Project edition (Mike Blackstock), source "Breitkopf & Härtel, 1883"
  (the old complete Mozart edition), placed in the public domain; LilyPond
  text read: https://www.mutopiaproject.org/ftp/MozartWA/KV525/MozartWA-KV525/
- Cross-check: a second Mutopia typesetting of the first movement for string
  quartet (2006, from an IMSLP scan):
  https://www.mutopiaproject.org/ftp/MozartWA/KV525/eine-kleine-nachtmusik-mvt1/
  Both agree in bars 1–8.
- Composed 1787. The Breitkopf & Härtel edition of 1883 is before 1931.
  VERIFIED. (First publication is usually given as about 1827, Offenbach:
  André. UNVERIFIED.)

**Excerpt: bars 1–8, all four parts. VERIFIED.**

- Marking: *Allegro*, *f*. Suggested quarter = 132 (JUDGMENT; no metronome mark
  in the source).
- Time 4/4, key G major. No pickup.
- The bass part is "cello" in the source (cello and double bass; the bass
  sounds an octave lower).

Violin I:
```
[D4 B4 G5]:1 r:.5 D5:.5 G5:1 r:.5 D5:.5 | G5:.5 D5:.5 G5:.5 B5:.5 D6:1 r:1 |
C6:1 r:.5 A5:.5 C6:1 r:.5 A5:.5 | C6:.5 A5:.5 F#5:.5 A5:.5 D5:1 r:1 |
[D4 B4 G5]:.5 r:.5 G5:1.5 B5:.5 A5:.5 G5:.5 | G5:.5 F#5:.5 F#5:1.5 A5:.5 C6:.5 F#5:.5 |
A5:.5 G5:.5 G5:1.5 B5:.5 A5:.5 G5:.5 | G5:.5 F#5:.5 F#5:1.5 A5:.5 C6:.5 F#5:.5
```

Violin II (bars 5–8 are repeated sixteenth notes, written out):
```
[D4 B4 G5]:1 r:.5 D5:.5 G5:1 r:.5 D5:.5 | G5:.5 D5:.5 G5:.5 B5:.5 D6:1 r:1 |
C6:1 r:.5 A5:.5 C6:1 r:.5 A5:.5 | C6:.5 A5:.5 F#5:.5 A5:.5 D5:1 r:1 |
[B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 |
[C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 |
[B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 [B3 D4]:.25 |
[C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25 [C4 D4]:.25
```

Viola:
```
G4:1 r:.5 D4:.5 G4:1 r:.5 D4:.5 | G4:.5 D4:.5 G4:.5 B4:.5 D5:1 r:1 |
C5:1 r:.5 A4:.5 C5:1 r:.5 A4:.5 | C5:.5 A4:.5 F#4:.5 A4:.5 D4:1 r:1 |
G4:.5 G4:.5 G4:.5 G4:.5 G4:.5 G4:.5 G4:.5 G4:.5 | A4:.5 A4:.5 A4:.5 A4:.5 A4:.5 C5:.5 F#4:.5 A4:.5 |
G4:.5 G4:.5 G4:.5 G4:.5 G4:.5 G4:.5 G4:.5 G4:.5 | A4:.5 A4:.5 A4:.5 A4:.5 A4:.5 C5:.5 F#4:.5 A4:.5
```

Cello and bass:
```
G3:1 r:.5 D3:.5 G3:1 r:.5 D3:.5 | G3:.5 D3:.5 G3:.5 B3:.5 D4:1 r:1 |
C4:1 r:.5 A3:.5 C4:1 r:.5 A3:.5 | C4:.5 A3:.5 F#3:.5 A3:.5 D3:1 r:1 |
G3:.5 G3:.5 G3:.5 G3:.5 G3:.5 G3:.5 G3:.5 G3:.5 | G3:.5 G3:.5 G3:.5 G3:.5 G3:.5 G3:.5 G3:.5 G3:.5 |
G3:.5 G3:.5 G3:.5 G3:.5 G3:.5 G3:.5 G3:.5 G3:.5 | G3:.5 G3:.5 G3:.5 G3:.5 G3:.5 G3:.5 G3:.5 G3:.5
```

- Chords (read from the four parts): bar 1 G, bar 2 G, bar 3 D7 (D–F#–A–C),
  bar 4 D7, bar 5 G, bar 6 D7 over a G pedal (D7/G), bar 7 G, bar 8 D7/G.
- Teaching point: bars 1–4 are all four parts in octaves (the "unison"
  opening; violin I adds a triple-stop G chord on the first beat of bars 1
  and 5); from bar 5 the tune is in violin I alone, with violin II's
  repeated-note sixteenths, viola eighths and a cello/bass G pedal underneath.

---

## Summary of marks

| Piece | Notes | Instrumentation |
|---|---|---|
| Beethoven 9, finale, bars 92–115 | VERIFIED (1826 first edition + Eulenburg) | VERIFIED, statements 1–4 |
| Grieg, Mountain King, theme | PARTLY VERIFIED (composer's piano arrangement) | VERIFIED (secondary) outline only; orchestral entries UNVERIFIED |
| Grieg, Morning Mood, bars 1–8 | PARTLY VERIFIED (composer's piano arrangement) | UNVERIFIED (flute/oboe not read in a score) |
| Dvořák 9, Largo, English horn bars 7–18 | VERIFIED (Simrock 1894 via Mutopia) | VERIFIED (muted strings, clarinets) |
| Saint-Saëns, The Swan, bars 1–8 | VERIFIED (Durand 1922) | VERIFIED bars 1–2 |
| Mozart K. 525, bars 1–8, four parts | VERIFIED (B&H 1883 via Mutopia, two typesettings) | VERIFIED |

**To do next pass.** Find a readable copy of the Peters 1888 full score of the
first *Peer Gynt* suite (a library scan, or IMSLP fetched by hand) to verify
the Grieg orchestration and octaves; read the Swan's accompaniment past bar 2;
confirm the Largo metronome mark in the Simrock print.
