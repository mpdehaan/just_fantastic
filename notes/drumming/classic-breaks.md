# Drumming: classic breaks as patterns (research notes)

Research notes for teaching famous drum breaks as programmed patterns: shown on the
16-step grid and played with General MIDI drums. Nothing here uses, needs or points to a
copy of any recording. Grid format, velocity letters and limb labels are those of
`styles.md`.

## How to read these notes

**Method.** Web pages were read in December 2026. No audio was downloaded or listened to,
so nothing below was checked by ear. Books were not opened. The web search allowance ran
out part-way through, so the eight secondary breaks are less well sourced than the Amen
break.

**Labels.**
- VERIFIED = a source that was opened (or, where stated, returned in a search summary)
  supports the claim. "VERIFIED (2 sources)" and so on gives the count.
- UNVERIFIED = from general knowledge, or from a source that could not be opened. Check by
  ear or against a printed transcription before publishing.
- Many drum-lesson pages print their notation as images, which could not be read. For
  those, only the page's words count as verification.

**Grid additions used here.**
- `repeat: <piece> step N ×2` = the per-cell repeat.
- `flam: <piece> step N` = flam on that cell.
- `offset: <row> +N ms` = per-row timing offset (positive = late).
- Extra GM notes: Crash Cymbal 1 (49), Tambourine (54), Hi Bongo (60), Low Bongo (61),
  Mute Hi Conga (62), Open Hi Conga (63), Low Conga (64), Maracas (70), Castanets (85).
  UNVERIFIED here (standard GM Level 1 map, not re-checked in this session).

**Relation to `styles.md`.** Section 10 of `styles.md` deliberately moved its generic
breakbeat grids away from the Amen pattern and says "Do not copy a named break". These
notes do the opposite on purpose, at the owner's request: they name the break and
transcribe it. If these lessons go ahead, that tip in `styles.md` needs rewording so the
two do not contradict each other.

---

## 1. The Amen break

### 1.1 Facts

| Item | Finding | Status |
|---|---|---|
| Record | "Amen, Brother", The Winstons, B-side of "Color Him Father", 1969, Metromedia | VERIFIED (Wikipedia "Amen break", "The Winstons"; MusicRadar) |
| Drummer | Gregory C. Coleman (MusicRadar gives "Gregory Sylvester Coleman") | VERIFIED |
| Where | A four-bar drum solo starting about 1:26 into the track, about seven seconds long | VERIFIED (Wikipedia; Hein) |
| Source tune | Based on the gospel song "Amen" and a guitar riff Curtis Mayfield had played for Richard Spencer | VERIFIED (Wikipedia) |
| Who shaped the break | Spencer said he directed it; organist Phil Tolotta credited it to Coleman alone | VERIFIED that both claims are made (Wikipedia) |
| Tempo | **Sources disagree: 132** (Pete Riley, Rhythm magazine), **136** (PedagoNet tutorial, the figure Wikipedia uses), **137** (Computer Music). A maker's demo uses 130, which is a demo tempo, not a measurement | VERIFIED that each figure is published; treat "about 132–138" as approximate |
| Length check | Four bars at 137 bpm last 7.0 s, at 132 bpm 7.3 s; both fit "about seven seconds" | Arithmetic |

### 1.2 The four bars

Bars 1 and 2 are the groove Coleman plays through most of the track. Bar 3 delays the
second backbeat by an eighth note. Bar 4 leaves the downbeat empty, moves the kick pair
to the "and" of 1, and replaces one ride note with a crash.

```
steps=16 bpm=132-138
Bar 1 and bar 2 (identical)
Ride Cymbal 1 (51)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a..g .g.. a..g
Bass Drum 1 (36)      RF | n.n. .... ..nn ....
```
```
Bar 3
Ride Cymbal 1 (51)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a..g .g.. ..a.
Bass Drum 1 (36)      RF | n.n. .... ..n. ....
```
```
Bar 4
Ride Cymbal 1 (51)    RH | n.n. n.n. n... n.n.
Crash Cymbal 1 (49)   RH | .... .... ..a. ....
Acoustic Snare (38)   LH | .g.. a..g .g.. ..a.
Bass Drum 1 (36)      RF | ..nn .... ..n. ....
```

Hit positions: VERIFIED (2 sources that give exact positions, plus 3 that agree in words).
- Elephant Drums prints a text tab with exactly these positions for ride, crash, snare
  and kick in all four bars.
- Ethan Hein ("Building the Amen break", 2023) builds the pattern in words, step by step:
  no kick on beat 3 in any bar and none on the downbeat of the last bar; the beat-4 snare
  delayed an eighth in the last two bars; the kick doubled on the "and" of 3 in the first
  two bars and on the "and" of 1 in the last bar; snare pickups on the sixteenth before
  beat 3 and before the "and" of 3 in every bar, before the next downbeat in the first two
  bars, and before the "and" of 1 in the last bar. Every one of these matches the tab.
- Wikipedia: two bars of the previous beat; "In the third bar, he delays a snare hit";
  in the fourth "he leaves the first beat empty, then plays a syncopated pattern and an
  early crash cymbal".
- Pete Riley (Rhythm, via MusicRadar, 2019): eighth notes on the ride, backbeat on 2 and
  4, sixteenth ghost notes, "groups of two 16th-notes on the bass drum", and the final
  backbeat "an eighth-note later" in bars 3 and 4.
- Computer Music (via MusicRadar, 2016): the double kick becomes a single hit in bar 3;
  the crash falls between beats 3 and 4, "a very unusual way of marking the end of the
  phrase".

Velocity letters (`g`, `n`, `a`): UNVERIFIED as exact values. No source gives velocities.
What sources say about dynamics is in 1.3.

### 1.3 Where the sources disagree

| Point | Readings | Suggested handling |
|---|---|---|
| Cymbal on the "and" of 3 in bar 4 | Crash (Elephant Drums, Wikipedia, Computer Music). Hein writes an **open hi-hat** there | Teach it as Crash Cymbal 1 and mention the open hi-hat reading |
| Ride or hi-hat | Every source that names the cymbal says ride, in eighth notes. No source read gives a hi-hat reading for the main pattern. Computer Music adds a **pedalled hi-hat on every beat**, "barely audible" in bars 1–3 | Ride row as written; optional Pedal Hi-Hat (44) row, LF, `g... g... g... g...` |
| Ghost notes | Riley calls the extra snares ghost notes. The Elephant Drums tab marks all snares alike. Computer Music says the snare at the end of bar 1 is quieter than the main snares "though not as quiet as a ghost note" | Keep steps 8 and 10 as `g`; consider `n` at a low velocity for step 16 in bars 1–2 |
| The kick pair (steps 11–12, bars 1–2) | Computer Music: the first of the two is quieter | Lower the velocity of step 11 slightly |
| Ride dynamics | Computer Music: full strength, no variation, until the crash | Keep the ride flat (an exception to the usual "vary the hats" advice) |
| Step 2 snare in bar 4 | In the tab and in Hein. Not mentioned by Wikipedia, Riley or Computer Music, whose descriptions are less detailed | Keep, as `g` |
| Tempo | 132, 136, 137 (see 1.1) | Show "about 136" and say it is approximate |

### 1.4 Feel

- Straight sixteenths on paper, played loosely. Hein shows the audio against a sixteenth
  grid and writes that "hardly any of them are exactly where they are 'supposed' to be",
  and that this step "can't" be shown in notation. VERIFIED. No source gives a swing
  percentage or timing figures in milliseconds.
- Computer Music says hand programming struggles to capture the timing and suggests
  taking a groove template from the recording. That route uses the recording, so it is
  out of scope here. VERIFIED that the advice is given.
- Working suggestion for the lesson: 52–55% sixteenth swing, or none, plus small velocity
  variation on the snares. UNVERIFIED (judgment, not measured).
- Hein also argues that the sound of the recording does "as much musical work" as the
  placement of the hits. A GM rendering teaches the pattern, not the sound; the lesson
  should say so.

### 1.5 Playability

- At 137 bpm a sixteenth lasts 109 ms, so the kick pair on steps 11–12 is two strokes at
  about 9 per second. That is over the 7-per-second foot guide in `styles.md`; it is a
  double stroke, played once per bar. Riley's lesson treats it as the hard part.
- Hands never exceed eighth notes on the ride plus single snare strokes. No limb plays two
  pieces on one step: the crash replaces the ride note on step 11 of bar 4.

### 1.6 How the break was re-used (described as patterns)

What the sources support:
- Hip-hop looped it at or below its own speed (N.W.A slowed it; Mantronix's "King of the
  Beats", 1988, edited and processed it). VERIFIED (Wikipedia; MusicRadar).
- Jungle and drum & bass sped it up and chopped it. PedagoNet: about 136 bpm originally,
  about 175 for drum & bass, reached by raising the pitch (its example is four semitones).
  VERIFIED. Arithmetic: 137 bpm raised four semitones is 173 bpm.
- Slicing: one slice per sixteenth note, each slice on its own key; then changing which
  slice plays on a step without moving the step; pitch-bending single hits, "particularly
  snares"; deleting notes to create shuffle (Computer Music, 2011). Speeding the loop up
  by re-pitching and resampling (Future Music, 2021). VERIFIED (pages read).
- Asymmetric groupings such as 3+3+2 over an even pulse are described for electronic dance
  music by Mark Butler. VERIFIED only as cited in secondary sources.

The four patterns below are illustrations made for these notes from those operations.
They are not transcriptions of any jungle record. UNVERIFIED as patterns.

**J1. Straight loop, faster.** The four bars of 1.2 at 160–175 bpm.

**J2. One bar on repeat.** Bar 3 alone, looped. The displaced snare (steps 5 and 15)
becomes the whole groove.

**J3. Restart in 3+3+2.** The first six sixteenths of bar 1 (kick, kick, snare) played
twice, then its first four.

```
steps=16 bpm=160-175
Ride Cymbal 1 (51)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... ..a. ....
Bass Drum 1 (36)      RF | n.n. ..n. n... n.n.
```

**J4. Snare rush.** The snare slice repeated to end a phrase, usually with rising pitch.

```
steps=16 bpm=160-175
Ride Cymbal 1 (51)    RH | n.n. n.n. .... ....
Acoustic Snare (38)   LH | .... a..g .g.. ....
Acoustic Snare (38)   R/L | .... .... .... gnna
Bass Drum 1 (36)      RF | n.n. .... n... ....
repeat: Acoustic Snare step 15 ×2
repeat: Acoustic Snare step 16 ×2
```

### 1.7 History

| Claim | Status |
|---|---|
| "Amen, Brother" appeared on the *Ultimate Breaks and Beats* compilation series in 1986 | VERIFIED (Wikipedia) |
| Salt-N-Pepa's "I Desire" (1986) was among the first records to sample it; N.W.A's "Straight Outta Compton" and Rob Base & DJ E-Z Rock's "Keep It Going Now" (1988) followed | VERIFIED (Wikipedia; Mixdown) |
| In the early 1990s it became central to British jungle and drum & bass | VERIFIED (Wikipedia; MusicRadar; Trench) |
| Often called the most sampled drum break; the BBC headline counts 1,500 songs | VERIFIED that the claims are made (Wikipedia citing BBC, 2015; MusicRadar). Counts come from user-edited databases |
| Spencer owned the copyright in "Amen, Brother"; neither he nor Coleman received royalties for the sampling | VERIFIED (Wikipedia citing BBC and The Economist) |
| Spencer learned of the sampling in 1996 and was told the three-year limitation period had passed | VERIFIED (Wikipedia) |
| Coleman died in 2006, homeless and destitute | VERIFIED (Wikipedia; The Winstons page gives 5 February 2006, aged 61) |
| 2015: a GoFundMe set up by British DJs Martyn Webster and Steve Theobald raised about £18,000 ($26,000) for Spencer | VERIFIED (Wikipedia citing BBC News, 11 November 2015) |
| Spencer died in December 2020 | VERIFIED (Wikipedia; The Winstons page gives 27 December 2020, aged 78) |
| Selected for the US National Recording Registry in 2026 | VERIFIED (Wikipedia, citing the Library of Congress announcement; the announcement itself was not opened) |
| Nate Harrison's "Can I Get An Amen?" (2004), an audio-visual essay of about 18 minutes on the break and on sampling and copyright | VERIFIED that it exists and its subject (search summaries). Its contents were not read: no transcript was found |
| Butler, *Unlocking the Groove* (2006), p. 78, is cited by Wikipedia for the break; Schloss, *Making Beats* (2004), and Veal on dub and remix culture | UNVERIFIED (books not opened) |

The BBC, Economist and Guardian pages could not be opened from this session; their facts
are taken from Wikipedia's citations of them.

---

## 2. The other eight breaks

Read this first: **only "Impeach the President" has a grid supported position by position
by a source.** The other grids combine what sources say in words with general knowledge
of the usual printed transcriptions, and each lists which positions are supported. None
was checked by ear.

### 2.1 "Funky Drummer"

| Item | Finding | Status |
|---|---|---|
| Record | James Brown, "Funky Drummer (Parts 1 & 2)", King Records, recorded 20 November 1969 at King Studios, Cincinnati, released March 1970 | VERIFIED (Wikipedia; Roland; The Current) |
| Drummer | Clyde Stubblefield | VERIFIED |
| The break | Eight bars, about 20 seconds, at 5:34 of the full 9:13 take (first issued on *In the Jungle Groove*, 1986, with a looped "Bonus Beat Reprise") | VERIFIED (The Current; Wikipedia; Hein) |
| Tempo | 99 (Hein, for the reprise), about 100, 101 (a maker's demo, and the figure in `behind-the-beat.md`); one retailer article says about 90 | VERIFIED that each is published; use "about 100" |
| Feel | "Very light swing", playing that "deliberately lays behind the beat in places" (Hein). `behind-the-beat.md` records a measured +18 ms late backbeat | VERIFIED (Hein) |

```
steps=16 bpm=96-101
Closed Hi-Hat (42)    RH | nnnn nnn. nnnn n.nn
Open Hi-Hat (46)      RH | .... ...n .... .n..
Acoustic Snare (38)   LH | .... a..g .g.g a..g
Bass Drum 1 (36)      RF | n.n. ..n. ..n. .n..
offset: Acoustic Snare +18 ms
```

Supported in words: one-handed sixteenth hi-hats; forte backbeats on 2 and 4; soft ghost
notes between them; a kick on beat 1; two open hi-hats, the second falling with the bass
drum on the "e" of beat 4, which is step 14 (Roland, 2022; The Current quoting a lesson
site; MusicRadar). VERIFIED.
Not supported by any text read: the kicks on steps 3, 7 and 11 and the exact ghost steps.
UNVERIFIED.
Disagreement: Roland says the first open hi-hat "stands alone", which conflicts with the
ghost snare on step 8 in the grid above. Roland also calls it a "two-bar breakbeat", while
The Current counts the solo as eight bars; the eight bars vary a one- or two-bar idea.

History. Sampled from 1986 ("South Bronx", "Eric B. Is President", "It's a Demo"), then by
Public Enemy (seven tracks), N.W.A, LL Cool J, Run-DMC and many others; one database
listed 1,572 uses in 2020. Stubblefield had no writing credit and received no sampling
royalties: "I think it's disrespectful not to pay people for what they use" (New York
Times, 2011, via Wikipedia). Told his style used ghost notes, he said "I had no idea what
the ghost note was". He died 18 February 2017. VERIFIED (Wikipedia; The Current; Hein).
Printed transcription to check against: Modern Drummer, transcription by Marc Atkinson
(exists; not opened).

### 2.2 "Think (About It)"

| Item | Finding | Status |
|---|---|---|
| Record | Lyn Collins, "Think (About It)", People Records, June 1972; written and produced by James Brown, backed by the J.B.'s | VERIFIED (Wikipedia) |
| Drummer | John "Jabo" Starks (Wikipedia "Think break", Splice, Attack Magazine). The song's own Wikipedia article words it as an inference | VERIFIED as the usual credit |
| The breaks | Main break with shouts at 1:21 (Bobby Byrd "Yeah!", James Brown "Woo!"); a one-bar break at 1:34; more at 2:02 and 2:15; a tambourine passage at 2:21 | VERIFIED (Attack Magazine; Splice) |
| Tempo | No source read states it | UNVERIFIED |
| Sound | "A raw drumbeat dressed with tambourine"; "plenty of shuffle in the hi-hats"; punchy snares | VERIFIED (Wikipedia; Attack Magazine) |

Grid: **not established.** No source read gives hit positions. The sketch below is a
generic two-handed funk bar with a sixteenth tambourine, built from the traits above; it
is a placeholder, not a transcription. UNVERIFIED.

```
steps=16 bpm=105-115
Tambourine (54)       RH | nnnn nnnn nnnn nnnn
Acoustic Snare (38)   LH | .... a..g .g.. a...
Bass Drum 1 (36)      RF | n.n. .... ..n. ....
```
The tambourine is a second player on the record; the RH label is for the grid only.

History. On *Ultimate Breaks and Beats* volume 16 (dated 1986 in one Wikipedia article and
1987 in another). First known sample of the shout: Cookie Crew, "Females (Get On Up)",
1987. Rob Base & DJ E-Z Rock, "It Takes Two" (1988), is built almost entirely on it.
Jungle: 4Hero "The Scorcher" (1990), 2 Bad Mice "Hold It Down" (1991), Origin Unknown
"Valley of the Shadows", usually played faster so the shout turns high and thin. Counts
of 2,000 to over 3,000 uses are quoted. VERIFIED (Wikipedia; Attack Magazine; Trench).

### 2.3 "Impeach the President"

| Item | Finding | Status |
|---|---|---|
| Record | The Honey Drippers, "Impeach the President", Alaga Records, 1973; written and produced by Roy C (Roy Charles Hammond) | VERIFIED (Wikipedia; Stereogum) |
| Drummer | **Unknown.** The band were high-school students from Jamaica, Queens; Roy C did not recall the drummer's name: "I worked hard with the drummer, because he wasn't as good a drummer as I would have liked to have" | VERIFIED (Stereogum; MusicRadar) |
| Tempo | 95–96 (sample-library listing; a maker's demo) | VERIFIED as published, approximate |

```
steps=16 bpm=94-97
Closed Hi-Hat (42)    RH | n.n. n.nn n... n.n.
Open Hi-Hat (46)      RH | .... .... ..n. ....
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | a... ...n n... ..n.
```

Positions: VERIFIED (1 grid source seen in a search summary, plus 3 that agree in words).
A grid transcription credited to Ethan Hein's rhythm collection gives kick on steps 1, 8,
9 and 15, snare on 5 and 13, closed hi-hat on 1, 3, 5, 7, 8, 9, 13 and 15, and one open
hi-hat on step 11. Mixdown: "a distinctive open hat on the sixth note" (the sixth eighth
note is step 11). MusicRadar: skipping bass drum, open hi-hats, and hi-hats that "follow
the bass drum's syncopation" (the extra hat on step 8). Stereogum: the hi-hat lifts near
the end of the pattern. No ghost notes are mentioned by any source.

History. Marley Marl used it for MC Shan's "The Bridge" (1986); Mark Katz calls him "the
first hip-hop producer to sample and reconfigure a recorded drum break". Audio Two's "Top
Billin'" (1987) reorders its hits into a new beat. Tuff City Records sued Sony and Def Jam
in 1992 over uses of it. Roy C is reported never to have received royalties. VERIFIED
(Wikipedia; Stereogum; Hein).

### 2.4 "Apache"

| Item | Finding | Status |
|---|---|---|
| Record | Incredible Bongo Band, "Apache", album *Bongo Rock*, Pride/MGM, 1973; a cover of Jerry Lordan's tune. Producer Michael Viner, arranger Perry Botkin Jr. | VERIFIED (Wikipedia; Complex) |
| Players | Jim Gordon, drums; King Errisson, bongos and congas (Wikipedia; Matos in Complex). **MusicRadar says it is unclear** whether the drums used were Gordon's (Los Angeles) or Kat Hendrikse's (Vancouver) | VERIFIED that the sources disagree |
| Recorded | Can-Base Studios, Vancouver, 1973 (Wikipedia). Matos says Viner cut it in 1972 | VERIFIED that the dates differ |
| Tempo | No source read states it | UNVERIFIED |
| The break | A percussion intro and a long improvised drum-and-conga break in the middle (Botkin, via Matos) | VERIFIED |

Grid: **not established.** No source read gives hit positions. A source-separation study
from AudioLabs Erlangen splits the break into six parts and groups snare, conga and
bongos together, which shows how tangled the hand drums are with the kit. VERIFIED (page
read).

What a GM kit can render: the kit part (kick, snare, hi-hat) and a simplified hand-drum
layer on Hi Bongo (60), Low Bongo (61), Mute Hi Conga (62), Open Hi Conga (63) and Low
Conga (64). It cannot render the slaps, heel-toe strokes and tone changes of a hand
drummer, or the improvised, non-repeating line. Teach it as "kit groove plus a bongo
ostinato in the style of the break", not as a transcription. The sketch below is such a
placeholder. UNVERIFIED.

```
steps=16 bpm=110-120
Hi Bongo (60)         R/L | n.nn .nn. n.nn .n..
Low Bongo (61)        R/L | .... n... .... n.nn
Closed Hi-Hat (42)    RH  | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH  | .... a... .... a...
Bass Drum 1 (36)      RF  | n... ..n. n... ....
```
The bongos are a second player.

History. Kool Herc played two copies in the Bronx to extend the break (his "Merry-Go-
Round"). Sugarhill Gang, "Apache" (1981); Grandmaster Flash, "Adventures ... on the Wheels
of Steel" (1981); many later uses, and in drum & bass Goldie's "Inner City Life" (1994).
Called "hip-hop's national anthem" (Matos). The 2013 documentary *Sample This* tells the
story. VERIFIED (Complex; Wikipedia).

### 2.5 "Synthetic Substitution"

| Item | Finding | Status |
|---|---|---|
| Record | Melvin Bliss, "Synthetic Substitution", B-side of "Reward", Sunburst, 1973; written and produced by Herb Rooney | VERIFIED (Wikipedia) |
| Drummer | Bernard Purdie (Wikipedia citing HipHopDX, 2010; MusicRadar). One source, one chain of repetition | VERIFIED as the usual credit; the original evidence was not seen |
| The break | The song opens with a two-bar drum break | VERIFIED (Wikipedia; Music Gurus lesson) |
| Tempo | No source read states it | UNVERIFIED |

Grid: **not established.** Traits the sources give: two bars that pivot on beat 1 of the
second bar; eighth-note hi-hats; an opening of the hi-hat ("air") on the third off-beat;
"a kick-heavy workout of bouncing 16th-notes"; three quick kicks after a lone hi-hat hit;
a gritty snare on the backbeat. VERIFIED (MusicRadar; Music Gurus). The sketch below is
built from those traits only. UNVERIFIED.

```
steps=16 bpm=92-98
Bar 1
Closed Hi-Hat (42)    RH | n.n. n.n. n... n.n.
Open Hi-Hat (46)      RH | .... .... ..n. ....
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... ...n .nn. ....
Bar 2
Closed Hi-Hat (42)    RH | n.n. n.n. n... n.n.
Open Hi-Hat (46)      RH | .... .... ..n. ....
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n.nn .... .n.n ....
```

History. First sampled by Ultramagnetic MCs, "Ego Trippin'" (1986); then Public Enemy,
Wu-Tang Clan, The Pharcyde and hundreds more (650 to over 800 in the databases). The
single failed when the label's parent company collapsed. Bliss died in 2010. VERIFIED
(Wikipedia; MusicRadar; Mixdown).

### 2.6 "Cold Sweat"

| Item | Finding | Status |
|---|---|---|
| Record | James Brown, "Cold Sweat (Parts 1 & 2)", King 6110, recorded May 1967 at King Studios, Cincinnati, in one take; released June 1967 | VERIFIED (Wikipedia) |
| Drummer | **Clyde Stubblefield, not Jabo Starks.** Wikipedia ("Cold Sweat", "Clyde Stubblefield"), the New York Times as quoted there, Bonedo, Mixdown and a maker's article all name Stubblefield; no source read names Starks | VERIFIED (5 sources) |
| Tempo | 111 (a published drum chart) and "around 112" (Stanton Moore lesson), both seen in search summaries; a maker's demo uses 120 | VERIFIED as published, approximate |
| The idea | A two-bar pattern: snare on 2 and 4, except that "the four beat hit in the first measure is delayed by one eighth note" | VERIFIED (Wikipedia; Mixdown; Bonedo) |

```
steps=16 bpm=108-114
Bar 1
Closed Hi-Hat (42)    RH | n... n.n. n... n.n.
Open Hi-Hat (46)      RH | ..n. .... ..n. ....
Acoustic Snare (38)   LH | .... a... .... ..a.
Bass Drum 1 (36)      RF | a... .... n.n. ....
Bar 2
Closed Hi-Hat (42)    RH | n... n.n. n... n.n.
Open Hi-Hat (46)      RH | ..n. .... ..n. ....
Acoustic Snare (38)   LH | .g.. n..g .g.. n...
Bass Drum 1 (36)      RF | n.n. .... n.n. ....
```

Supported in words: the delayed snare on step 15 of bar 1; an open hi-hat one eighth long
leading into beats 2 and 4 in both bars, i.e. on the "ands" of 1 and 3 (Bonedo; Percussive
Arts Society); a weighty beat 1, placed slightly late; bar 2 quieter, with no strong
backbeat, and looser live (Bonedo); ghost notes on the snare (PAS). VERIFIED.
Not supported by any text read: every kick after beat 1, and the ghost steps in bar 2.
UNVERIFIED.
Riley points out that the Amen break's bars 3–4 use the same delayed-backbeat effect.

History. Sometimes cited as the first true funk record. Brown calls for a drum solo
("give the drummer some"), which Wikipedia credits with starting the tradition of the
break. Sampled widely, for example Public Enemy, "Prophets of Rage". VERIFIED (Wikipedia;
Mixdown).

### 2.7 "When the Levee Breaks"

| Item | Finding | Status |
|---|---|---|
| Record | Led Zeppelin, untitled fourth album, 1971; after the 1929 song by Kansas Joe McCoy and Memphis Minnie | VERIFIED (Wikipedia; Mixdown) |
| Drummer | John Bonham | VERIFIED |
| The break | The two bars of drums alone that open the track | VERIFIED |
| The sound | Kit in the hall at Headley Grange; two Beyerdynamic M 160 microphones hung above the stairs; Helios compressor/limiters "set aggressively"; a Binson Echorec echo; engineer Andy Johns | VERIFIED (Wikipedia; MusicRadar; Roland) |
| Tempo | About 70–72 | UNVERIFIED (general knowledge; no source read states it). Wikipedia says parts of the track were recorded faster and slowed down |

```
steps=16 bpm=70-72
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | ag.. ...n ..nn ....
```

Supported in words: snare on 2 and 4; straight eighth-note hi-hats, played hard; a kick
on beat 1; a soft kick "right after the very first hit" (Drumeo); the kick "entering a
sixteenth note before beat three", step 8 (a Cambridge University Press chapter, seen in
a search summary). VERIFIED.
Not supported by any text read: the kicks on steps 11 and 12. UNVERIFIED.
Disagreements:
- The soft second kick (step 2). Drumeo teaches it as played. Andy Johns, quoted by
  MusicRadar: "He wasn't playing that. It was the Binson that made him sound like that."
  For a GM rendering, keep it as a `g` note, or leave it out and add a delay.
- Ghost snares after each backbeat. Drumeo adds them (steps 6 and 14, as quiet as
  possible); Ted Shideler tried them and argues the effect on the record is studio
  processing.
- Feel. Roland describes a "deep swing" in the hi-hats; Shideler calls the beat straight.

Teaching point: the pattern is plain; the fame is in the sound (room, compression,
echo). A GM kit plays the pattern only. Use the Room or Power kit and add reverb or a
delay if available.

History. Sampled by the Beastie Boys ("Rhymin & Stealin"), Dr. Dre ("Lyrical Gangbang"),
Eminem ("Kim"), Björk, Massive Attack, Beyoncé ("Don't Hurt Yourself") and others.
VERIFIED (MusicRadar; Roland; Wikipedia).

### 2.8 "Be My Baby"

| Item | Finding | Status |
|---|---|---|
| Record | The Ronettes, "Be My Baby", Philles, 1963; produced by Phil Spector, arranged by Jack Nitzsche, engineered by Larry Levine; recorded at Gold Star Studios, Hollywood (29 July 1963 in Wikipedia's summary box) | VERIFIED (Wikipedia) |
| Drummer | Hal Blaine | VERIFIED |
| The beat | Two bars of drums alone open the record; they return alone before the last chorus | VERIFIED (Wikipedia) |
| Tempo | About 130 | UNVERIFIED (general knowledge; no source read states it) |

```
steps=16 bpm=126-132
Acoustic Snare (38)   LH | .... .... .... a...
Hand Clap (39)        RH | .... .... .... a...
Bass Drum 1 (36)      RF | a... ..n. a... ....
```
Optional second-player rows: Castanets (85) or Maracas (70) on every eighth note, and
Tambourine (54) on step 13.

Supported in words: "three beats of a bass drum followed by a snap of snare and
tambourine" (A.V. Club); the snare "striking on the fourth beat of each bar", doubled by
woodblock, tambourine and handclaps (Wikipedia); Blaine's own "Bum-ba-bum-BOOM!".
VERIFIED. The middle kick on the "and" of 2 (step 7) is the standard reading of
"bum-ba-bum" and was not stated position by position in any text read. UNVERIFIED.
Disagreement on how it came about: Blaine said it "was an accident", that he was meant to
play the snare on 2 and 4 "but I dropped a stick"; Spector's biographer Mick Brown says
Nitzsche suggested the beat. VERIFIED that both accounts exist (Wikipedia).

History. Among the most imitated openings in pop: The Jesus and Mary Chain ("Just Like
Honey"), Billy Joel ("Say Goodbye to Hollywood"), Bat for Lashes and many more; the
A.V. Club lists 15 and a Grammy.com article 30. Brian Wilson described playing the intro
over and over. VERIFIED (Wikipedia; A.V. Club). No source read reports a legal claim over
the beat itself.

---

## 3. The recording and the pattern: what sources say about the law

This section reports what official publications and commentators say. It is not legal
advice, it is about United States law unless stated, and it does not settle whether any
particular use is permitted.

1. **Two separate works.** The US Copyright Office: "Sound recordings and musical
   compositions are considered two separate works for copyright purposes." It defines a
   musical composition as "music (melody, rhythm, and/or harmony expressed in a system of
   musical notation)" with any words, authored by composers and songwriters, and a sound
   recording as the "fixation of a series of sounds (e.g., a particular performance)",
   authored by performers, producers and engineers. VERIFIED (Circular 56A, revised
   March 2021, read).
2. **The right in a recording covers the recorded sounds.** 17 U.S.C. § 114(b): the
   rights of the owner of a sound recording "do not extend to the making or duplication of
   another sound recording that consists entirely of an independent fixation of other
   sounds, even though such sounds imitate or simulate those in the copyrighted sound
   recording." VERIFIED (statute text read at Cornell's Legal Information Institute).
   This is the statutory basis for the common statement that re-playing or re-programming
   a part does not touch the recording right. It says nothing about the composition.
3. **Sampling cases are about the recording.** *Bridgeport Music v. Dimension Films* (6th
   Cir. 2005) held that even a two-second sample of a recording infringed: "Get a license
   or do not sample." *VMG Salsoul v. Ciccone* (9th Cir. 2016) disagreed and applied the
   usual "de minimis" rule to recordings, so the two circuits differ. *Grand Upright v.
   Warner Bros.* (1991) is the earlier case usually credited with ending uncleared
   sampling. VERIFIED (Wikipedia on *Bridgeport*; search summaries for the others).
4. **Is a drum pattern itself protected as composition?** No source read states a flat
   rule either way.
   - The Copyright Office's Compendium lists "common property" material that is not
     original authorship (scales, arpeggios, standard chord progressions), says "short
     musical phrases are not copyrightable", and defines rhythm as "the linear succession
     of durational sounds and silences". It does not list drum patterns. VERIFIED
     (Compendium, Third Edition, chapter 800, sections 802.3(B) and 802.5, read).
   - Commentators describe rhythm as one of the "building blocks of music", while noting
     that "a compilation of uncopyrightable components may obtain a copyright if there is
     creative selection and arrangement" (Loyola University Chicago law blog, 2023).
     VERIFIED (page read). A university copyright page says music made only of percussion
     can be protected while generic genre beats are used freely. VERIFIED (search summary).
   - The question is live. In the "Fish Market" litigation the owners of a 1989 reggae
     instrumental claim the rhythm behind reggaeton against more than 150 defendants; a
     February 2026 article describes a US court as still "preparing to rule". VERIFIED
     (Bangor University / The Conversation, read). The outcome was not found.
   - For the Amen break, Wikipedia reports that Spencer owned the copyright in "Amen,
     Brother", including the break. VERIFIED that it is reported; the basis was not
     examined.
5. **Recordings made before 15 February 1972** (the Amen break, "Cold Sweat", "Funky
   Drummer", "Be My Baby", "When the Levee Breaks") were outside US federal copyright when
   made; state law applied, and the 2018 Music Modernization Act added federal remedies
   for unauthorized use. VERIFIED (Compendium section 803.5(D), read). This concerns the
   recordings, which these lessons do not use.
6. **Credit and money are a separate matter from law.** Coleman, Stubblefield and the
   unnamed Honey Drippers drummer were paid as performers, held no writing credit and
   received nothing from sampling. VERIFIED (sections 1 and 2).

**Wording that stays inside what the sources support.**
- Say: "a programmed version of the pattern, as described in published transcriptions,
  played with General MIDI drum sounds; it contains no audio from the record."
- Name the record, year and drummer every time. Credit is the point the players
  themselves raised.
- Do not say the patterns are "free to use", "public domain" or "not copyrightable"; the
  sources do not establish that.
- Do not call a grid "the" transcription where section 2 marks it as not established.
- Where the tempo is uncertain, say "about".

---

## 4. Open questions for the owner

1. Which breaks go ahead?
   A. Amen and "Impeach the President" now (the two with supported grids); the rest after
   an ear check.
   B. All nine, with the unsupported grids shown as "in the style of".
   C. Amen only.
2. Who checks the grids marked UNVERIFIED or "not established" against the records?
   A. The owner by ear, on a legitimately owned copy, correcting these notes.
   B. Buy the printed transcriptions (Modern Drummer, Hal Leonard, Alfred) and compare.
   C. Leave those breaks out.
3. `styles.md` section 10 says "Do not copy a named break".
   A. Reword it to "generic grooves avoid named breaks; named breaks are taught, with
   credit, in their own lesson".
   B. Leave it and accept the contradiction.

---

## 5. Reading list

Opened and read in this session:
- Wikipedia, "Amen break": https://en.wikipedia.org/wiki/Amen_break
- Wikipedia, "The Winstons": https://en.wikipedia.org/wiki/The_Winstons
- Elephant Drums, Amen break notation and tab:
  https://www.elephantdrums.co.uk/blog/guides-and-resources/amen-break-drum-groove/
- Ethan Hein, "Building the Amen break", 2023:
  https://ethanhein.substack.com/p/building-the-amen-break
- Pete Riley (Rhythm), "Learn to play 'The Amen Break' drum beat", MusicRadar, 2019:
  https://musicradar.com/news/learn-to-play-the-amen-break-drum-beat
- Computer Music, "How to program an Amen-style break", MusicRadar, 2016:
  https://musicradar.com/tuition/tech/how-to-program-an-amen-style-break-637374
- Computer Music, "How to make old-skool jungle-style breaks", MusicRadar, 2011:
  https://www.musicradar.com/tuition/tech/how-to-make-old-skool-jungle-style-breaks-464788
- Future Music, "How to program a jungle-inspired breakbeat loop", MusicRadar, 2021:
  https://www.musicradar.com/how-to/how-to-program-a-jungle-inspired-breakbeat-loop
- PedagoNet, Amen break tutorial (tempo figures):
  https://www.pedagonet.com/quickies/tutorial.htm
- James Keith, "The Building Blocks Of Jungle", Trench, 2018:
  https://trenchtrenchtrench.com/features/the-building-blocks-of-jungle-10-samples-that-sculpted-the-sound
- Stuart Williams, "10 of the greatest drum breaks of all time", MusicRadar, 2022:
  https://www.musicradar.com/news/the-10-greatest-drum-breaks-of-all-time-and-where-to-find-them
- Mixdown, "Breakbeat: 12 of the greatest of all time", 2024:
  https://mixdownmag.com.au/?p=65275
- Arthur Kody, "The 10 best drum breaks of all time", Native Instruments blog, 2024 (demo
  tempos only): https://www.native-instruments.com/blogs/blog/best-drum-breaks
- Wikipedia, "Funky Drummer": https://en.wikipedia.org/wiki/Funky_Drummer
- Dana Parker, "Behind the Beat: 'Funky Drummer'", Roland, 2022:
  https://articles.roland.com/behind-the-beat-funky-drummer-by-james-brown/
- Ethan Hein, "The natural history of the Funky Drummer break":
  https://ethanhein.substack.com/p/the-natural-history-of-the-funky-drummer-break
- Lou Papineau, "Pride and pain: The story of the Funky Drummer", The Current, 2020:
  https://www.thecurrent.org/feature/2020/02/11/pride-and-pain-the-story-of-the-funky-drummer
- Wikipedia, "Clyde Stubblefield": https://en.wikipedia.org/wiki/Clyde_Stubblefield
- Wikipedia, "Think (About It)" and "Think break":
  https://en.wikipedia.org/wiki/Think_(About_It), https://en.wikipedia.org/wiki/Think_break
- Attack Magazine, "The 2nd Most Sampled Track In History", 2021:
  https://www.attackmagazine.com/?p=101068
- Ken Herman, "Lyn Collins' 'Think (About It)'", Splice, 2019:
  https://splice.com/blog/one-shots-lyn-collins/
- Wikipedia, "Impeach the President": https://en.wikipedia.org/wiki/Impeach_the_President
- Nate Patrin, "Breaks With Tradition: 'Impeach The President'", Stereogum, 2018:
  https://stereogum.com/2012848/impeach-the-president-samples/columns/breaks-with-tradition
- Ethan Hein, "Impeach The President": https://ethanhein.substack.com/2010/impeach-the-president
- Wikipedia, "Apache (instrumental)" and "Incredible Bongo Band":
  https://en.wikipedia.org/wiki/Apache_(instrumental),
  https://en.wikipedia.org/wiki/Incredible_Bongo_Band
- Michaelangelo Matos, "A History of the 'Apache' Breakbeat", Complex, 2012:
  https://www.complex.com/music/a/michaelangelo-matos/a-history-of-the-apache-breakbeat
- AudioLabs Erlangen, drum separation study, "Apache" page:
  https://www.audiolabs-erlangen.com/resources/MIR/2016-IEEE-TASLP-DrumSeparation/BongoBand
- Wikipedia, "Synthetic Substitution": https://en.wikipedia.org/wiki/Synthetic_Substitution
- Music Gurus, Max Sedgley lesson on "Synthetic Substitution" (description only):
  https://www.musicgurus.com/fr/courses/iconic-drum-breaks-vol-1/lessons/learn-drums-melvin-bliss-synthetic-substitution
- Wikipedia, "Cold Sweat": https://en.wikipedia.org/wiki/Cold_Sweat
- Bonedo, "James Brown 'Cold Sweat'" drum workshop (German), 2015:
  https://www.bonedo.de/artikel/drum-cover-james-brown-cold-sweat
- Michael Bahan, "Groove of the Month: 'Cold Sweat'", Percussive Arts Society, 2022:
  https://pas.org/?p=29431
- Wikipedia, "When the Levee Breaks": https://en.wikipedia.org/wiki/When_the_Levee_Breaks
- Clementine Moss, "Behind the Beat: 'When the Levee Breaks'", Roland, 2022:
  https://articles.roland.com/behind-the-beat-when-the-levee-breaks-by-led-zeppelin/
- Randy Cooke, "How To Play 'When The Levee Breaks'", Drumeo: https://drumeo.com/beat/?p=7621
- Ted Shideler, "Beat Analysis: Bonzo's Monster Groove", 2022:
  https://tedshideler.com/2022/11/02/beat-analysis-bonzos-monster-groove-on-when-the-levee-breaks/
- Stuart Williams, "The best John Bonham beats and fills", MusicRadar, 2021:
  https://www.musicradar.com/news/john-bonham-beats-and-fills-every-drummer-should-know-how-to-play
- Wikipedia, "Be My Baby" and "Hal Blaine": https://en.wikipedia.org/wiki/Be_My_Baby,
  https://en.wikipedia.org/wiki/Hal_Blaine
- The A.V. Club, "Kick kick kick snare, repeat", 2013:
  https://www.avclub.com/kick-kick-kick-snare-repeat-15-songs-that-borrow-the-1798240471
- US Copyright Office, Circular 56A, "Copyright Registration of Musical Compositions and
  Sound Recordings": https://www.copyright.gov/circs/circ56a.pdf
- US Copyright Office, Compendium of Practices, Third Edition, chapter 800:
  https://www.copyright.gov/comp3/chap800/ch800-performing-arts.pdf
- 17 U.S.C. § 114, Legal Information Institute: https://www.law.cornell.edu/uscode/text/17/114
- Wikipedia, "Bridgeport Music, Inc. v. Dimension Films":
  https://en.wikipedia.org/wiki/Bridgeport_Music,_Inc._v._Dimension_Films
- Elizabeth Schrieber, "Is a Rhythm Copyrightable?", Loyola University Chicago, 2023:
  https://blogs.luc.edu/ipbytes/is-a-rhythm-copyrightable-bad-bunnys-unique-defense-to-copyright-infringement/
- Anna Monnereau, "Can a rhythm be owned?", Bangor University / The Conversation, 2026:
  https://www.bangor.ac.uk/news/2026-02-20-can-a-rhythm-be-owned-what-a-reggaeton-lawsuit-reveals-about-how-copyright

Cited by the pages above but not opened (blocked, paywalled, image-only or out of search
allowance). UNVERIFIED as read:
- Ellen Otzen, "Six seconds that shaped 1,500 songs", BBC News Magazine, 29 March 2015:
  https://www.bbc.co.uk/news/magazine-32087287
- BBC News, "Amen Break musician finally gets paid", 11 November 2015:
  https://www.bbc.com/news/entertainment-arts-34785551
- The Economist, "Seven seconds of fire", 17 December 2011:
  https://www.economist.com/christmas-specials/2011/12/17/seven-seconds-of-fire
- NPR, interview with Richard Spencer, 7 August 2017:
  https://www.npr.org/2017/08/07/542087087/funk-band-behind-amen-break-drum-riff-receives-long-overdue-notoriety
- Nate Harrison, "Can I Get An Amen?", 2004 (audio-visual essay; no working official link
  was found in this session).
- Ben Sisario, "Living Legend Tries to Make a Living", New York Times, 2011:
  https://www.nytimes.com/2011/03/30/arts/music/clyde-stubblefield-a-drummer-aims-for-royalties.html
- Modern Drummer, "James Brown: The Funky Drummer", transcription by Marc Atkinson:
  https://www.moderndrummer.com/article/james-brown-the-funky-drummer-clyde-stubblefield-transcription-by-marc-atkinson/
- Reverb, "10 old school funk grooves every drummer should know" ("Cold Sweat" and "Funky
  Drummer" notation): https://reverb.com/news/10-old-school-funk-grooves-every-drummer-should-know
- Chris Read, "A Brief History of 'The Think Break'", WhoSampled, 2017:
  https://www.whosampled.com/news/2017/08/29/a-brief-history-of-the-think-break-the-funk-classic-sampled-2000-times/
- The Guardian, "How we made the Ronettes' Be My Baby", 2015:
  https://www.theguardian.com/culture/2015/nov/17/how-we-made-the-ronettes-be-my-baby-ronnie-spector-phil
- NPR, "Under the thunder that opens Led Zeppelin's 'When the Levee Breaks'", 2021:
  https://www.npr.org/2021/11/09/1052880800/under-the-thunder-that-opens-led-zeppelins-when-the-levee-breaks
- Hockman and Davies, "Computational strategies for breakbeat classification and
  resequencing in hardcore, jungle and drum & bass", DAFx 2015 (record page only):
  https://www.open-access.bcu.ac.uk/3270
- *VMG Salsoul v. Ciccone*, 9th Cir. 2016; *Newton v. Diamond*, 9th Cir. 2004 (opinion):
  https://cdn.ca9.uscourts.gov/datastore/opinions/2004/11/09/0255983.pdf

Books, not opened. UNVERIFIED:
- Mark J. Butler, *Unlocking the Groove* (Indiana University Press, 2006); p. 78 is cited
  by Wikipedia for the Amen break.
- Joseph G. Schloss, *Making Beats: The Art of Sample-Based Hip-Hop* (Wesleyan, 2004).
- Michael E. Veal, *Dub: Soundscapes and Shattered Songs in Jamaican Reggae* (Wesleyan,
  2007).
- Mark Katz, *Groove Music: The Art and Culture of the Hip-Hop DJ* (Oxford, 2012).
- Kembrew McLeod and Peter DiCola, *Creative License: The Law and Culture of Digital
  Sampling* (Duke, 2011).
- Mick Brown, *Tearing Down the Wall of Sound* (2007), pp. 146–147, on "Be My Baby".
- Hal Leonard / Hudson Music, *The Breakbeat Bible* (Mike Adamo), for printed break
  transcriptions.
