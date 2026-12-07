# Drumming: verification of the metal, fill, solo, method-book and timing claims

A check of the weak spots in `metal-and-solos.md`, `fills-and-sections.md` and
`groove-and-feel.md`. The three originals were not changed. Checked 2026-12-07.

## How this check was done, and its limits

- **No web search was available** for this pass (the search allowance was already spent).
  Every source below was reached by a direct address: a publisher's product page, a DOI,
  a repository record, or a link taken from the reference list of an article already
  cited in the notes. Items that needed a search to find a better source therefore stay
  STILL UNVERIFIED; that is a limit of this pass, not evidence against them.
- **Read as full text:** the Câmara et al. 2020 paper (the publisher's PDF deposited in
  the University of Oslo repository), and the Alfred Music product pages.
- **Read through a summarising fetch tool** (short quotes only, so check the paragraph
  before quoting): the *Drum!* magazine articles, Guitar World, the two *Music Theory
  Online* articles, Hudson Music, See Sharp Press, the Percussive Arts Society and Modern
  Drummer pages.
- **Catalog records** (Open Library, looked up by ISBN) were used for edition dates. A
  catalog date is the date of that edition, not always of first publication.
- Not reached: Hal Leonard product pages (addresses not found), the Smialek dissertation,
  Berger 1999, Pieslak 2007, any Modern Drummer or MusicRadar lesson on the d-beat, skank
  beat or gallop, and the members-only PAS article on song form in solos.

**Status words.** CONFIRMED = a source better than Wikipedia was read and agrees.
CORRECTED = a source was read and the note needs changing; the correction is given.
STILL UNVERIFIED = no better source was reached; treat as common practice.

---

## 1. Summary table

| # | Item | Result |
|---|------|--------|
| 1.1 | Traditional blast (M7, grid M-6) | CONFIRMED definition; grid CORRECTED (one bass drum is the usual form) |
| 1.2 | Hammer blast (M8, grid M-7) | CORRECTED (every limb in unison, cymbal included) |
| 1.3 | Bomb blast (M9, grid M-8) | CONFIRMED |
| 1.4 | Blast-beat tempos (M11, M12) | STILL UNVERIFIED (common practice) |
| 1.5 | Blast-beat origin and the three scene labels (M6, M10) | Origin CONFIRMED in outline; scene labels STILL UNVERIFIED |
| 1.6 | D-beat (M21, M22, grid M-15) | STILL UNVERIFIED (common practice) |
| 1.7 | Thrash skank versus punk polka beat (M23, M25, grids M-16 to M-19) | STILL UNVERIFIED (common practice) |
| 1.8 | Gallop definition (M1) | CONFIRMED (as a guitar rhythm) |
| 1.9 | Reverse gallop (M4, grid M-5) | CONFIRMED (as a guitar rhythm); its use on the kick STILL UNVERIFIED |
| 1.10 | How early-1980s British metal drummers placed the gallop (section 2) | Single bass drum CONFIRMED for one named drummer; "mostly in the hands" STILL UNVERIFIED and doubtful |
| 2 | Cueing the band back in after a solo (S12, rule 6) | STILL UNVERIFIED (common practice) |
| 3 | The fill catalog F1–F12 | STILL UNVERIFIED (common practice; teaching sources only) |
| 4 | Method books | 7 CONFIRMED with small corrections, 3 partly confirmed, 4 STILL UNVERIFIED; corrected list in section 4 |
| 5 | Câmara et al. 2020 timing means | CONFIRMED and filled in; one detail CORRECTED (20 drummers analysed, not 22) |

---

## 2. Metal definitions

### 1.1 Traditional blast — CONFIRMED; grid CORRECTED

- *Drum!* magazine (Brad Schlueter, January 2017 issue) describes the traditional blast as
  a "single-stroke roll played between your cymbal and snare", with the kick under every
  cymbal note. This matches claim M7.
- Two scholarly sources agree. Garza 2021 (para. 18 and note 18) names the "traditional
  blast beat", credits it to a late-1980s British grindcore drummer, and says it is "just
  one type of blast beat". Hudson 2021 (para. 2.2.1) says blast beats "usually consist of
  rapid sixteenth notes alternating between the bass drum and another part of the drum
  kit".
- **Correction.** *Drum!* says the traditional blast is usually played with **one** bass
  drum; two alternating kicks are a named variation (the article's second example). Grid
  M-6 shows the two-foot version as the main form and the one-foot version as a footnote.
  Swap them:

```
steps=16 bpm=180-210
Ride Cymbal 1 (51)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .n.n .n.n .n.n .n.n
Bass Drum 1 (36)      RF | n.n. n.n. n.n. n.n.
```
Limb check: passes. At 210 each hand plays 7.0 strokes a second and the foot 7.0.

Variation, two feet alternating (the old M-6, unchanged), 180–250:

```
steps=16 bpm=180-250
Ride Cymbal 1 (51)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .n.n .n.n .n.n .n.n
Bass Drum 1 (36)      RF | n... n... n... n...
Bass Drum 1 (36)      LF | ..n. ..n. ..n. ..n.
```
Limb check: passes. At 250 each hand plays 8.3 and each foot 4.2.

- *Drum!* also notes that the pattern can be inverted to start on the snare, and played
  open-handed (leading with the other hand). Neither needs a new grid.

### 1.2 Hammer blast — CORRECTED

- *Drum!*: "Everything hits at once in this version"; the limbs must land together with
  no flam. Its example uses two kicks, with one hand moving between a China cymbal and a
  tom and the other staying on the snare.
- **Correction.** Grid M-7 puts the cymbal on quarter notes only, so half of the hits are
  kick and snare without the cymbal. In the form *Drum!* describes, the cymbal hand plays
  every hit too. The quarter-note cymbal is a variation that rests on Wikipedia alone
  (STILL UNVERIFIED). Corrected main grid:

```
steps=16 bpm=180-250
Chinese Cymbal (52)   RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | n.n. n.n. n.n. n.n.
Bass Drum 1 (36)      RF | n... n... n... n...
Bass Drum 1 (36)      LF | ..n. ..n. ..n. ..n.
```
Limb check: passes. At 250 each hand plays 8.3 strokes a second and each foot 4.2. With
one foot (all kicks `RF`) keep it to 180–210; the foot then plays 7.0 at 210.

- The cymbal is written `n`, not `a`, because the hand now plays every eighth note.
- The "limited volume" drawback (M8) was not found in *Drum!*: STILL UNVERIFIED.
- The term "economy" for alternating feet (M8) was not found in *Drum!*: STILL UNVERIFIED.

### 1.3 Bomb blast — CONFIRMED

- *Drum!* describes it as a blast with double-time double bass underneath, usually
  starting on the snare, with snare and hi-hat sounding together, and also as a hammer
  blast with double-time feet. It credits the pattern to a Florida death metal drummer and
  gives "cannibal blast" as its other name. Grid M-8 (hands in unison on the eighths,
  feet on every sixteenth) matches and needs no change.
- One detail to add as text: *Drum!* suggests the right hand on the snare and the left on
  the hi-hat, so that the right hand lines up with the right foot.

### 1.4 Blast-beat tempos — STILL UNVERIFIED (common practice)

- The range "180 to 280, more often to 250" (M11) still rests on Wikipedia. No magazine or
  scholarly source that was reached gives a range.
- *Drum!* gives only two loose figures, and its notation was not seen, so neither can be
  mapped onto these grids: a challenge to play the bomb blast "at 175 bpm", and an extreme
  example described as equal to straight sixteenths at 240.
- "Quarter note = 350" (M12) could not be checked. The book it is attributed to is
  confirmed as a publication (section 4), but the page was not read, and the first
  edition's year is in doubt.
- Garza 2021 gives no tempo for blast beats (its tempo figures concern other things).
- Label the 180–250 range in the lesson as common practice.

### 1.5 Origin and scene labels — partly CONFIRMED

- CONFIRMED in outline: *Drum!* dates the blast beat to underground grindcore of the
  mid-1980s; Garza 2021 note 18 credits the traditional blast to the same drummer Wikipedia
  names.
- Who coined the name is **not** confirmed. *Decibel* (Chris Dick, 28 November 2011) says
  the coiner is known but does not name him, and argues that the pattern itself was played
  earlier (it points to a 1970 rock album and to 1960s jazz drumming).
- The scene labels in M10 (traditional = grindcore and early death metal, hammer = New
  York, bomb = Florida): only the bomb blast's link to a Florida death metal band is
  supported (*Drum!*). The rest is STILL UNVERIFIED.

### 1.6 The d-beat — STILL UNVERIFIED (common practice)

- No magazine lesson or scholarly source on the d-beat was reached. One page linked from
  the encyclopedia article (an interview with the band the beat is named after, Music &
  Riots, 2016) was read and does not describe the pattern.
- The kick placement in grid M-15 (steps 1, 4, 6, 9, 12, 14, snare on every off-beat
  eighth) therefore still rests on a Wikipedia tab flagged for original research, plus the
  Paste article already read for M22. Keep the grid; label it common practice. Tempo
  150–200 is a design choice.
- Scholarly leads to follow when searching is possible: Lewis F. Kennedy's doctoral thesis
  on genre in metal and hardcore (University of Hull, 2018) and Eric Smialek's
  dissertation (McGill, 2015). Both are named from memory or from Garza's bibliography and
  were **not opened**.

### 1.7 Thrash skank versus punk polka beat — STILL UNVERIFIED (common practice)

- *Drum!*'s blast-beat article does not cover the skank beat; neither *Music Theory
  Online* article mentions skank, thrash, polka or d-beat patterns.
- The working distinction in section 8 of `metal-and-solos.md`, and grids M-16 to M-19,
  stay as common practice. No correction is proposed.

### 1.8 The gallop — CONFIRMED (as a guitar rhythm)

- Guitar World (Jamie Humphries, 4 March 2025): "an eighth note followed by two 16ths",
  counted "1 _ & a"; the article stresses that it is not a triplet. This confirms the cell
  `n.nn` used in M-1 to M-3.
- The article is a guitar lesson and says nothing about drums. Claim M2 (a double pedal is
  often used for the drum gallop) is STILL UNVERIFIED.

### 1.9 The reverse gallop — CONFIRMED (as a guitar rhythm)

- Same Guitar World article: "two 16th notes followed by a single eighth note", counted
  "1 e & _". This confirms the cell `nnn.` in M-5.
- That drummers double it on the kick, the tempo 130–180, and the link to mid-1980s
  thrash are STILL UNVERIFIED (common practice). Grid M-5 is unchanged.

### 1.10 The gallop in early-1980s British heavy metal — partly CONFIRMED, partly doubtful

*Drum!* magazine's interview feature on Iron Maiden's drummer (Tim Jones, 14 August 2012)
was read. What it supports:

- **Single bass drum: CONFIRMED** for Nicko McBrain. He has used a single pedal throughout
  (one later song excepted) and is quoted: "[Playing one bass drum] is hard enough, why
  compound it with two of them?"
- **Drummer and bass guitar galloping together: CONFIRMED** in outline. The article
  describes him and the band's bassist in "galloping lockstep" on a 1983 song.
- **Where the gallop sits: the note's guess is doubtful.** The article credits his single
  pedal with fast "skipping doubles" on the bass drum in mid-1980s songs, parts it says
  most drummers could not play with one leg. That points to fast figures **on one foot**
  (placement 3 in the notes), not mainly in the hands (placement 2).
- For the earlier drummer, Clive Burr, the article speaks of a "sixteenth-note-driven"
  1982 song and quotes McBrain saying that Burr's bass drum pattern on another song has "a
  different swing point". It does not say which limb carried the gallop.

Result:

- The sentence that these drummers placed the gallop "mostly in the hands and on a single
  bass drum, with the kick marking the beat" should be split. "On a single bass drum" is
  CONFIRMED for one drummer. "Mostly in the hands" is STILL UNVERIFIED, and the one source
  read leans the other way. Label all three placements as common practice and do not
  attach placement 2 to this period.
- Grids M-1 to M-3 are generic and stay as they are. The top tempo of M-3 (105) is a
  teaching limit set by the foot-speed rule; the source shows specialists playing one-foot
  doubles much faster.
- Open question 5 in the notes ("should the gallop lesson name drummers?") can now be
  answered more firmly: a drummer can be named for **single-pedal playing**, with *Drum!*
  as the source, but still not for a particular gallop placement.

---

## 3. Cueing the band back in after a solo — STILL UNVERIFIED (common practice)

- No magazine, PAS or scholarly source on this was reached. The PAS article "Maintaining
  Song Form During Drum Solos" is for members only; no Modern Drummer lesson on the topic
  could be located without a search.
- What the notes already have from sources that were read stands: a strong finish "gives
  fellow musicians a clear cue to rejoin" (S7), and a steady backbeat under a mid-song
  solo keeps the song's feel so the band can return (S8). Both are teaching sites, not
  authorities.
- The list of five cues in rule 6, claim S12, and grid S-6 remain common practice. No
  correction is proposed. Say so in the lesson ("players usually…").

## 4. The fill catalog — STILL UNVERIFIED (common practice)

- No scholarly study of drum fills as such was found. The position in
  `fills-and-sections.md` section 7 is unchanged: Geary 2024 leaves fills and solos for
  future research, and Butterfield 2006 does not discuss them.
- Hudson 2021 and Garza 2021 (both *Music Theory Online*) were opened in this pass for
  the metal items; neither treats fills.
- The twelve fills F1–F12 are generic teaching patterns and none was contradicted by
  anything read. No grid is corrected. Present the catalog as common practice drawn from
  teaching sources.
- Leads for a later search, **named from memory and not opened**: Smialek's dissertation
  (McGill, 2015), which analyses drum writing in extreme metal; work on automatic drum-fill
  detection in the music-information-retrieval literature, which defines a fill
  operationally.

---

## 5. Method books

### 5.1 Corrected list

| Book | Verified details | Status | Source |
|---|---|---|---|
| Ted Reed, *Progressive Steps to Syncopation for the Modern Drummer* | Publisher Alfred Music, series "Ted Reed Publications"; 64 pages; ISBN 978-0-88284-795-5. The page notes it was voted second in Modern Drummer's 25 Greatest Drum Books (1993). | Title, author, publisher CONFIRMED. **Year 1958 STILL UNVERIFIED**: the publisher's page gives no first-publication year, and the catalog date (1997) is the Alfred edition. | [Alfred Music](https://www.alfred.com/progressive-steps-to-syncopation-for-the-modern-drummer/p/00-17308/) |
| Gary Chester, *The New Breed: Systems for the Development of Your Own Creativity* | Publisher Modern Drummer Publications; revised edition with CD, 2006, ISBN 978-1-4234-1812-2. Modern Drummer's profile says the material "in 1984 was released as 'The New Breed'". | Title, author, publisher CONFIRMED. **Subtitle added.** First publication **1984 per Modern Drummer's profile** (a biography text, not a catalog entry; some listings give 1985, so check the copyright page before printing a year). | [Modern Drummer profile](https://www.moderndrummer.com/drummers/gary-chester/); [catalog record](https://openlibrary.org/isbn/9781423418122) |
| Carmine Appice, *Realistic Rock* | Current editions: *The Ultimate Realistic Rock Drum Method* (Warner Bros. Publications, 2000, ISBN 0-89724-486-9) and *Realistic Rock: 35th Anniversary Special Edition* (Alfred, 2007, ISBN 0-7390-4566-0). | Title and author CONFIRMED. **Edition and publisher CORRECTED**: cite one of the two editions above. First publication 1972 is implied by the 35th-anniversary edition of 2007 and stated by Wikipedia; the original publisher is STILL UNVERIFIED. | Catalog records for [0897244869](https://openlibrary.org/isbn/0897244869) and [0739045660](https://openlibrary.org/isbn/0739045660) |
| Tommy Igoe, *Groove Essentials* | The book is *Groove Essentials: The Play-Along* (subtitle in the catalog: "A Complete Groove Encyclopedia for the 21st Century Drummer"), Hudson Music, 2005, ISBN 978-1-4234-0678-5. Hudson now sells it as "Groove Essentials 1.0 Book". The companion video teaches 47 grooves; the current book has 52 (5 bonus grooves added). | CONFIRMED, **title made exact**. The year of the video is STILL UNVERIFIED. | [Hudson Music, series page](https://hudsonmusic.com/groove-essentials/); [book page](https://hudsonmusic.com/product/groove-essentials-1-0-book/); [catalog record](https://openlibrary.org/isbn/9781423406785) |
| John Riley, *The Art of Bop Drumming* | Edited by Dan Thress; series Manhattan Music Publications; now published by Alfred Music; 80 pages; ISBN 978-0-89898-890-1. Catalog date 1994. | CONFIRMED (1994, Manhattan Music; now Alfred). **Editor added.** | [Alfred Music](https://www.alfred.com/products/the-art-of-bop-drumming-00-mmbk0056cd); [catalog record](https://openlibrary.org/isbn/9780898988901) |
| Jim Chapin, *Advanced Techniques for the Modern Drummer: Coordinated Independence as Applied to Jazz and Be-Bop* | "First published in 1948" (PAS). Current edition sold by Alfred Music, 64 pages, ISBN 978-0-7579-9540-8. | CONFIRMED. **Subtitle added.** | [PAS Hall of Fame](https://pas.org/jim-chapin/); [Alfred Music](https://www.alfred.com/products/advanced-techniques-for-the-modern-drummer-00-0681b) |
| David Garibaldi, *Future Sounds: A Book of Contemporary Drumset Concepts* | Alfred Music; 64 pages; ISBN 978-0-7390-1912-2. | Title, author, publisher CONFIRMED. **Subtitle added. Year in doubt**: the notes say 1990, the catalog record for this ISBN says 1992. Check the copyright page. | [Alfred Music](https://www.alfred.com/products/future-sounds-00-16921); [catalog record](https://openlibrary.org/isbn/9780739019122) |
| Rick Mattingly and Rod Morgenstein, *The Drumset Musician* | Hal Leonard, 1997; ISBN 978-0-7935-6554-2. | CONFIRMED (catalog only; the publisher's page was not reached). | [Catalog record](https://openlibrary.org/isbn/9780793565542) |
| Scott Schroedl, *Play Drums Today! Level 1: A Complete Guide to the Basics* | Hal Leonard, 2001; ISBN 978-0-634-02185-5. | CONFIRMED (catalog only). **Level and subtitle added.** | [Catalog record](https://openlibrary.org/isbn/9780634021855) |
| Mick Berry and Jason Gianni, *The Drummer's Bible: How to Play Every Drum Style from Afro-Cuban to Zydeco* | See Sharp Press; second edition, ISBN 1-937276-19-5 (catalog date 2012). The styles covered include metal. | Title, authors, publisher CONFIRMED. **First-edition year STILL UNVERIFIED** (Wikipedia cites 2003; not checked). The "350" tempo claim was not checked against the book. | [See Sharp Press](https://www.seesharppress.com/books1.html); [catalog record](https://openlibrary.org/isbn/9781937276195) |
| Derek Roddy, *The Evolution of Blast Beats* | Sold by Hudson Music as book and e-book with audio; the description names bomb, hyper, freehand and traditional blasts. Garza 2021 cites it as "2007, Hudson". | Title and author CONFIRMED; year and publisher as cited by Garza (secondary). | [Hudson Music](https://hudsonmusic.com/product/the-evolution-of-blast-beats/) |
| George Lawrence Stone, *Stick Control for the Snare Drummer* | Current edition Stone Percussion Books, 2009, ISBN 978-1-892764-04-1. | Title and author CONFIRMED. **Year 1935 and the original publisher STILL UNVERIFIED** (the PAS page was cut off behind a sign-in). | [Catalog record](https://openlibrary.org/isbn/9781892764041); [PAS Hall of Fame](https://pas.org/george-lawrence-stone/) |
| Charles Wilcoxon, *The All-American Drummer: 150 Rudimental Solos* | Not reached. | STILL UNVERIFIED | — |
| Steve Houghton, *Studio and Big Band Drumming* | Not reached. | STILL UNVERIFIED | — |
| James Morton, *You Can Teach Yourself Drums* (Mel Bay, 1990) | Not reached. | STILL UNVERIFIED | — |

### 5.2 What to change in the notes' lists

- Replace "Tommy Igoe, *Groove Essentials* (2005)" with *Groove Essentials: The
  Play-Along* (Hudson Music, 2005).
- Give Appice's book with an edition: *The Ultimate Realistic Rock Drum Method* (Warner
  Bros. Publications, 2000) or *Realistic Rock: 35th Anniversary Special Edition* (Alfred,
  2007); "first published 1972" only with a caution.
- Add the subtitles for Chester, Chapin and Garibaldi, and the editor for Riley.
- Hold back the years for Reed (1958), Stone (1935), Garibaldi (1990 or 1992) and the
  first edition of Berry and Gianni until a copyright page or a library record has been
  seen.
- Wilcoxon, Houghton and Morton stay on the "to be checked" list.

---

## 6. Câmara et al. 2020: per-instrument timing means — CONFIRMED and filled in

**Source.** Guilherme Schmidt Câmara, Kristian Nymoen, Olivier Lartillot and Anne
Danielsen, "Timing Is Everything… Or Is It? Effects of Instructed Timing Style, Reference,
and Pattern on Drum Kit Sound in Groove-Based Performance", *Music Perception* 38(1),
2020, 1–26. <https://doi.org/10.1525/mp.2020.38.1.1>. Open copy in the University of Oslo
research archive: <https://hdl.handle.net/10852/79965> (the publisher's PDF). Tables 2, 3
and 4 and the discussion were read as text.

**Design, as stated in the paper.**

- 22 professional drummers took part; the data of two were excluded, so every figure is
  for **N = 20**. (Item 13 of `groove-and-feel.md` says 22: CORRECTED.)
- Tempo **96 bpm**. Two patterns (a simple back-beat and a busier variation), three
  styles (laid-back, on-beat, pushed), two references (metronome, instrumental backing
  track). Kit: hi-hat, snare, kick.
- Onsets are measured against the timing reference. Negative = early.

**Mean onset per instrument (Table 2), in ms, with the standard deviation in brackets.**

| Instrument | Laid-back | On-beat | Pushed | Metronome ref. | Instrumental ref. | Pattern 1 | Pattern 2 |
|---|---|---|---|---|---|---|---|
| Snare | +17 (14) | −10 (9) | −52 (20) | −16 (7) | −14 (9) | −13 (7) | −16 (8) |
| Kick | +7 (14) | −14 (10) | −53 (22) | −21 (8) | −19 (8) | −19 (9) | −21 (8) |
| Hi-hat | +15 (17) | −9 (10) | −46 (21) | −14 (8) | −12 (8) | −11 (7) | −16 (8) |

**Differences between styles (Table 3), in ms; all significant at p < .001.**

| Comparison | Snare | Kick | Hi-hat |
|---|---|---|---|
| Laid-back later than on-beat | 27 (13) | 20 (13) | 24 (16) |
| Pushed earlier than on-beat | 42 (22) | 39 (27) | 37 (24) |
| Laid-back to pushed | 69 (31) | 60 (36) | 61 (34) |

**Other findings in the paper that bear on the notes.**

- Even "on the beat" the drummers played a little early (about 10 to 20 ms ahead of the
  reference), least on the hi-hat. With the instrumental reference the snare and hi-hat
  were almost exactly on it (about −4 and −3 ms).
- With the instrumental reference all onsets were 5–10 ms later than with the metronome
  (Table 4), and the styles were further apart. The statement in item 13 that the effect
  was larger with the backing track is CONFIRMED.
- **Laid-back is not symmetrical across the kit.** The kick stayed closer to the beat (+7)
  than the snare (+17); the kick-to-snare gap of 10 ms (SD 7) in the laid-back style was
  significantly larger than in the on-beat (4 ms) and pushed (1 ms) styles. Some drummers
  said they did this on purpose.
- **Pushed was larger than laid-back.** The authors discuss this asymmetry and suggest
  that the pushed style was less familiar, or that more earliness is acceptable before a
  part sounds rushed than lateness before it sounds sloppy.
- Spread between players was wider in the pushed (about 24 ms) and laid-back (17 ms)
  styles than on the beat (12 ms).
- The authors put the range at about a 128th note (19.6 ms) to a 64th note (39.1 ms) at
  96 bpm.

**What this means for the numbers in `groove-and-feel.md` section 2.4** (not edited; for
the owner to decide).

- The "laid-back" rows (+8 to +25 ms, snare first) agree with the measured means: snare
  +17 and hi-hat +15 against the reference, kick +7. A laid-back setting that moves the
  snare and hi-hat more than the kick is supported by the data.
- The "pushed" rows (−5 to −20 ms) are **well short of what was measured** (−46 to −53 ms
  against the reference, 37 to 42 ms earlier than the same players' on-beat strokes).
- The "hard limit ±30 ms" is narrower than the measured pushed means. As a design choice
  it can stay, but it should not be presented as what drummers do.
- All of this is one tempo (96 bpm), two simple patterns and deliberately produced styles;
  it should not be scaled to other tempos without saying so.

---

## 7. Sources read in this pass

Scholarly
- Câmara, Nymoen, Lartillot and Danielsen 2020, as above.
  <https://doi.org/10.1525/mp.2020.38.1.1>; open copy <https://hdl.handle.net/10852/79965>
- Jose M. Garza Jr., "Transcending Time (Feels): Riff Types, Timekeeping Cymbals, and Time
  Feels in Contemporary Metal Music", *Music Theory Online* 27.1 (2021).
  <https://www.mtosmt.org/issues/mto.21.27.1/mto.21.27.1.garza.html> (re-read for blast
  types: only the traditional and the gravity blast are named; no hammer, bomb, skank,
  d-beat or gallop)
- Stephen S. Hudson, "Compound AABA Form and Style Distinction in Heavy Metal", *Music
  Theory Online* 27.1 (2021).
  <https://www.mtosmt.org/issues/mto.21.27.1/mto.21.27.1.hudson.html> (first two thirds
  read; the author's first name is given from memory)

Drum and guitar magazines
- Brad Schlueter, "11 Blastbeats to Master", *Drum!*, January 2017 (online 22 December
  2016).
  <https://drummagazine.com/11-blastbeats-to-master-improve-your-technique-with-this-extreme-chops-challenge/>
- Tim Jones, "Nicko McBrain: Unleashing the Beast", *Drum!*, 14 August 2012.
  <https://drummagazine.com/nicko-mcbrain-unleashing-the-beast/>
- Jamie Humphries, gallop rhythms lesson, Guitar World, 4 March 2025.
  <https://www.guitarworld.com/lessons/gallop-rhythms-heavy-metal-guitar-part-1>
- Chris Dick, "Who Owns the Blastbeat?", *Decibel*, 28 November 2011.
  <https://www.decibelmagazine.com/2011/11/28/who-owns-the-blastbeat/>
- Modern Drummer, profile of Gary Chester. <https://www.moderndrummer.com/drummers/gary-chester/>
- Music & Riots, interview with Discharge, 21 June 2016 (no description of the beat).
  <https://musicandriots.com/d-beat-lives-on-our-interview-with-discharge/>

Publishers and societies
- Alfred Music product pages for Reed, Riley, Chapin and Garibaldi (links in section 5).
- Hudson Music pages for *Groove Essentials* and *The Evolution of Blast Beats*.
- See Sharp Press catalog page. <https://www.seesharppress.com/books1.html>
- Percussive Arts Society Hall of Fame pages for Jim Chapin and George Lawrence Stone.

Named but **not opened** (leads only): Eric T. Smialek, "Genre and Expression in Extreme
Metal Music, ca. 1990–2015" (Ph.D. dissertation, McGill University, 2015); Harris M.
Berger, *Metal, Rock, and Jazz* (University Press of New England, 1999); Jonathan Pieslak,
"Re-casting Metal: Rhythm and Meter in the Music of Meshuggah", *Music Theory Spectrum*
29(2), 2007 (these three as listed in Garza's bibliography); Lewis F. Kennedy's Hull
thesis (from memory).

## 8. What is still open

1. D-beat, skank versus polka beat, blast tempos, the hammer blast's quarter-note cymbal
   variation, and the kick doubling the reverse gallop: all common practice until a method
   book (Roddy 2007; Berry and Gianni) or a magazine lesson is read.
2. Cueing the band back in, and the fill catalog: no authority found; common practice.
3. Years for Reed, Stone, Garibaldi, the first Berry and Gianni edition, and the first
   *New Breed* printing; all details for Wilcoxon, Houghton and Morton.
4. A second pass with web search available would most usefully target: a Modern Drummer or
   MusicRadar lesson on the d-beat and the skank beat; the Smialek dissertation; the Hal
   Leonard pages for Chester, Mattingly and Morgenstein, and Schroedl.
