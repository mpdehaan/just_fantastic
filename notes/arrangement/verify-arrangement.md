# Arrangement and Orchestration: verification pass

A check of the items the first research pass left open in `instruments-and-ranges.md`,
`orchestra-seating-and-families.md`, `orchestration-techniques.md`, `band-arranging.md` and
`public-domain-material.md`, ahead of building the two sections. Those files are not changed;
this file says what to change. Where this file and a topic file disagree, this file wins.

## How to read this

**Date and limits.** Checked 7 December 2026. Web search worked (11 searches, about 40 page
fetches; no cap was hit, and the pass stopped at a reasonable size). Pages were read through a
fetch tool. Range tables in the public-domain treatises are printed in music type, so they
were read from the page images of the Project Gutenberg HTML edition of Rimsky-Korsakov
(1922 translation) by counting ledger lines on the enlarged scans. Those readings are marked
"read from the table"; where a note could be one step either way, the entry says so.
Several pages refused the reader (listed at the end).

**Verdicts.**

- **CONFIRMED**: a source that was opened supports the claim. Where only part is supported,
  the entry says which part.
- **CORRECTED**: a source contradicts the claim. The correction follows.
- **STILL UNVERIFIED**: nothing opened supports it at the level needed.

"Second-hand" = an encyclopedia or summary page, not the work itself. Octave numbers: middle
C = C4 = MIDI 60 throughout. GM programs are given 1–128 as printed in the GM list; the app
stores program = number − 1.

**Key to the main sources** (full links in the sources section):

- **RK**: Rimsky-Korsakov, *Principles of Orchestration*, trans. Agate (1922), Tables A–E.
- **HP**: HyperPhysics, "Some data on orchestral instruments" (already read in pass 1).
- **Forsyth**: Cecil Forsyth, *Orchestration* (1914).
- **WP**: Wikipedia, the instrument's own article (second-hand).

## Summary

| # | Item | Verdict |
|---|---|---|
| 1 | Horn range, written against sounding | CORRECTED (resolved: written F♯2–C6 = sounding B1–F5; two sources agree) |
| 2 | Old bass-clef horn notation | CONFIRMED (seen in RK's own table) |
| 3 | English horn bottom note | CORRECTED (sounding E3; E♭3 only with an optional low B♭ key) |
| 4 | Bassoon top note | CONFIRMED that B♭5 is an extreme; usual top C5, rarely E5 |
| 5 | Clarinet registers and where altissimo starts | CONFIRMED (written E3–B♭4, B4–C6, above C6); RK divides differently |
| 6 | Comfortable ranges | CONFIRMED for strings, woodwinds and brass (RK); partly for the rest |
| 7 | String upper limits | CORRECTED (RK's practical tops are lower than HP's) |
| 8 | Saxophones: written range, low A on baritone, high F♯ | CONFIRMED |
| 9 | Guitar and bass guitar tuning and octave transposition | CONFIRMED (second-hand) |
| 10 | Piccolo range | CONFIRMED |
| 11 | Tuba range | CONFIRMED (second-hand, plus RK) |
| 12 | Timpani, harp and tuned percussion | CONFIRMED (second-hand, plus RK); glockenspiel limits still rough |
| 13 | Voice ranges (new) | CONFIRMED (one open textbook figure) |
| 14 | Horn-section playing ranges (Stewart's image) | CONFIRMED (image read); trumpet top disagrees with RK |
| 15 | Woodwind, brass and percussion positions row by row | CONFIRMED (one orchestra's education diagram) |
| 16 | Rock band stage layout | CONFIRMED as a convention (one stage-plot guide); sides vary |
| 17 | Horn section and big-band trumpets standing on stage | STILL UNVERIFIED |
| 18 | OMT 1.20 "Texture" | CONFIRMED (page read) |
| 19 | OMT "Texture in Pop Music" | STILL UNVERIFIED (host refused; archive copy not allowed) |
| 20 | Rewriting a broken-chord or Alberti accompaniment for orchestra | CONFIRMED in part (Forsyth on string arpeggios; nothing on Alberti by name) |
| 21 | US public-domain cutoff | CONFIRMED (published before 1931), with a caution on recordings |
| 22 | Chabrier, *Pièces pittoresques* piano date | CONFIRMED (1881) |
| 23 | Bartók, *Romanian Folk Dances* piano date | CORRECTED (composed 1915, published 1918) |
| 24 | Brahms, *Hungarian Dances* orchestrations | CONFIRMED (Nos. 1, 3, 10 by Brahms; Simrock [1874]) |
| 25 | Grieg, *Lyric Suite* | CORRECTED (not wholly Grieg's own: he revised Seidl's 1894 scoring) |
| 26 | Ravel, *Valses nobles et sentimentales* | CONFIRMED (piano 1911, orchestra 1912, both Durand) |
| 27 | Ravel, *Menuet antique* | CORRECTED (orchestral version published 1930, not 1929) |
| 28 | Ravel, *Alborada del gracioso* | CORRECTED (orchestral parts published 1920 by Demets, not 1923) |
| 29 | Bizet, *Petite suite* publication year | STILL UNVERIFIED (IMSLP conflict stands; public domain either way) |

Totals: 19 CONFIRMED (some in part), 7 CORRECTED, 3 STILL UNVERIFIED.

---

## The range table (for code)

One row per instrument. **Range** is the outer limit we let a part use without a warning;
**Comfortable** is the band to shade as safe. Both are **sounding** pitches, with MIDI numbers.
**Written** says how the part is notated relative to sounding. Where a cell is our own choice
it says JUDGMENT; where it is worked out from a verified figure it says DERIVED.

| Instrument | GM | Range (sounding) | MIDI | Comfortable (sounding) | MIDI | Written | Source and notes |
|---|---|---|---|---|---|---|---|
| Piccolo | 73 | D5–C8 | 74–108 | G5–G7 | 79–103 | octave lower than sounding | WP (D5–C8); RK table: written D4–F4 "weak, unusual", comfortable = RK middle and high registers |
| Flute | 74 | C4–C7 | 60–96 | D5–G6 | 74–91 | as sounding | HP; RK "scope of greatest expression" D5–G6; RK shows B3 (59) with a B foot; low register G4 down is "dull" but usable |
| Oboe | 69 | B♭3–F6 | 58–89 | G4–D6 | 67–86 | as sounding | HP; RK top F6, scope G4–D6 |
| English horn | 70 | E3–B♭5 | 52–82 | C4–G5 | 60–79 | perfect 5th higher | RK (written B3–F6); WP: E3 bottom, E♭3 (51) with optional key, top C6 (84); comfortable = RK scope written G4–D6 |
| Clarinet in B♭ | 72 | D3–F6 | 50–89 | C4–B♭5 | 60–82 | major 2nd higher | RK usable top written G6; HP/WP extreme B♭6 (94); RK scope written D4–C6 (read from the table; may start at C4) |
| Bass clarinet in B♭ | 72 (stand-in) | D2–F5 | 38–77 | C3–B♭4 | 48–70 | major 9th higher | HP; comfortable DERIVED from RK's rule that the scope is the same written notes for every member of a family |
| Bassoon | 71 | B♭1–E5 | 34–76 | C3–G4 | 48–67 | as sounding | WP (usual top C5, E5 "seldom"); HP extreme B♭5 (82); RK scope about C3/D3–G4 |
| Contrabassoon | 71 (stand-in) | B♭0–E♭3 | 22–51 | — | — | octave higher | HP; RK: no expressive register; "little used" at the top |
| Horn in F | 61 | B1–F5 | 35–77 | F2–C5 | 41–72 | perfect 5th higher (treble and modern bass clef) | RK and HP agree on the range; comfortable = RK "very frequent" (written C3–G5); a student arranging guide also gives C5 as the reliable top |
| Trumpet in B♭ | 57 | E3–B♭5 | 52–82 | B♭3–A5 | 58–81 | major 2nd higher | HP, WP; RK "little used" up to sounding D6 (86); comfortable = RK "very frequent" (written C4–B5) |
| Tenor trombone | 58 | E2–B♭4 | 40–70 | E2–B♭4 | 40–70 | as sounding | HP = RK "very frequent"; RK adds pedal B♭1 (34) and C5–D5 (72–74) "little used"; RK scope B♭2–F4 (46–65) for exposed melody |
| Bass trombone | 58 (stand-in) | B1–B♭4 | 35–70 | — | — | as sounding | HP; no comfortable figure found |
| Tuba | 59 | D1–F4 | 26–65 | F1–C4 | 29–60 | as sounding (orchestra) | RK F tuba (low end read approximately); WP: F1–C4 "easily accessible on any size"; soloists B♭0–C5 |
| Timpani (4 drums) | 48 | D2–A3 | 38–57 | E2–G♯3 | 40–56 | as sounding | WP (32", 29", 26", 23" set, each about a 5th); RK advises E2–G♯3; HP gives F2–F4 |
| Harp | 47 | C♭1–G7 | 23–103 | — | — | as sounding | WP (47 strings; top G has no pedal, so G♯7 (104) only by retuning; HP gives G♯7); RK: extremes for special use and octave doubling |
| Glockenspiel | 10 | C6–G8 (rough) | 84–115 | — | — | two octaves lower | RK table (written C4 to about G6, top one step uncertain); WP: 2½–3 octaves, sounds two octaves up. STILL UNVERIFIED as exact limits |
| Xylophone | 14 | F4–C7 | 65–96 | B4–C7 | 71–96 | octave lower | RK (written F3–C6, F3–A3 "confused"); WP: sounds an octave up, 3½–4 octaves |
| Celesta | 9 | C4–C8 | 60–108 | — | — | octave lower | WP; RK table (written C3–C7) matches |
| Tubular bells | 15 | C4–F5 | 60–77 | — | — | as written (heard pitch disputed) | WP; some makers call the bottom C5 |
| Vibraphone | 12 | F3–F6 | 53–89 | — | — | as sounding | WP |
| Marimba (4.3 oct.) | 13 | A2–C7 | 45–96 | — | — | as sounding | WP (4.5 oct. F2, 5 oct. C2 = 36) |
| Piano | 1 | A0–C8 | 21–108 | — | — | as sounding | standard 88-key keyboard (not separately sourced) |
| Violin | 41 | G3–E7 | 55–100 | G3–A6 | 55–93 | as sounding | HP; RK practical limit A6, higher notes "with caution" |
| Viola | 42 | C3–C6 | 48–84 | C3–A5 | 48–81 | as sounding | HP; RK practical limit A5 (read from the image; Gutenberg's caption says A7, which cannot be right) |
| Cello | 43 | C2–E5 | 36–76 | C2–A4 | 36–69 | as sounding | HP; RK practical limit A4 |
| Double bass | 44 | E1–B3 | 28–59 | E1–G3 | 28–55 | octave higher | HP; RK practical limit written G4 |
| Electric bass (4-string) | 34 | E1–G4 | 28–67 | E1–G3 | 28–55 | octave higher | open strings E1–A1–D2–G2 (WP citing Grove); top DERIVED for 24 frets (20 frets: D♯4 = 63); 5-string adds B0 (23); comfortable JUDGMENT (first 12 frets) |
| Guitar | 25–31 | E2–E6 | 40–88 | E2–E5 | 40–76 | octave higher | standard tuning E2 A2 D3 G3 B3 E4 (WP); top DERIVED for 24 frets (22 frets: D6 = 86); comfortable JUDGMENT (12th fret on the top string) |
| Soprano sax | 65 | A♭3–E♭6 | 56–87 | same | 56–87 | major 2nd higher | written B♭3–F6 (WP); high F♯ key adds E6 (88); altissimo above is for specialists |
| Alto sax | 66 | D♭3–A♭5 | 49–80 | same | 49–80 | major 6th higher | WP; Stewart's ranges image agrees |
| Tenor sax | 67 | A♭2–E♭5 | 44–75 | same | 44–75 | major 9th higher | WP; Stewart agrees |
| Baritone sax | 68 | C2–A♭4 | 36–68 | D♭2–A♭4 | 37–68 | octave + major 6th higher | WP: nearly all baritones now have low A (sounding C2); Stewart agrees on D♭2–A♭4 |
| Soprano voice | 53/54 | — | — | D4–F♯5 | 62–78 | as sounding | Hutchinson figure: ranges "most commonly found" in Bach's chorales |
| Alto voice | 53/54 | — | — | G3–C♯5 | 55–73 | as sounding | same |
| Tenor voice | 53/54 | — | — | E♭3–F♯4 | 51–66 | as sounding (often notated an octave up in treble clef) | same |
| Bass voice | 53/54 | — | — | E2–C4 | 40–60 | as sounding | same |

Notes for code:

- For saxophones the keyed range is the comfortable range; Stewart's article presents these
  limits as the ones to keep parts inside. Notes outside it should be flagged, not refused.
- Trumpet in a horn section: Stewart's image gives sounding E3–F6 (52–89), which is a lead
  player's reach, three semitones above RK's "little used" top. Use RK's band (58–81) as
  comfortable and 52–86 as the outer range; show F6 only as an extreme.
- Trombone in a horn section: Stewart gives E2–C5 (40–72); RK gives C5 as "little used".
- No full range is given for voices; the four bands are teaching ranges for part-writing.
  Flag notes outside them as a warning only.

---

## 1. Horn range, written against sounding: CORRECTED (resolved)

**Claim** (`instruments-and-ranges.md` item 10): Wikipedia's "C2 to C6" and HyperPhysics's
sounding B1–F5 disagree; proposed to use HP.

**What was found.** RK's Table C (brass) shows the horn in F, written, from F♯ "not often used"
up through the harmonic series to C "little used" at the top, with "very frequent" between.
Read from the table: written F♯2–C6 in modern pitch (the bass-clef part is printed in the old
convention, an octave low; see item 2), "very frequent" written C3–G5, "scope of greatest
expression" written C4–E5. Transposed down a 5th, the outer range is **sounding B1–F5**, the same
as HP to the semitone. Wikipedia's C2–C6 stays unexplained (it does not say written or
sounding) and is set aside.

**Correction.** Use sounding B1–F5 (35–77), comfortable F2–C5 (41–72). A student arranging guide
(Intermission, UC Berkeley) gives the horn's reliable top as concert C5 and the absolute top as
F5, agreeing with both numbers.

## 2. Old bass-clef horn notation: CONFIRMED

In RK's table the horn's low notes are printed in the bass clef as F♯1–F2 and then jump to the
treble clef's G3 for the 3rd harmonic, so the bass-clef notes are printed an octave below the
modern reading. This is the old convention item 3 of `instruments-and-ranges.md` describes, seen
in a 1922 source. The pages use the modern rule only.

## 3. English horn bottom note: CORRECTED

**Claim** (item 11): HP gives sounding E♭3; the usual figure is written B3 (sounding E3).

**Found.** RK's table starts the English horn on written B3, the same as the oboe. WP: sounding
range "from E3 (written B♮) ... to C6"; it "normally lacks the lowest B♭ key", and some
instruments have one, reaching sounding E♭3. So HP's E♭3 is the extended instrument.

**Correction.** Bottom = sounding E3 (52); E♭3 (51) only as an extreme. Top: HP B♭5 (82) as the
range; WP's C6 (84) as an extreme.

## 4. Bassoon top note: CONFIRMED (B♭5 is an extreme)

WP: "most writing for bassoon rarely calls for notes above C5"; E5 appears in a few works and is
"seldom written"; its infobox runs to A♭5. RK marks the very high notes "hardly possible" above
about D5 (read from the table; one step uncertain). HP's B♭5 is the theoretical top. Use B♭1–E5
(34–76) as the range, B♭5 as the extreme, and RK's scope (about C3–G4) as comfortable.

## 5. Clarinet registers and where altissimo starts: CONFIRMED, with a difference

WP: chalumeau "from the notated E3 ... to the notated B♭4"; clarion "from the written B4 to C6";
altissimo "the notes above it". The throat tones are not named in that article. Barrett's NIU
altissimo page lists altissimo fingerings from C6 to D7, so it includes C6. RK's note to Table B
explains why sources differ: "the top note in each register serves as the bottom note in the
next", and for clarinets the boundaries fall on C. **Altissimo starts above C6, with C6 itself a
shared boundary note.**

RK's own division is different and is worth showing as one composer's view: low (chalumeau)
written E3–C4 "dark, sonorous"; middle C4–C5 "weak, dull" (this takes in the throat notes Forsyth
calls "the very worst part of the instrument"); high (clarion) C5–C6 "clear, silvery"; very high
C6–G6 "bright, piercing", beyond that "unusual".

## 6. Comfortable ranges: CONFIRMED for strings, woodwinds and brass

The first pass found no readable source with numbers. RK supplies three kinds, all now in the
range table:

- **Woodwinds** (Table B): four registers each, with a character word for each, and a bracket
  marking the "scope of greatest expression", which RK defines as "the range in which the
  instrument is best qualified to achieve the various grades of tone", the register "which
  admits of the most expressive playing". He says it is the same written range for every
  instrument of one type, and that piccolo and contrabassoon have none.
- **Brass** (Table C): each range marked "little used" (or "not often used") at both ends and
  "very frequent" in between, with a bracket for the scope of greatest expression.
- **Strings** (ch. I): "In practice the notes of extreme limit ... should be fixed as follows"
  (violin A6, viola A5, cello A4, double bass written G4); higher notes in Table A "should only be
  used with caution", for long notes, tremolo, slow melodies and repeated notes, never skips.

The other rows rely on one second-hand source each, or on JUDGMENT (guitar, bass guitar), as the
table marks. Comfortable bands for harp, tuned percussion and bass trombone are still open.

## 7. String upper limits: CORRECTED

HP's tops (violin E7, viola C6, cello E5, bass B3) are "approx. upper limit". RK's practical
limits are lower: A6, A5, A4 and sounding G3. Use HP for the range and RK for the comfortable
band, as the table does. (The Gutenberg edition's alt text calls the violin and viola notes "A7";
the images show A6 on four ledger lines in the treble clef and A5 on four ledger lines in the
alto clef. The cello "A4" and double bass "G4" captions match the images.)

## 8. Saxophones: CONFIRMED

WP: most saxophones share a written range from "the written B♭ below middle C" to "the F two and a
half octaves above"; "many instruments now have an extra key for a high F♯"; "nearly all baritone
saxophones are now constructed with an extra key to allow them to play low A"; higher notes
"require advanced embouchure techniques". This confirms item 5 of `instruments-and-ranges.md` and
upgrades the baritone low A from UNVERIFIED. Dave Stewart's ranges image in *Sound On Sound*
(item 14 below) gives the same sounding ranges for alto, tenor and baritone.

## 9. Guitar and bass guitar: CONFIRMED (second-hand)

WP "Standard tuning": six-string "E2 A2 D3 G3 B3 E4", "written an octave higher than it sounds".
WP "Bass guitar": tuned an octave below the guitar's four lowest strings, quoting Grove for
"E1′–A1′–D2–G2"; five-string models "typically add a low B". WP "Transposing instrument": "Double
bass, bass guitar, guitar, and contrabassoon sound an octave lower than written." No source read
gives fret counts, so the tops in the table are DERIVED for 24 frets with the 20- and 22-fret
figures beside them.

## 10. Piccolo: CONFIRMED

WP gives the piccolo's span as D5–C8 (it does not say written or sounding; as the piccolo sounds
an octave up, this is sounding) and notes some instruments have a low C5 key. RK's table starts
the piccolo on written D4, marks D4–F4 "weak, whistling ... unusual" and the very high notes
"whistling, piercing", with "impossible" beyond about written C7. Sounding D5–C8 agrees.

## 11. Tuba: CONFIRMED (second-hand, plus RK)

WP: "the range from F1 to C4 (middle C) is easily accessible on any size of tuba"; solo works go
down "to at least B♭0" and up "to at least C5"; orchestral tuba parts are "written at concert pitch
in bass clef"; C tuba is the usual orchestral instrument outside Germany and Russia. RK's Table C
(an F tuba) marks roughly G1–F3 "very frequent", F3–C4 "little used", and two notes below F1
"little used" (read as about D1–E1). The table uses F1–C4 as comfortable.

## 12. Timpani, harp and tuned percussion: CONFIRMED (second-hand, plus RK)

- **Timpani.** WP: a standard set of 32", 29", 26" and 23" drums, overall "roughly D2 to A3",
  each drum about a perfect 5th. RK advises E2–G♯3 chromatically for three drums. HP's F2–F4 is
  wider at the top; use it only as an extreme.
- **Harp.** WP: 47 strings, "the range is C♭1 to G♭7" when set in C♭; the lowest C and D and
  the top G have no pedal mechanism. HP's G♯7 assumes the top string retuned. RK: C♭1–F♯7, with
  the extremes for special effects and octave doubling.
- **Transpositions.** WP "Transposing instrument": xylophone and celesta sound an octave above
  written; glockenspiel and crotales two octaves above. Marimba and vibraphone are not
  transposing (WP, each article). Tubular bells: written C4–F5, but WP records "disagreement on
  the exact transposition of octave" and listeners often hear the strike note an octave lower.
- **Ranges.** WP: celesta sounding C4–C8 (RK's table: written C3–C7, the same); vibraphone
  F3–F6; marimba A2–C7 (4.3 octaves), F2–C7, or C2–C7. RK's Table E: xylophone written F3–C6
  (the lowest notes "confused"); glockenspiel written C4 to about G6, "good throughout". The WP
  glockenspiel and xylophone articles give only spans in octaves, so the glockenspiel's exact
  limits stay rough.

## 13. Voice ranges: CONFIRMED (new)

Robert Hutchinson, *Music Theory for the 21st-Century Classroom*, 26.4 "Voice Ranges": the figure
(an SVG, read by rendering it) shows soprano D4–F♯5, alto G3–C♯5, tenor E♭3–F♯4, bass E2–C4. The
text says these "are based on those most commonly found in J.S. Bach's 371 Chorales". These are
part-writing ranges, narrower than what trained singers reach, which is what the comfortable band
needs. No source for full (outer) voice ranges was read.

## 14. Horn-section playing ranges: CONFIRMED (image read), with a difference

Dave Stewart, "Top Brass: Part 2", *Sound On Sound*, June 2015: the "Instrument Ranges" box is an
image (now read) of sounding ranges on a keyboard: trumpet in B♭ E3–F6, trombone E2–C5, alto sax
D♭3–A♭5, tenor sax A♭2–E♭5, baritone sax D♭2–A♭4. The caption: "good players can produce notes
above and below these ranges, it's advisable to keep parts within comfortable limits". The sax
figures match their keyed ranges; the trumpet top (F6) is three semitones above RK's "little used"
top (D6) and is treated in the range table as an extreme. The same article lists common live
line-ups (one horn: usually tenor sax, then trumpet; two: trumpet and tenor sax, trumpet and
trombone, two saxes; three: trumpet, sax and trombone), agreeing with Part 3.

## 15. Woodwind, brass and percussion positions: CONFIRMED (one source)

**Claim** (seating item 10): flutes and oboes in the first wind row, clarinets and bassoons behind,
horns to one side, trumpets, trombones and tuba at the back, timpani back centre, harp behind the
first violins.

**Found.** A labelled seating diagram from the Nashville Symphony's teacher resources, reproduced
in a community-college open textbook on LibreTexts (*Music Appreciation: A Topical Approach*, 2.4
"The Orchestra"). As drawn, from the conductor:

- Strings: first violins front left, second violins behind them, violas centre, cellos front
  right, double basses behind the cellos on the right (the grouped-violins layout).
- First wind row: piccolo and flutes (left of centre), oboes and English horn (right of centre).
- Second wind row: bass clarinet and clarinets (left), bassoons and contrabassoon (right), so
  flutes sit in front of clarinets and oboes in front of bassoons.
- Horns: right of the woodwinds, in front of the heavy brass.
- Back row right: trumpets, trombones, bass trombone, tuba (tuba at the far right).
- Back row centre-left: timpani; back left: bass drum, snare drum, gong, cymbals, xylophone,
  chimes.
- Harp and piano: left, behind the violins.

Two other sources agree on details: the Helsinki Philharmonic's woodwinds page ("Flutes sit next
to the 1st oboe") and Classic FM (brass at the back right; woodwind and percussion behind the
middle). Positions vary by orchestra; present the diagram as a common layout, not the only one.

## 16. Rock band stage layout: CONFIRMED as a convention

A stage-plot guide (Orphiq, "Stage Plot: What to Include, With a Four-Piece Example", 2026) draws
a four-piece band with drums "upstage center, on a small riser if the venue has one", the lead
singer "downstage center", lead guitar "stage left of center" and bass "stage right of center",
and stresses that stage left and right are the performer's, not the audience's. It shows no
keyboard. Search summaries of other stage plots put bass and guitar on either side, so the sides
vary. **Proposed** (JUDGMENT): draw the plain diagram (drums centre back, singer centre front, bass
and guitar either side, keys to one side) without claiming a standard.

## 17. Horn section and big-band trumpets standing: STILL UNVERIFIED

Nothing read describes where a pop horn section stands or confirms that big-band trumpets stand.
Stewart's Part 2 shows a photo of a three-piece section (trombone, trumpet, tenor sax) standing in
a row, which is an example, not a rule.

## 18. OMT 1.20 "Texture": CONFIRMED

Read (Gotham et al., *Open Music Theory* 2e, CC BY-SA 4.0). Texture is the "density of and
interaction between a work's different voices"; four types: monophony ("a single unaccompanied
melodic line"), heterophony ("multiple variations of the same melodic line ... heard
simultaneously"), homophony (voices moving together, subdivided into homorhythm and melody and
accompaniment, "perhaps the most common type of homophony"), and polyphony ("multiple voices with
separate melodic lines and rhythms"). Most music moves between textures. This upgrades
`orchestration-techniques.md` item 14 as written. (The page's examples include copyrighted
recordings; do not reuse them, decision 86.)

## 19. OMT "Texture in Pop Music": STILL UNVERIFIED

The chapter is in the first edition only (the LibreTexts 2e has no such page in chapter 7). Its
host refused the reader again (403), and a fetch of an archived copy was refused by the session's
permissions, so it was not tried further. A search summary repeats the first pass: the harmonic
filler "typically comprises keyboards, synthesizers, and guitars", its register is conceptual, and
the novelty layer works against the melody "through call-and-response gestures or interjections".
Lavengood's 2020 *Music Theory Online* article (read in pass 1) remains the citable source for the
layers.

## 20. Rewriting a broken-chord accompaniment: CONFIRMED in part

No source read discusses the Alberti bass by name. Forsyth covers the general case:

- The violin's technique "is essentially a diatonic-scale-technique", only secondarily an arpeggio
  one; it "is less well adapted than the Pianoforte or Harp for breaking up wide-spread chords";
  effective string writing uses "short scale passages, short arpeggios, combinations in which
  repeated notes appear, and little figures built round single notes", which is "much more
  markedly in the character of the instrument than the ordinary type of Pianoforte-arpeggio"
  (p. 312).
- String-section arpeggio backgrounds should be written for string technique first; "at most the
  outside notes of the arpeggios need be considered" when the brass covers them, but in soft
  passages, where the harmony is heard only from the outline of the arpeggios, the parts must be
  exact (pp. 327–328, with an example from Wagner's *Die Walküre*).

Together with OMT 10.3 (broken and oscillating figures "usually need reworking"; keep register and
rhythmic level), this supports a lesson that turns an Alberti figure into held chords plus a
lighter repeated-note or short-figure part. The specific recipe stays JUDGMENT.

## 21. US public-domain cutoff: CONFIRMED

Cornell University Library's chart "Copyright Term and the Public Domain in the United States"
(current as of 1 January 2026): works published in the US "before 1931": "None. In the public
domain due to copyright expiration"; 1931–1963 with notice and renewal, and 1964–1977 with notice:
95 years from publication; terms run to the end of the calendar year. Works first published abroad
before 1931 are also in the US public domain. **Caution for the app:** sound recordings are a
separate copyright; only those published before 1926 are public domain. The app plays its own
synthesised parts, so this matters only if a recording is ever used. The US Copyright Office's
own circular was not opened.

## 22–29. Piano-and-orchestra pairs (all from IMSLP work pages)

22. **Chabrier, *Pièces pittoresques*: CONFIRMED.** Composed 1880–81; Enoch Frères et Costallat,
    Paris, n.d. (ca. 1881). The page confirms four pieces (Nos. 6, 7, 4, 10) were orchestrated by
    the composer in 1888 as the *Suite pastorale*.
23. **Bartók, *Romanian Folk Dances* Sz. 56: CORRECTED.** Composed 1915; first edition Universal
    Edition, Vienna, 1918 (U.E. 5802). Replace "1915 (UNVERIFIED)" with "composed 1915, published
    1918".
24. **Brahms, *Hungarian Dances*: CONFIRMED.** Brahms orchestrated Nos. 1, 3 and 10 only; first
    published Simrock, Berlin, n.d. [1874]. The orchestration year itself is not given on the
    page. Others orchestrated the rest (Dvořák Nos. 17–21, Parlow, Hallén, Juon, Schmeling): not
    the composer's own, so not used as pairs. Piano duet books: Simrock [1869/1880].
25. **Grieg, *Lyric Suite* Op. 54: CORRECTED.** Not a plain composer's orchestration. Anton
    Seidl orchestrated four of the six pieces in 1894 as *Norwegian Suite*; in 1905 Grieg revised
    three of Seidl's scorings, added his own string setting of "Shepherd Boy", and dropped
    "Bell-Ringing" (WP, second-hand). Piano Op. 54: composed 1891, Peters ca. 1891 (IMSLP). A
    search summary says Peters published the full score in late 1905; not opened. For lessons,
    only "Shepherd Boy" is wholly Grieg's scoring.
26. **Ravel, *Valses nobles et sentimentales*: CONFIRMED.** Piano 1911, Durand; orchestral version
    1912, Durand (made for the ballet *Adélaïde*).
27. **Ravel, *Menuet antique*: CORRECTED.** Piano composed 1895, published 1898 (Enoch). Orchestrated
    1929 and published 1930 (Enoch, E. & C. 8817). Still before 1931, so public domain in the US.
28. **Ravel, *Alborada del gracioso*: CORRECTED.** *Miroirs* published 1906 (Demets). Orchestrated
    1918; orchestral parts published by Demets, Paris, 1920 (plate later Eschig), not 1923.
29. **Bizet, *Petite suite*: STILL UNVERIFIED (date only).** IMSLP still gives both "[1871–72]" and
    "1880" for the orchestral suite (Durand, Schoenewerk, plate 2942); the piano duet is [1872]
    (plate 1365). Both dates are long before 1931, so the public-domain status is not in doubt.

---

## What to change in the topic files

- `instruments-and-ranges.md`: items 10–12 are resolved (items 1, 3, 4 here); item 15's "still to
  do" is met by the range table; item 16's register boundaries are confirmed (item 5); items 5, 7,
  8, 9 now have sources (items 8–12).
- `orchestra-seating-and-families.md`: item 10 confirmed as one orchestra's layout (item 15);
  item 19 confirmed as a convention (item 16); item 17 stays open.
- `orchestration-techniques.md`: item 14 confirmed (item 18); item 25's Alberti gap partly met
  (item 20).
- `band-arranging.md`: item 3 stays open (item 19).
- `public-domain-material.md`: the US rule is confirmed (item 21); update the pairs table with
  items 22–29, and mark the *Lyric Suite* as a revision of Seidl's scoring.

## Sources

- Rimsky-Korsakov, *Principles of Orchestration*, trans. Agate (1922), Project Gutenberg #33900,
  HTML edition with Tables A–E as images: https://www.gutenberg.org/ebooks/33900
- Forsyth, *Orchestration* (1914), text layer: https://archive.org/details/cu31924022381440
  (pp. 312, 327–328).
- HyperPhysics, playing ranges: https://hyperphysics.gsu.edu/hbase/Music/orchins.html
- Wikipedia (second-hand): [Bass guitar](https://en.wikipedia.org/wiki/Bass_guitar),
  [Standard tuning](https://en.wikipedia.org/wiki/Standard_tuning),
  [Transposing instrument](https://en.wikipedia.org/wiki/Transposing_instrument),
  [Saxophone](https://en.wikipedia.org/wiki/Saxophone),
  [Piccolo](https://en.wikipedia.org/wiki/Piccolo), [Tuba](https://en.wikipedia.org/wiki/Tuba),
  [Timpani](https://en.wikipedia.org/wiki/Timpani),
  [Pedal harp](https://en.wikipedia.org/wiki/Pedal_harp),
  [Glockenspiel](https://en.wikipedia.org/wiki/Glockenspiel),
  [Xylophone](https://en.wikipedia.org/wiki/Xylophone),
  [Celesta](https://en.wikipedia.org/wiki/Celesta),
  [Tubular bells](https://en.wikipedia.org/wiki/Tubular_bells),
  [Vibraphone](https://en.wikipedia.org/wiki/Vibraphone),
  [Marimba](https://en.wikipedia.org/wiki/Marimba),
  [Clarinet](https://en.wikipedia.org/wiki/Clarinet),
  [Bassoon](https://en.wikipedia.org/wiki/Bassoon),
  [Cor anglais](https://en.wikipedia.org/wiki/Cor_anglais),
  [Lyric Suite (Grieg)](https://en.wikipedia.org/wiki/Lyric_Suite_(Grieg)),
  [Woodwind section](https://en.wikipedia.org/wiki/Woodwind_section) (no seating found).
- Gregory Barrett, "Altissimo Register", NIU: https://www.niu.edu/gbarrett/resources/altissimo.shtml
- Hutchinson, *Music Theory for the 21st-Century Classroom*, 26.4 "Voice Ranges":
  https://musictheory.pugetsound.edu/mt21c/VoiceRanges.html
- Dave Stewart, "Top Brass: Part 2", *Sound On Sound*, June 2015 (ranges box image read):
  https://www.soundonsound.com/techniques/top-brass-part-2
- Intermission (UC Berkeley), "Instruments and Comfortable Ranges" (informal, horn figures only):
  https://intermission-berkeley.gitbook.io/docs/arranging-guide/instruments-and-comfortable-rangers
- IntMus, transposition and range page (points to a written-range handout, not opened):
  https://intmus.github.io/inttheory/12-reading-scores/a1-insttransandrange.html
- LibreTexts, *Music Appreciation: A Topical Approach*, 2.4 "The Orchestra" (seating diagram from
  the Nashville Symphony's teacher resources):
  https://human.libretexts.org/Courses/Prince_Georges_Community_College/Music_Appreciation%3A_A_Topical_Approach_to_Music_Genre_and_Style/02%3A_Elements_of_Music/2.04%3A_The_Orchestra
- Helsinki Philharmonic, woodwinds: https://helsinginkaupunginorkesteri.fi/en/content/woodwinds
- Classic FM, Roberts 2024: https://www.classicfm.com/discover-music/why-orchestras-arranged/
- Orphiq, stage plot guide: https://orphiq.com/resources/stage-plot
- *Open Music Theory* 2e, 1.20 "Texture":
  https://human.libretexts.org/Bookshelves/Music/Music_Theory/Open_Music_Theory_2e_(Gotham_et_al.)/01%3A_Fundamentals/1.20%3A_Texture
- Cornell University Library, copyright term chart: https://guides.library.cornell.edu/copyright/publicdomain
- IMSLP: [10 Pièces pittoresques](https://imslp.org/wiki/10_Pi%C3%A8ces_pittoresques_(Chabrier,_Emmanuel)),
  [Romanian Folk Dances Sz.56](https://imslp.org/wiki/Romanian_Folk_Dances,_Sz.56_(Bart%C3%B3k,_B%C3%A9la)),
  [21 Hungarian Dances](https://imslp.org/wiki/21_Hungarian_Dances,_WoO_1_(Brahms,_Johannes)),
  [Hungarian Dances (Orchestra)](https://imslp.org/wiki/21_Hungarian_Dances_(Orchestra),_WoO_1_(Brahms,_Johannes)),
  [Lyric Pieces Op.54](https://imslp.org/wiki/Lyric_Pieces,_Op.54_(Grieg,_Edvard)),
  [Valses nobles et sentimentales](https://imslp.org/wiki/Valses_nobles_et_sentimentales_(Ravel,_Maurice)),
  [Menuet antique](https://imslp.org/wiki/Menuet_antique_(Ravel,_Maurice)),
  [Miroirs](https://imslp.org/wiki/Miroirs_(Ravel,_Maurice)),
  [Jeux d'enfants](https://imslp.org/wiki/Jeux_d'enfants,_Op.22_(Bizet,_Georges)).

Refused the reader or empty: the OMT "Texture in Pop Music" chapter (403; an archived copy was
not allowed); the University of Minnesota open textbook chapter "Type I Orchestration" (403;
the likeliest source on piano-to-orchestra figures); the Berlin Philharmonic seating article (403);
the OpenLearn score-reading course (bot check); a University of Washington instrumentation PDF and
a Marshall University jazz-ensemble range PDF (both 404); a University of North Texas wind-seating
chart (archive returned HTML only).

## Not reached, and what to do next

1. **OMT "Texture in Pop Music"**: needs the page opened in a normal browser, or permission to
   read an archived copy.
2. **Piano-to-orchestra figures**: the Minnesota "Type I Orchestration" chapter (blocked) is the
   best lead for an Alberti-bass source.
3. **Comfortable bands** for harp, glockenspiel and the other tuned percussion, bass trombone,
   guitar and bass guitar (the last two are JUDGMENT now); full voice ranges.
4. **Glockenspiel exact limits**: a modern percussion source.
5. **Horn-section and big-band stage positions** (item 17).
6. Items not attempted: two chord instruments sharing a band (`band-arranging.md` 7–8), unison
   horn lines (15), producer advice on builds and breakdowns (21), pads and countermelodies,
   rhythm-section comping, the decline of divided violins by the 1950s, Strauss's Berlioz in
   English (1948), hymn-tune dates, and GM2 variation sounds.
7. **RK's tables could be read more closely** from a higher-resolution scan (the archive.org
   copies of the 1922 edition) to settle the one-step uncertainties marked above (flute and
   clarinet scope ends, bassoon and glockenspiel tops, tuba bottom).
