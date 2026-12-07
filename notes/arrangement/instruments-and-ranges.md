# Arrangement notes: instruments, ranges and General MIDI

Research notes for the planned Arrangement and Orchestration sections: each
instrument's range (sounding and written), its registers, and the General MIDI
program that plays it. Researched 2026-12-07 (first pass).

**How to read the marks**

- **VERIFIED**: a source was opened and read in this pass (web pages through a
  summarising fetch tool, so check the paragraph itself before printing a number).
- **VERIFIED (secondary)**: read in a source that reports someone else's work
  (an encyclopedia article, a summary), not the work itself.
- **UNVERIFIED**: common knowledge or a search-result snippet; the page itself
  was not read. Do not print as fact until checked.
- **DERIVED**: computed by us from verified figures (for example, a written
  range worked out from a sounding range and a verified transposition).
- **JUDGMENT**: our proposal for the app.

Octave numbers: middle C = C4 = MIDI note 60 throughout.

---

## 1. Transpositions (how written notes relate to sounding notes)

1. The interactive open textbook *Introduction to Music Theory* (IntMus,
   CC BY-NC-SA) lists these transpositions, written to sounding. VERIFIED.
   https://intmus.github.io/inttheory/12-reading-scores/a1-insttransandrange.html

   | Instrument | Sounds |
   |---|---|
   | Clarinet in B♭, trumpet in B♭, soprano sax | a major 2nd lower |
   | Bass clarinet in B♭, tenor sax | a major 9th lower |
   | Clarinet in A | a minor 3rd lower |
   | Clarinet in E♭ | a minor 3rd higher |
   | Alto sax | a major 6th lower |
   | Baritone sax | a major 13th lower |
   | English horn, horn in F | a perfect 5th lower |
   | Alto flute (in G) | a perfect 4th lower |
   | Piccolo | an octave higher |
   | Bass flute, contrabassoon, double bass, guitar | an octave lower |

   Non-transposing (sound as written): voice, piano, violin, viola, cello,
   flute, oboe, bassoon, trombones, euphonium, tuba, harp. VERIFIED (same page).

2. The C trumpet is non-transposing and is commonly used in American orchestras
   alongside the B♭ trumpet. VERIFIED (secondary: Wikipedia, "Trumpet").

3. Horn parts in older bass-clef notation were written an octave lower than the
   modern rule (so they sound a 4th higher than written); the newer convention
   uses the same transposition in both clefs. VERIFIED (secondary: Wikipedia,
   "French horn"). Teaching consequence: our pages should use the modern rule
   only and mention the old one in a note at most.

## 2. Sounding ranges

4. HyperPhysics (Georgia State University, R. Nave, "Some data on orchestral
   instruments", citing Rossing, *The Science of Sound*, p. 219, and White &
   White, p. 280) gives these playing ranges as pitches with frequencies, so
   they are **sounding** ranges. The upper figures are labelled "approx. upper
   limit". VERIFIED.
   https://hyperphysics.gsu.edu/hbase/Music/orchins.html

   | Instrument | Sounding range | MIDI | Written range (DERIVED) |
   |---|---|---|---|
   | Violin | G3–E7 | 55–100 | same |
   | Viola | C3–C6 | 48–84 | same |
   | Cello | C2–E5 | 36–76 | same |
   | Double bass | E1–B3 | 28–59 | E2–B4 |
   | Flute | C4–C7 | 60–96 | same |
   | Oboe | B♭3–F6 | 58–89 | same |
   | English horn | E♭3–B♭5 | 51–82 | B♭3–F6 |
   | Clarinet in B♭ | D3–B♭6 | 50–94 | E3–C7 |
   | Bass clarinet in B♭ | D2–F5 | 38–77 | E3–G6 |
   | Bassoon | B♭1–B♭5 | 34–82 | same |
   | Contrabassoon | B♭0–E♭3 | 22–51 | B♭1–E♭4 |
   | Horn (double, F/B♭) | B1–F5 | 35–77 | F♯2–C6 |
   | Trumpet in B♭ | E3–B♭5 | 52–82 | F♯3–C6 |
   | Tenor trombone | E2–B♭4 | 40–70 | same |
   | Bass trombone | B1–B♭4 | 35–70 | same |
   | Timpani (set) | F2–F4 | 41–65 | same |
   | Harp | B0–G♯7 | 23–104 | same |

5. **Saxophones.** Most saxophones share one written range of just over two and
   a half octaves: from the B♭ below middle C (B♭3) to the F two and a half
   octaves above (F6); higher notes are possible with altissimo fingerings.
   VERIFIED (secondary: Wikipedia, "Saxophone"). Sounding ranges, DERIVED from
   that and item 1:

   | Sax | Written | Sounding | MIDI |
   |---|---|---|---|
   | Soprano (B♭) | B♭3–F6 | A♭3–E♭6 | 56–87 |
   | Alto (E♭) | B♭3–F6 | D♭3–A♭5 | 49–80 |
   | Tenor (B♭) | B♭3–F6 | A♭2–E♭5 | 44–75 |
   | Baritone (E♭) | B♭3–F6 | D♭2–A♭4 | 37–68 |

   Many baritone saxes have a low A key (sounding C2). UNVERIFIED.

6. **Trumpet** written range F♯3 (the F♯ below middle C) to C6; pedal tones
   below and higher notes above are possible. VERIFIED (secondary: Wikipedia,
   "Trumpet"). This matches the HyperPhysics sounding range exactly once
   transposed. Agreement between two sources.

7. **Guitar and bass guitar** (for the band section). Guitar is written an
   octave above sounding (VERIFIED, item 1); standard tuning's low string sounds
   E2 (written E3), and a four-string bass's low string sounds E1. UNVERIFIED in
   this pass (common knowledge; confirm before printing).

8. **Piccolo** sounds an octave above written (VERIFIED, item 1); its written
   range of about D4–C7 (sounding D5–C8) is UNVERIFIED.

9. **Tuba, euphonium, celesta, glockenspiel, xylophone, tubular bells**: no
   range read in this pass. UNVERIFIED; still to do.

### Differences between sources (record, don't hide)

10. **Horn.** Wikipedia's "French horn" says "the playing range of the double
    horn is from C2 to C6", but its own chart caption describes a different
    span, and it does not say whether C2–C6 is written or sounding.
    HyperPhysics gives sounding B1–F5 (written F♯2–C6). The tops agree if
    Wikipedia's C6 is written; the bottoms differ. VERIFIED (both read).
    Proposed: use HyperPhysics (sounding B1–F5) as the outer limit. JUDGMENT.
11. **English horn bottom.** HyperPhysics gives sounding E♭3; the usual figure
    is written B3, sounding E3 (one semitone higher). UNVERIFIED; check a
    second source.
12. **Bassoon top.** HyperPhysics gives B♭5; many orchestration charts stop
    around E5 for ordinary use. UNVERIFIED; the B♭5 is an extreme.
13. **String tops** are soft limits: the HyperPhysics tops (violin E7, viola C6,
    cello E5, bass B3) are lower than what professional players and many charts
    allow. Wikipedia's "Range (music)" notes woodwinds and strings have no
    theoretical upper limit, while brass can go below their range (pedal tones).
    VERIFIED (secondary).
14. **Range definitions.** Wikipedia distinguishes sounding range, written
    range, and "designated range" (notes a player can control well for timbre,
    dynamics and duration). VERIFIED (secondary). Our pages should show two
    bands per instrument: the full range and a comfortable range. JUDGMENT.
15. **Comfortable ranges.** No source read in this pass gives comfortable
    ranges as numbers (the one magazine article that has them puts them in an
    image). Its text advises keeping parts "within comfortable limits to avoid
    the sound of the instrument becoming thin, strained and unmusical"
    (Dave Stewart, "Top Brass: Part 2", *Sound On Sound*, June 2015). VERIFIED.
    https://www.soundonsound.com/techniques/top-brass-part-2
    **Still to do:** find a readable source for comfortable ranges.

## 3. Registers and character

16. **Clarinet registers** (written pitches). Chalumeau: E3 to B♭4, with the
    top few notes (G4–B♭4) called the throat tones and sometimes treated as a
    separate bridging register; clarion: B4 to C6; altissimo: above C6 (sources
    differ on whether it starts at C6 or C♯6). The player crosses from
    chalumeau to clarion with the register key ("the break"). UNVERIFIED (search
    summary of several clarinet pedagogy pages; open one, e.g. NIU's clarinet
    pages, https://www.niu.edu/gbarrett/resources/altissimo.shtml, before printing).
17. **Forsyth (1914) on the clarinet.** Its three registers differ markedly in
    colour; the bottom octave, still called the chalumeau, has "a hollow reedy
    intensity", is lost in a loud tutti and can be over-coloured in thin
    passages; the region just above it (the throat) is "the very worst part of
    the instrument, the weakest in quality". He warns students not to treat
    clarinets as middle-register instruments: their most effective registers
    are top and bottom. VERIFIED (public-domain text read; the exact notes of
    the "worst part" are in music type the scan's text layer lost).
    Cecil Forsyth, *Orchestration* (Macmillan, 1914).
    https://archive.org/details/cu31924022381440
18. **Rimsky-Korsakov on woodwind registers.** Flutes, oboes, clarinets and
    bassoons are roughly equal in power; each has low, middle, high and very
    high registers that blend into each other but sound strikingly different
    when a part jumps between them. Oboes and bassoons are "nasal" and dark,
    flutes and clarinets bright; low oboe and bassoon are thick and rough, very
    high notes shrill and dry. VERIFIED.
    Rimsky-Korsakov, *Principles of Orchestration*, trans. Edward Agate (1922),
    ch. I. https://www.gutenberg.org/ebooks/33900
19. His one-word characters for extreme registers (low / very high): flute
    dull, cold / brilliant; oboe wild / hard, dry; clarinet ringing,
    threatening / piercing; bassoon sinister / tense. He adds that no timbre
    makes a mood by itself; melody, harmony, rhythm and dynamics matter more.
    VERIFIED (same). Usable on pages as "one composer's view", quoted.
20. **Brass balance.** Trumpets, trombones and tubas are about equal in
    strength; horns in forte are about half as strong, so two horns balance one
    trumpet or trombone, and horns should be marked one dynamic louder than the
    rest of the brass to match. Brass brightens as it rises. VERIFIED (same, ch. I).

## 4. General MIDI

21. GM programs used for orchestra and band (shown 1–128; the app stores them
    0–127, so subtract 1: `web/src/gmInstruments.ts` uses program = index).
    VERIFIED against Wikipedia "General MIDI" and our own file.

    | # | Program | # | Program |
    |---|---|---|---|
    | 1 | Acoustic Grand Piano | 57 | Trumpet |
    | 9 | Celesta | 58 | Trombone |
    | 10 | Glockenspiel | 59 | Tuba |
    | 14 | Xylophone | 60 | Muted Trumpet |
    | 15 | Tubular Bells | 61 | French Horn |
    | 17–19 | Drawbar, Percussive, Rock Organ | 62 | Brass Section |
    | 20 | Church Organ | 65 | Soprano Sax |
    | 25–26 | Acoustic Guitar (nylon, steel) | 66 | Alto Sax |
    | 27–31 | Electric guitars (jazz, clean, muted, overdriven, distortion) | 67 | Tenor Sax |
    | 33–36 | Acoustic Bass, Electric Bass (finger, pick), Fretless | 68 | Baritone Sax |
    | 41 | Violin | 69 | Oboe |
    | 42 | Viola | 70 | English Horn |
    | 43 | Cello | 71 | Bassoon |
    | 44 | Contrabass | 72 | Clarinet |
    | 45 | Tremolo Strings | 73 | Piccolo |
    | 46 | Pizzicato Strings | 74 | Flute |
    | 47 | Orchestral Harp | 89–96 | Pads |
    | 48 | Timpani | 49–50 | String Ensemble 1, 2 |
    | 53 | Choir Aahs | 56 | Orchestra Hit |

22. **GM limits that shape the lessons.**
    - No separate first and second violins: both are program 41 (or a string
      ensemble); to hear them apart, put them on two channels and pan them
      left and right. VERIFIED (the program list has one Violin). Panning is
      JUDGMENT.
    - Missing from GM1: bass clarinet, contrabassoon, alto flute, cornet,
      flugelhorn, euphonium, bass trombone, piccolo trumpet. VERIFIED (absent
      from the 128 names). Proposed stand-ins: clarinet or bassoon played low,
      trombone for bass trombone, trumpet for cornet. JUDGMENT.
    - Channel 10 is reserved for percussion, leaving 15 melodic channels for
      everything else. VERIFIED (secondary: Wikipedia). A full orchestra (picc,
      2 fl, 2 ob, 2 cl, 2 bsn, 4 hn, 3 tpt, 3 tbn, tuba, timp, harp, 5 string
      parts) needs more than 15 parts, so doubled players must share a channel
      (e.g. Flute 1+2 on one channel). JUDGMENT.
    - GM1 devices need only 24 simultaneous notes; GM2 raises that to 32 and
      adds variation banks whose use is left to each maker. VERIFIED
      (secondary). Our SoundFont player probably allows more, but tutti
      examples with sustained strings should be checked for dropped notes.
      JUDGMENT.
    - GM sounds play any MIDI note, including notes no real instrument can
      play. The app should flag or refuse notes outside an instrument's range
      (show the comfortable band and the extreme band). JUDGMENT.

## Still to do

- A readable source with comfortable (not extreme) ranges for every instrument,
  and a second source for strings, tuba, percussion and harp ranges.
- Open a clarinet pedagogy page to confirm the register boundaries in item 16.
- Check GM2 variation sounds (a GM2 table) if we decide to use them.
