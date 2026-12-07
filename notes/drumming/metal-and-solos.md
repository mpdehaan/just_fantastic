# Drumming: metal variations and drum solos (research notes)

Research notes for the "Drumming" section, continuing `styles.md` (section 9, Metal) and
`fills-and-sections.md` (section 1.7, Solos and breaks). Part 1 has 19 metal grids, Part 2
covers how solos are built, the forms, the rudiments, and 6 baseline solo grids.
Researched 2026-12-07.

## How to read these notes

**What the grids are.** Every grid is a generic teaching pattern put together for these
notes from the common practice the sources describe. None is a transcription of a
recording, and no recording was consulted to write one.

**Status marks** (the same meaning as in the two earlier notes).

- **VERIFIED** = a source that says this was opened and read during this research. Web
  pages were read through a summarising fetch tool, so check the paragraph itself before
  quoting a wording or a number. Two PDFs (the PAS rudiment sheet and a Modern Drummer
  reprint) were read as extracted text.
- **VERIFIED (search summary)** = the source came back in a search with a summary that
  supports the claim, but the page itself was not opened (or would not open).
- **VERIFIED (secondary)** = read on Wikipedia, which cites a book or article that was
  not opened.
- **UNVERIFIED** = common teaching practice or general knowledge, written down without a
  source being read this time. Reasonable defaults, not established facts.

All tempo ranges, velocity choices and the hand and foot speed limits are **design choices
made for these notes** unless a row says otherwise.

**Grid format.** As in `styles.md`:

```
steps=16 bpm=100-140
Piece name (GM note)   LIMB | pattern
```

- `steps=16`: sixteenth notes, beats on steps 1, 5, 9, 13. `steps=12`: triplet eighths,
  beats on steps 1, 4, 7, 10.
- `.` rest, `g` ghost (25–45), `n` normal (70–95), `a` accent (105–127). Spaces separate
  beats.
- Limbs: `RH`, `LH`, `RF`, `LF`. `R/L` = hands alternate, right on odd steps and left on
  even steps. `RF/LF` = feet alternate the same way (double pedal). Where the feet or hands
  alternate in some other order, the piece is written on two rows, one per limb.
- All 16-step grids here are straight (swing 50%). Triplet feels use the 12-step grid, so
  no swing setting is needed.

**Two additions for these notes.**

- **Repeat row.** A row labelled `× repeat` under a piece gives the per-cell repeat: `2`,
  `3` or `4` splits that step into that many equal hits, `.` leaves it as one hit. On an
  `R/L` or `RF/LF` row a repeated cell alternates starting with the right (R L, or R L R L);
  on a one-limb row that limb plays every hit.
- **Several bars.** A solo grid has `bar 1`, `bar 2` … lines inside one block; the bars
  are played in order, once.

**GM pieces used.** All from the table in `styles.md`: 36 Bass Drum 1, 38 Acoustic Snare,
41 Low Floor Tom, 42 Closed Hi-Hat, 44 Pedal Hi-Hat, 49 Crash Cymbal 1, 50 High Tom,
51 Ride Cymbal 1, 52 Chinese Cymbal.

**Limb check.** Every grid was checked by a script with the rules of `styles.md`: no limb
plays two pieces on one step, no hand faster than about 9.5 strokes a second and no foot
faster than 7 a second at the top of the tempo range, and no Open Hi-Hat with a Pedal
Hi-Hat on one step. Results are in the last section. The foot limit of 7 a second is a
cautious teaching limit, not the limit of a metal specialist; see the blast-beat tempo
notes.

---

# Part 1: Metal variations

Kit: Power. Double pedal or two bass drums, both on Bass Drum 1 (36), or alternate notes
35 and 36 so the two feet differ slightly (as in `styles.md`). Kicks are level in velocity;
hands are loud; there are no ghost notes in these grooves.

## 1. Claims and sources

| # | Claim | Status | Source |
|---|-------|--------|--------|
| M1 | The gallop is an eighth note followed by two sixteenths, played on rhythm guitar, bass or drums; guitarists play it as palm-muted power chords, making an ostinato. Variations are the triplet gallop and the reverse gallop. | VERIFIED (secondary) | [Wikipedia, "Heavy metal gallop"](https://en.wikipedia.org/wiki/Heavy_metal_gallop), citing Stolz 2017, Stang and Purse 2014, Revill 2017 |
| M2 | On drums the gallop "often uses a double kick pedal". | UNVERIFIED | Same article, but that sentence has no citation there |
| M3 | Precursors of the gallop are found in British hard rock of about 1970–1973; the figure runs through British heavy metal of 1976–1983 and American thrash of 1983–1987, and "by 1988 had become a heavy metal trope". | VERIFIED (secondary) | Same article (Popoff 2011, 2018; Stolz 2017; Pillsbury 2013) |
| M4 | The reverse gallop is two sixteenths followed by an eighth, counted "1 e &". Associated with mid-1980s thrash. | VERIFIED (search summary) for the definition; VERIFIED (secondary) for the name | Guitar World, ["Gallop guitar"](https://www.guitarworld.com/lessons/techniques/gallop-guitar); Wikipedia as M1, citing Revill 2017 |
| M5 | A triplet (shuffle) gallop on the kick is "triplets on the kick but skipping the middle one so it sounds like a gallop". | VERIFIED | Drumeo, ["The 5 most iconic double bass grooves"](https://www.drumeo.com/beat/the-5-most-iconic-double-bass-grooves/) |
| M6 | A blast beat is a repeated sixteenth-note figure at a very fast tempo, divided among bass drum, snare and a cymbal. It came from hardcore punk and grindcore of the early to mid 1980s; the name is credited to a British grindcore drummer who joined his band in 1985. | VERIFIED, with caution | [Wikipedia, "Blast beat"](https://en.wikipedia.org/wiki/Blast_beat) (flagged since 2008 for possible original research) |
| M7 | **Traditional blast:** a single-stroke roll alternating between snare and kick, the cymbal hand in unison with the kick. | VERIFIED | Wikipedia as M6 (quoting *Drum!* magazine); Garza 2021, para. 18 and note 18 ("traditional blast beats are just one type of blast beat") |
| M8 | **Hammer blast:** kick and snare in unison on straight eighth notes; the other hand can drop to quarter notes; the kick is one foot or two alternating ("economy"). Its drawback is limited volume. | VERIFIED, with caution (Wikipedia); VERIFIED (search summary) for the volume point | Wikipedia as M6; Drumeo lesson pages in the search |
| M9 | **Bomb blast:** eighth notes on the snare over sixteenth-note kicks, most drummers leading with the snare; "a hammer blast with your feet doing 16th notes underneath". | VERIFIED, with caution | Wikipedia as M6; Drumeo (search summary) |
| M10 | The three blast types are tied to late-1980s grindcore and early-1990s death metal bands (traditional), New York death metal (hammer) and Florida death metal (bomb). | VERIFIED for the band attributions; the scene labels are this note's summary, UNVERIFIED | Drumeo, Brandon Toews, ["A Drummer's Guide to Metal"](https://www.drumeo.com/beat/?p=7217) |
| M11 | A modern blast is usually sixteenth notes "from 180 bpm to potentially as high as 280 bpm"; "an upper limit of 250 bpm is more common"; below 180 it is not usually called a blast. | VERIFIED, with caution | Wikipedia as M6 |
| M12 | One reference book gives blast-beat tempos up to "quarter note = 350". | VERIFIED (secondary) | [Wikipedia, "Heavy metal drumming"](https://en.wikipedia.org/wiki/Heavy_metal_drumming), citing Berry and Gianni 2003, p. 85. It conflicts with M11 unless the book counts the beat differently: UNVERIFIED which |
| M13 | Quarter note = 220 is at the fast extreme of what listeners hear as a beat (a bar lasts about 1.09 s). | VERIFIED | Garza 2021, para. 8 |
| M14 | The alternation of kick and snare sets the "time feel". In **half time** the snare is on beat 3; in **quarter time** kick and snare alternate bar by bar. | VERIFIED | Jose M. Garza Jr., ["Transcending Time (Feels): Riff Types, Timekeeping Cymbals, and Time Feels in Contemporary Metal Music"](https://www.mtosmt.org/issues/mto.21.27.1/mto.21.27.1.garza.html), *Music Theory Online* 27.1 (2021), paras. 5–14 |
| M15 | "Breakdowns feature slow time feels, low-register notes in the guitar and bass, crash or China cymbals." Breakdown riffs take their rhythm from the kick only. A cymbal once per beat is the usual choice in half time, and the China suits it because it cuts through; closed hi-hat is avoided. | VERIFIED | Garza 2021, paras. 12, 17, 20 and note 22 |
| M16 | Drummers usually play at least one timekeeping cymbal hit for each kick or snare hit; a cymbal on every subdivision appears mainly at the extreme (blast) end. | VERIFIED | Garza 2021, paras. 26–28 |
| M17 | Breakdown beats pair "a basic hand pattern played together with a more intricate, syncopated bass drum pattern", in half time or quarter time. | VERIFIED | Drumeo, Toews, as M10 |
| M18 | Three consecutive sixteenths on the bass drums are footed RLR or LRL; two groups of three and two groups of five fill sixteen sixteenths; three-note stickings include RLL, LRR, RRL, LLR. | VERIFIED (search summary) | Modern Drummer: Rondinelli and Lauren (February 2023); Mike Johnston, ["Hidden Rhythms, part 2: Odd Groupings"](https://www.moderndrummer.com/article/march-2016-rock-n-jazz-clinic-hidden-rhythms-part-2-odd-groupings/) (March 2016); Aaron Edgar, ["Threes and Fives"](https://www.moderndrummer.com/article/february-2017-threes-fives-fills-odd-groupings/) (February 2017). All paywalled |
| M19 | A three-note kick pattern under an ordinary rock beat in the hands gives "a cool polyrhythmic sound". | VERIFIED | Drumeo, as M5 |
| M20 | Sixteenth-note triplets on the feet under a simple rock groove are a standard double-bass sound, "a nice contrast" to sixteenth- and thirty-second-note double bass. | VERIFIED | Drumeo, as M5; Bobby Rondinelli, ["The Encyclopedia of Double Bass Drumming: 16th Note Triplets"](https://www.moderndrummer.com/article/the-encyclopedia-of-double-bass-drumming-16th-note-triplets/), Modern Drummer, April 2024 (introduction only; paywalled) |
| M21 | The d-beat is the beat of a British hardcore punk style of the early 1980s and of the Swedish scene that followed; the name dates from 1988. The article's tab puts the snare on every off-beat eighth and the kick on steps 1, 4, 6, 9, 12, 14 of sixteen. | VERIFIED, with caution | [Wikipedia, "D-beat"](https://en.wikipedia.org/wiki/D-beat) (the drum-beat section is flagged for possible original research) |
| M22 | Purists say the d-beat has no hi-hat and never a double kick; the ordinary punk beat keeps the hi-hat and often doubles a kick. The punk beat is defined by "an offset kick drum"; its origins are "muddy at best". | VERIFIED | Hayden Merrick, ["The history of the punk beat in 10 songs"](https://www.pastemagazine.com/music/punk/the-history-of-the-punk-beat-in-10-songs), Paste (2026) |
| M23 | The skank beat is a sped-up 2/4 rock or polka beat, early on called the "thrash" beat: kick and snare alternate and the cymbal hand plays with both. It is the slower relative of the traditional blast. | VERIFIED, with caution | Wikipedia as M6 |
| M24 | Two basic punk beats: "kick, snare, kick-kick, snare", and one with kicks on the "and" of 2 and the "and" of 3. A fast eighth-note hi-hat above 200 tires the arm if played from the wrist alone. | VERIFIED | Drumeo, Dave Atkinson, ["5 Punk Drumming Tips for Beginners"](https://www.drumeo.com/beat/?p=32438) |
| M25 | Sources disagree on whether "skank beat" and "polka beat" are two names for one beat or the skank is a faster, heavier variant. | VERIFIED (search summary) | Lesson pages and a blog in the search; no authoritative source found |
| M26 | Hand-to-foot combinations (fills that alternate hands and feet, in any subdivision, moved around the kit) are the usual metal fill. | VERIFIED | Drumeo, Toews, as M10 |

## 2. The gallop

One gallop cell is `n.nn`: an eighth, then two sixteenths that lead into the next beat.
The guitar riff plays the same rhythm, so the drummer's choice is **which limb carries
it** (the three placements below are common practice, UNVERIFIED as a classification):

1. **On the kick, both feet** (double pedal): the riff and the kick are one sound. The
   modern default, and what `styles.md` groove 9B shows.
2. **In the hands**, on hi-hat or ride, over a plain kick: the kit stays light and the
   guitars carry the weight. Works with one bass drum.
3. **On one foot**, at slower tempos, leaving out the kicks that would land on the snare.

### Early-1980s British heavy metal

The gallop is most closely tied to the British heavy metal of roughly 1979–1984: fast,
bass-led songs in which bass guitar and rhythm guitars gallop together while the drums
drive the eighth notes. VERIFIED (secondary) for the period (M3). How the drummers of that
period placed it, mostly in the hands and on a single bass drum, with the kick marking the
beat (placement 2), is **UNVERIFIED**: the one article found on the subject (Invisible
Oranges, "A Matter of Life and Drums") would not open, and its search summary only says
that the earlier drummer of the best-known band had a swing-based feel and the later one a
very fast gallop in the mid-1980s.

**Drummers, separately.** No source that was opened ties a named drummer to the gallop, so
none is named as fact. What the sources do support:

- Band level: Wikipedia's cited list attributes "a classic … gallop" to Iron Maiden songs
  of 1981 and 1982 (Popoff 2018; Chlasciak 2018) and lists Judas Priest songs of 1978
  (Stang and Purse 2014). VERIFIED (secondary).
- Clive Burr (Iron Maiden until 1982) and Nicko McBrain (from 1982): named as that band's
  drummers; Burr is listed among influential metal drummers by Drumeo (M10). Their link to
  the gallop itself is UNVERIFIED (search summary only).

### M-1. Gallop on the kick, double pedal
Tempo 130–180. Same kick as `styles.md` 9B, here under a ride.

```
steps=16 bpm=130-180
Ride Cymbal 1 (51)    RH    | a.n. a.n. a.n. a.n.
Acoustic Snare (38)   LH    | .... a... .... a...
Bass Drum 1 (36)      RF/LF | n.nn n.nn n.nn n.nn
```
Right foot plays the eighths (steps 1, 3), left foot the one extra sixteenth (step 4).
Many players foot it R, L, R instead; the sound is the same.

### M-2. Gallop in the hands, plain kick
Tempo 100–140. One bass drum.

```
steps=16 bpm=100-140
Closed Hi-Hat (42)    RH | a.nn a.nn a.nn a.nn
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... n.n. n... n.n.
```
Above about 140 the right hand cannot keep the two sixteenths; drummers then play plain
eighths in the hand and leave the gallop to the guitars.

### M-3. Gallop on one foot
Tempo 80–105. The kick rests where the snare falls.

```
steps=16 bpm=80-105
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n.nn ..nn n.nn ..nn
```

### M-4. Triplet gallop (shuffle double kick)
Tempo 120–200, triplet grid.

```
steps=12 bpm=120-200
Ride Cymbal 1 (51)    RH    | a.. a.. a.. a..
Acoustic Snare (38)   LH    | ... a.. ... a..
Bass Drum 1 (36)      RF/LF | n.n n.n n.n n.n
```

### M-5. Reverse gallop
Tempo 130–180. Two sixteenths, then an eighth: `nnn.`.

```
steps=16 bpm=130-180
Chinese Cymbal (52)   RH    | a... a... a... a...
Acoustic Snare (38)   LH    | .... a... .... a...
Bass Drum 1 (36)      RF/LF | nnn. nnn. nnn. nnn.
```
The gallop leans into the next beat; the reverse gallop starts on the beat and stops, so
it sounds more clipped. Riff and kick must agree on which one is being played.

## 3. Blast beats

Count them in sixteenths with the kick-and-snare pair as the unit. All three use the same
tempo range on paper; what differs is which limb has to move fastest.

**Realistic tempo limits.**

- Named range: 180–250, sometimes to 280 (M11, VERIFIED with caution).
- Under these notes' limits (hand 9.5 a second, foot 7 a second): traditional and hammer
  blasts with **one** foot stop at about 210; with two feet alternating they reach 250,
  where each hand plays 8.3 strokes a second. The bomb blast stops at about 210 because
  each foot plays eighths under running sixteenths.
- Above 250 is specialist territory (a one-handed "freehand" or "gravity" roll on the
  snare, VERIFIED as a named technique in Wikipedia and Garza note 33). Not for a
  beginner's grid.
- At these speeds real players lose volume; blast snares are not accents. Program them at
  `n`, and expect a sampled kit to sound more even than a player.

### M-6. Traditional blast
Tempo 180–250. Kick and cymbal together, snare in between.

```
steps=16 bpm=180-250
Ride Cymbal 1 (51)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .n.n .n.n .n.n .n.n
Bass Drum 1 (36)      RF | n... n... n... n...
Bass Drum 1 (36)      LF | ..n. ..n. ..n. ..n.
```
With one foot (all kicks `RF`), keep it to 180–210.

### M-7. Hammer blast
Tempo 180–250. Kick and snare together on every eighth; the cymbal drops to quarters.

```
steps=16 bpm=180-250
Chinese Cymbal (52)   RH | a... a... a... a...
Acoustic Snare (38)   LH | n.n. n.n. n.n. n.n.
Bass Drum 1 (36)      RF | n... n... n... n...
Bass Drum 1 (36)      LF | ..n. ..n. ..n. ..n.
```

### M-8. Bomb blast
Tempo 180–210. Hammer blast in the hands, running sixteenths in the feet.

```
steps=16 bpm=180-210
Ride Cymbal 1 (51)    RH    | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH    | n.n. n.n. n.n. n.n.
Bass Drum 1 (36)      RF/LF | nnnn nnnn nnnn nnnn
```

## 4. The half-time breakdown

Same tempo, half the snare rate: the snare moves to beat 3, the China marks the quarter
notes, and the kick **copies the rhythm of the guitar riff** note for note (M14, M15, M17).
Write the riff's rhythm first, then put a kick on every riff note that is not the snare.

### M-9. Half-time breakdown
Tempo 90–140.

```
steps=16 bpm=90-140
Chinese Cymbal (52)   RH    | a... a... a... a...
Acoustic Snare (38)   LH    | .... .... a... ....
Bass Drum 1 (36)      RF/LF | n.nn ..n. ..nn .n..
```
The kick row here stands for a made-up riff. In a real song, replace it with the riff's
own rhythm; leave the rests alone, because the silence between the chugs is the effect.
For quarter time, spread one kick-and-snare pair over two bars (snare on beat 1 of every
second bar).

## 5. Threes across 4/4, and other patterns that go around the bar

Sixteen is not a multiple of three, so a three-step cell drifts against the beat. Either
let it drift until it comes home (three bars for a cell of three), or cut it so that it
restarts each bar (3+3+3+3+4). The hands keep ordinary time so the listener hears the
drift (M18, M19).

### M-10. Threes in the kick, restarting each bar (3+3+3+3+4)
Tempo 120–170.

```
steps=16 bpm=120-170
Closed Hi-Hat (42)    RH    | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH    | .... a... .... a...
Bass Drum 1 (36)      RF/LF | nn.n n.nn .nn. nnnn
```

### M-11. Threes in the kick, running across three bars
Tempo 120–170. The cell `nn.` repeats 16 times in 48 steps and lands on step 1 again in
bar 4.

```
steps=16 bpm=120-170
bar 1
Chinese Cymbal (52)   RH    | a... a... a... a...
Acoustic Snare (38)   LH    | .... .... a... ....
Bass Drum 1 (36)      RF/LF | nn.n n.nn .nn. nn.n
bar 2
Chinese Cymbal (52)   RH    | a... a... a... a...
Acoustic Snare (38)   LH    | .... .... a... ....
Bass Drum 1 (36)      RF/LF | n.nn .nn. nn.n n.nn
bar 3
Chinese Cymbal (52)   RH    | a... a... a... a...
Acoustic Snare (38)   LH    | .... .... a... ....
Bass Drum 1 (36)      RF/LF | .nn. nn.n n.nn .nn.
```

### M-12. Dotted-eighth cymbal over running kicks (3+3+3+3+4)
Tempo 140–190. The cymbal goes around the bar; kick and snare stay square.

```
steps=16 bpm=140-190
Chinese Cymbal (52)   RH    | a..a ..a. .a.. a...
Acoustic Snare (38)   LH    | .... a... .... a...
Bass Drum 1 (36)      RF/LF | nnnn nnnn nnnn nnnn
```

### M-13. Fives and threes (5+5+3+3)
Tempo 120–170. Two fives and two threes fill the bar (M18). The crash marks each group.

```
steps=16 bpm=120-170
Crash Cymbal 1 (49)   RH    | a... .a.. ..a. .a..
Acoustic Snare (38)   LH    | .... .... a... ....
Bass Drum 1 (36)      RF/LF | nnnn nnnn .nnn nnnn
```
Other groupings that fit one bar: 3+3+2 twice (the same cell as the Latin fill in
`styles.md` section 5), 5+5+6, 7+9. UNVERIFIED as a list; simple arithmetic.

## 6. Sixteenth-triplet double kick

Six kicks to the beat. On this grid that is the **12-step bar with ×2 on every kick
cell** (the 16-step bar cannot hold it: ×3 on a sixteenth gives twelve to the beat). The
hands can only play what the triplet grid offers, quarter notes or triplet eighths, so the
common "straight eighths on the hat over triplet kicks" cannot be written; use quarter
notes.

### M-14. Sixteenth-triplet double kick
Tempo 90–140.

```
steps=12 bpm=90-140
Chinese Cymbal (52)   RH    | a.. a.. a.. a..
Acoustic Snare (38)   LH    | ... a.. ... a..
Bass Drum 1 (36)      RF/LF | nnn nnn nnn nnn
  × repeat                  | 222 222 222 222
```
Used in short bursts more often than for whole sections (M20): keep ×2 on one or two
beats before a snare and leave plain triplets or rests elsewhere. UNVERIFIED as a rule.

## 7. The d-beat

Tempo 150–200 (UNVERIFIED). One foot, no hi-hat in the strict form: the cymbal hand plays
a crash or the floor tom along with the kick (M21, M22).

### M-15. D-beat

```
steps=16 bpm=150-200
Crash Cymbal 1 (49)   RH | a..n .n.. a..n .n..
Acoustic Snare (38)   LH | ..a. ..a. ..a. ..a.
Bass Drum 1 (36)      RF | n..n .n.. n..n .n..
```
The snare is on every off-beat eighth, as in the skank beat; what makes it a d-beat is the
kick's "one, (two) and-a" push against it. The looser form keeps eighth notes on the
hi-hat (`n.n.` on every beat) instead of the crash.

## 8. Thrash skank and punk polka beat

Both are "kick, snare, kick, snare" with the cymbal hand keeping time. The sources do not
agree on a firm line between them (M23, M25). The working distinction used here
(UNVERIFIED, common usage):

| | Punk polka beat (two-beat) | Thrash skank |
|---|---|---|
| Written as | kick on 1 and 3, snare on 2 and 4, at 160–220 | kick on every beat, snare on every off-beat eighth, at 160–220 |
| Kick-and-snare rate | half the skank's at the same tempo marking | twice the polka's |
| Cymbal hand | eighths on the hi-hat | with both kick and snare (`styles.md` 9C), or only with the kick at high tempo |
| Kick | one foot, often with an extra kick before beat 3 | one foot, or doubled with a second pedal |
| Feel | bouncy, backbeat-led | relentless, on top of the beat |

### M-16. Punk polka beat
Tempo 160–220.

```
steps=16 bpm=160-220
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... .... n... ....
```

### M-17. Punk beat with the extra kick ("kick, snare, kick-kick, snare")
Tempo 160–210 (M24). The two kicks an eighth apart set the limit for one foot.

```
steps=16 bpm=160-210
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... ..n. n... ....
```

### M-18. Thrash skank, cymbal with the kick
Tempo 160–220. For the version with the cymbal on every eighth see `styles.md` 9C.

```
steps=16 bpm=160-220
Ride Cymbal 1 (51)    RH | a... a... a... a...
Acoustic Snare (38)   LH | ..a. ..a. ..a. ..a.
Bass Drum 1 (36)      RF | n... n... n... n...
```

### M-19. Skank with a pickup kick
Tempo 150–190. The usual step up from the skank when a second pedal is available
(UNVERIFIED).

```
steps=16 bpm=150-190
Ride Cymbal 1 (51)    RH    | a... a... a... a...
Acoustic Snare (38)   LH    | ..a. ..a. ..a. ..a.
Bass Drum 1 (36)      RF/LF | n..n n..n n..n n..n
```

## 9. Metal at a glance

| Grid | Tempo | Hands | Feet |
|---|---|---|---|
| M-1 gallop on the kick | 130–180 | RH ride, LH snare | both |
| M-2 gallop in the hands | 100–140 | RH hat (gallop), LH snare | right |
| M-3 gallop on one foot | 80–105 | RH hat, LH snare | right |
| M-4 triplet gallop | 120–200 | RH ride, LH snare | both |
| M-5 reverse gallop | 130–180 | RH China, LH snare | both |
| M-6 traditional blast | 180–250 (one foot: 180–210) | RH ride, LH snare | both, alternating |
| M-7 hammer blast | 180–250 (one foot: 180–210) | RH China, LH snare | both, alternating |
| M-8 bomb blast | 180–210 | RH ride, LH snare | both |
| M-9 half-time breakdown | 90–140 | RH China, LH snare | both |
| M-10 to M-13 groupings | 120–190 | RH cymbal, LH snare | both |
| M-14 sixteenth-triplet kick | 90–140 | RH China, LH snare | both |
| M-15 d-beat | 150–200 | RH crash, LH snare | right |
| M-16, M-17 punk beats | 160–220 (M-17: 160–210) | RH hat, LH snare | right |
| M-18 skank | 160–220 | RH ride, LH snare | right |
| M-19 skank with pickup kick | 150–190 | RH ride, LH snare | both |

---

# Part 2: Drum solos

## 10. Claims and sources

| # | Claim | Status | Source |
|---|-------|--------|--------|
| S1 | A drum solo may be set or improvised and of any length. Rock solos are usually unaccompanied and free of the song's tempo and structure; jazz solos usually keep the tempo and form of the tune. | VERIFIED, with caution | [Wikipedia, "Drum solo"](https://en.wikipedia.org/wiki/Drum_solo) (flagged as needing citations) |
| S2 | Jazz drummers "trade fours": alternating four-bar solos with the band. Eights, twelves, twos, single bars and whole choruses are traded too. | VERIFIED, with caution | Wikipedia as S1 |
| S3 | Trading fours is "one of the basic skills required for playing jazz". Four bars of 4/4 hold sixteen beats; five three-beat figures fill fifteen, and the spare beat can go between any two of them. | VERIFIED (introduction only; paywalled) | Joel Rothman, ["Odd Groupings in Four-Bar Phrases"](https://www.moderndrummer.com/article/october-2017-odd-groupings-four-bar-phrases/), Modern Drummer, October 2017 |
| S4 | Eights suit a very fast tune and twos a slow one. | VERIFIED (search summary) | Lesson page in the search; not opened |
| S5 | Treat the solo as a lead part played **over the form of the tune**, not a string of licks; start by leaving space and add ideas; knowing where you are in the tune is what makes phrases fit. | VERIFIED | Dave Stark, ["The Art of the Drum Solo: Playing 'Lead' Drums"](https://pas.org/?p=29464), Percussive Arts Society blog, February 2020 |
| S6 | A solo needs structure and motivic development: place a one-bar motif at chosen points in the form and play toward them; repeat a short motif rather than remember a long one; vary it by moving it to other drums; leave space on purpose. | VERIFIED | Diego Maldonado, ["How to Develop Musical and Organized Jazz Drum Solos"](https://www.learnjazzstandards.com/blog/learning-jazz/drums/develop-musical-organized-jazz-drum-solos/), Learn Jazz Standards, 2017 |
| S7 | "The most memorable drum solos have a beginning, middle, and end." State the hook early and return to it; a call is a simple phrase and the response a variation of it; dynamics and space build tension; a strong finish "gives fellow musicians a clear cue to rejoin". | VERIFIED | Gear4music, ["What Makes a Good Drum Solo?"](https://www.gear4music.com/blog/drum-solo/), December 2025 |
| S8 | "Repetition legitimizes." Work through three volume levels; "the space between notes is just as important as the notes"; start with long notes and shorten them; do not give away the climax early; end by getting softer, by stopping dead, or by returning to the opening idea; a steady backbeat on 2 and 4 under a mid-song solo keeps the song's feel so the band can come back in. | VERIFIED | Brett Clur, ["How to Craft and Execute Memorable Drum Solos"](https://www.drumeo.com/beat/how-to-craft-and-execute-memorable-drum-solos/), Drumeo, 2024 |
| S9 | Soloing over an ostinato (a repeated pattern) has two uses: stylistic (Afro-Cuban left-foot clave with right-foot tumbao) and free soloing over any repeated limb pattern. The article's lineage runs from a 1966 jazz solo piece in waltz time to the multi-pedal players of the 1990s on. | VERIFIED | Jason Gianni, "Ostinato Studies, part 1: The Building Blocks", Modern Drummer, September 2011 ([publisher's reprint PDF](https://www.moderndrummer.com/wp-content/uploads/Gianni_November_2010.pdf)) |
| S10 | Method over a foot ostinato: first a steady stream of sixteenths in the hands with no accents, hands and feet landing together; then add accents (taken from a syncopation reading book); then turn the unaccented notes into double strokes; then move right-hand accents to the floor tom and left-hand accents to the high tom, doubles staying on the snare. | VERIFIED | Gianni, as S9 |
| S11 | The feet must be automatic before the hands can sound musical; single strokes are the starting point. | VERIFIED (search summary) | Mixdown Magazine, drum column on foot ostinatos; not opened |
| S12 | Cues for the return: quieten over the last three or four bars; agree a cue beforehand (a silence, a known cymbal figure); or the band restates the progression. | VERIFIED (search summary) | Retail and lesson pages in the search; no authoritative source found |
| S13 | A drum break is a short passage, often 1 to 4 bars, where the band stops and the drums carry on alone. | VERIFIED | `fills-and-sections.md` claim C46 (Wikipedia, "Break (music)") |
| S14 | Early jazz drummers rarely soloed and their solos sounded like marching cadences; melodic soloing came with the swing-era players. | VERIFIED (secondary) | [Wikipedia, "Jazz drumming"](https://en.wikipedia.org/wiki/Jazz_drumming), citing Brown 1969 and Hutton 1991 |
| S15 | The PAS International Drum Rudiments are 40: the 26 Standard American rudiments plus drum corps, orchestral, European and contemporary rudiments, chosen by a committee chaired by Jay Wanamaker over five years. Sheet copyright 1984. | VERIFIED | Percussive Arts Society, ["Rudiments"](https://pas.org/rudiments/) and the [rudiment sheet PDF](https://pas.org/wp-content/uploads/2024/04/pas-rudiments.pdf) |
| S16 | "All rudiments should be practiced: open (slow) to close (fast) to open (slow) and/or at an even moderate march tempo." | VERIFIED | PAS sheet, as S15 |
| S17 | A single paradiddle is "two alternating single strokes followed by a double stroke" (R L R R, then L R L L); move it around the kit by changing surfaces, between a cymbal and the snare, or between hands and feet. | VERIFIED | Drumeo, ["How to Play a Paradiddle"](https://www.drumeo.com/beat/single-paradiddle/) |
| S18 | Ways to orchestrate a rudiment: keep every stroke on the snare except those on the counts, which move around the kit; move only the right hand between floor tom, snare and small tom while the left stays on the snare; play each block of three, four or six notes on a different drum. | VERIFIED (search summary) | Drumscore lesson index and a teaching blog in the search; not opened |

## 11. How solos are built

Short enough to teach as six rules. Rules 1–5 are VERIFIED in the sources given; rule 6 is
weakly sourced.

1. **Phrases, not licks.** Think in 2-, 4- and 8-bar phrases that follow the song's form
   (S5, S6). A phrase has a start, a shape and an end, and then a gap.
2. **A motif, repeated and varied.** State a short idea (one bar or less) at the start,
   bring it back, and change one thing each time: the drum it is played on, its last note,
   its loudness (S6, S7, S8).
3. **Call and response.** Play a phrase, then answer it: the same rhythm on other drums,
   or the same drums with a new ending (S7). Snare against toms and hands against feet are
   the two easiest pairs (UNVERIFIED).
4. **Dynamics.** Use at least three levels and do not start at the top (S8). On the grid
   that means whole bars of `g` and `n` before any bar of `a`.
5. **Space, then density.** Begin with long notes and rests; shorten the note values as
   the solo goes on; keep the fastest and loudest playing for the end (S5, S7, S8).
6. **The cue back to time.** The band has to know where 1 is (S7, S8, S12). Workable cues,
   from least to most obvious:
   - quieten and thin out over the last bars, then play a familiar set-up fill;
   - return to the opening motif;
   - bring back the pulse in the feet (bass drum on the beats, hi-hat foot on 2 and 4)
     for a bar or two before the fill;
   - a one-bar eighth-note build ending on a crash on 1 (fill F8 or F12 in
     `fills-and-sections.md`);
   - in jazz, simply finish the phrase early and leave beat 4 clear.

   Which of these players actually prefer is UNVERIFIED; no authoritative source was found.

## 12. The forms

| Form | Length | Band | Time and form | Notes |
|---|---|---|---|---|
| **Break** | 1–4 bars | stops | kept strictly | A long fill between sections (S13). The groove may continue with changes; ends with a crash on 1. |
| **Trading fours** (jazz) | 4 bars each way, for one or more choruses | plays 4, rests 4 | kept strictly; the form keeps running under the drums | Also eights (fast tunes), twos (slow), and whole choruses (S2–S4). The hi-hat foot on 2 and 4 through the drum bars is common practice (UNVERIFIED). |
| **Open solo** | free | stops, or leaves the stage | free; tempo and form may be dropped (S1) | Needs the clearest cue back in. Shape it as beginning, middle, end (S7). |
| **Solo over an ostinato** | free, or a set number of bars | may hold the ostinato (a vamp) or stop | feet (or one hand) repeat a pattern; the rest improvises (S9–S11) | The listener never loses the beat, so the hands can be freer. The band can re-enter at any bar line. |

## 13. The rudiments

**The list.** The 40 PAS International Drum Rudiments, names and numbers from the PAS
sheet (S15, VERIFIED). `*` marks the 26 Standard American rudiments. PAS holds the
copyright of the sheet and its notation (1984); the names are listed here for reference
and the notation is not reproduced.

I. Roll rudiments
- A. Single stroke roll rudiments: 1 Single Stroke Roll*, 2 Single Stroke Four, 3 Single
  Stroke Seven.
- B. Multiple bounce roll rudiments: 4 Multiple Bounce Roll, 5 Triple Stroke Roll.
- C. Double stroke open roll rudiments: 6 Double Stroke Open Roll*, 7 Five Stroke Roll*,
  8 Six Stroke Roll, 9 Seven Stroke Roll*, 10 Nine Stroke Roll*, 11 Ten Stroke Roll*,
  12 Eleven Stroke Roll*, 13 Thirteen Stroke Roll*, 14 Fifteen Stroke Roll*, 15 Seventeen
  Stroke Roll.

II. Diddle rudiments: 16 Single Paradiddle*, 17 Double Paradiddle*, 18 Triple Paradiddle,
19 Single Paradiddle-diddle.

III. Flam rudiments: 20 Flam*, 21 Flam Accent*, 22 Flam Tap*, 23 Flamacue*, 24 Flam
Paradiddle*, 25 Single Flammed Mill, 26 Flam Paradiddle-diddle*, 27 Pataflafla, 28 Swiss
Army Triplet, 29 Inverted Flam Tap, 30 Flam Drag.

IV. Drag rudiments: 31 Drag*, 32 Single Drag Tap*, 33 Double Drag Tap*, 34 Lesson 25*,
35 Single Dragadiddle, 36 Drag Paradiddle #1*, 37 Drag Paradiddle #2*, 38 Single
Ratamacue*, 39 Double Ratamacue*, 40 Triple Ratamacue*.

The PAS web page heads family II "Paradiddles" and family I "Rolls"; the sheet says
"Diddle" and "Roll" rudiments.

**Around the kit.** How the four families turn into kit playing. The stickings are
standard (VERIFIED for the paradiddle, S17; the rest UNVERIFIED, general teaching
practice), and the grid advice is this note's.

| Family | Sticking | On the kit | On the grid |
|---|---|---|---|
| **Single strokes** | R L R L | The fastest way round the drums: each hand lands on a new drum in turn. Lead with the right going to the floor tom, so the left is free for the crash (as in `fills-and-sections.md`). Mixed with the feet (R L F F, R L F) they become hand-and-foot combinations (M26). | Plain cells on an `R/L` row. |
| **Doubles** | R R L L | Each hand has time to travel between its two notes' neighbours, so one hand can sit on a tom and the other on the snare. Rolls: a five-stroke roll is two doubles and an accent. | ×2 on a cell with one hand gives a double; two such cells and an `a` give a five-stroke roll. Use `g` or `n` for the doubles. |
| **Paradiddles** | R L R R  L R L L | The accent falls on the first note of each group and swaps hands every group, so the accents can go to two different drums or cymbals while the rest stays on the snare (S10, S18). Also a groove: right hand on the hat or ride, left on the snare. | Two rows per hand; accents `a` on toms, the other notes `n` or `g` on the snare. See S-4. |
| **Flams** | grace note just before the main note, other hand | One hand on each of two drums gives a thick two-pitch hit; all-snare flams thicken backbeats and the last note of a fill. | The grid has no grace note. The nearest thing is both hands on one step on two drums (a "flat flam"); a true flam needs a timing offset the grid does not have (open question 3). |
| **Drags** | two soft grace notes (a double) before the main note | Ghosted pickups into a backbeat. | `g` with ×2 on the step before an `a`, same hand as the double. |

## 14. Six baseline solo grids

All six are generic. Each ends, where the band returns, with the landing from
`fills-and-sections.md`: Crash Cymbal 1 (49) and Bass Drum 1 (36), both `a`, on step 1 of
the next bar.

### S-1. Ostinato solo (4 bars)
Tempo 90–120. Feet repeat one bar throughout (bass drum on the beat, hi-hat foot on the
off-beat); the hands play a call, an answer, the call extended, and a build.

```
steps=16 bpm=90-120
bar 1
Acoustic Snare (38)   R/L | a.nn ..a. .... ....
Bass Drum 1 (36)      RF  | n... n... n... n...
Pedal Hi-Hat (44)     LF  | ..n. ..n. ..n. ..n.
bar 2
High Tom (50)         R/L | a.nn ..a. .... ....
Low Floor Tom (41)    R/L | .... .... a.a. ....
Bass Drum 1 (36)      RF  | n... n... n... n...
Pedal Hi-Hat (44)     LF  | ..n. ..n. ..n. ..n.
bar 3
Acoustic Snare (38)   R/L | a.nn ..a. ..nn ..a.
Bass Drum 1 (36)      RF  | n... n... n... n...
Pedal Hi-Hat (44)     LF  | ..n. ..n. ..n. ..n.
bar 4
Acoustic Snare (38)   R/L | angn angn .... ....
High Tom (50)         R/L | .... .... anna ....
Low Floor Tom (41)    R/L | .... .... .... nnaa
Bass Drum 1 (36)      RF  | n... n... n... n...
Pedal Hi-Hat (44)     LF  | ..n. ..n. ..n. ..n.
```
Limbs: hands alternate, right on odd steps; right foot bass drum; left foot hi-hat.
Velocities: bars 1–3 leave their second half mostly empty; only bar 4 is full.
Listen for: the feet never changing while the hands change; the same rhythm (`a.nn ..a.`)
heard on the snare, then the high tom, then the snare again with a tail; the silence in
bars 1 and 2.

### S-2. Four-bar rock break
Tempo 100–140. The band stops; the drums play the groove, vary it, answer it on the toms,
and build.

```
steps=16 bpm=100-140
bar 1
Closed Hi-Hat (42)    RH  | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH  | .... a... .... a...
Bass Drum 1 (36)      RF  | n..n ..n. n..n ..n.
bar 2
Closed Hi-Hat (42)    RH  | n.n. n.n. n.n. ....
Acoustic Snare (38)   LH  | .... a... .... ....
Acoustic Snare (38)   R/L | .... .... .... a.nn
Bass Drum 1 (36)      RF  | n..n ..n. n..n ....
bar 3
Acoustic Snare (38)   R/L | a.nn .... a.nn ....
High Tom (50)         R/L | .... a.a. .... ....
Low Floor Tom (41)    R/L | .... .... .... a.a.
Bass Drum 1 (36)      RF  | n... ..n. n... ..n.
bar 4
Acoustic Snare (38)   R/L | gnnn nnna .... ....
High Tom (50)         R/L | .... .... nnna ....
Low Floor Tom (41)    R/L | .... .... .... aaaa
Bass Drum 1 (36)      RF  | n... n... n... n...
```
Limbs: bars 1–2 right hand hat, left hand snare; from the pickup in bar 2 the hands
alternate. Velocities: bar 4 rises from `g` to `a`. Listen for: bar 2 being bar 1 with
only its last beat changed; snare (call) and toms (answer) in bar 3; the hi-hat stopping
when both hands are busy; the crash on the next 1.

### S-3. Jazz trading fours (the drummer's four bars)
Tempo 120–180, triplet grid. Before and after these bars the drummer plays time (`styles.md`
groove 6A) for four bars while another player solos. The hi-hat foot stays on 2 and 4.

```
steps=12 bpm=120-180
bar 1
Acoustic Snare (38)   R/L | n.n a.. .nn a..
Bass Drum 1 (36)      RF  | ... ... ... ..n
Pedal Hi-Hat (44)     LF  | ... n.. ... n..
bar 2
High Tom (50)         R/L | n.n ... .nn ...
Low Floor Tom (41)    R/L | ... a.. ... a..
Pedal Hi-Hat (44)     LF  | ... n.. ... n..
bar 3
Acoustic Snare (38)   R/L | ann nan nna nnn
  × repeat                | ... ... ... ..2
Pedal Hi-Hat (44)     LF  | ... n.. ... n..
bar 4
Acoustic Snare (38)   R/L | nna ... a.. ...
Low Floor Tom (41)    R/L | ... nn. ... ...
Bass Drum 1 (36)      RF  | ... ..n ... ...
Pedal Hi-Hat (44)     LF  | ... n.. ... n..
```
Limbs: hands alternate; left foot hi-hat; right foot adds single bass drum notes.
Velocities: bar 3's accents fall every four triplets (4 against 3) while the notes between
stay at `n`; the ×2 at the end of bar 3 is a quick double into bar 4. Listen for: bar 2
answering bar 1's rhythm on the toms; the accents in bar 3 pulling against the hi-hat on 2
and 4; bar 4 ending on beat 3 so that beat 4 is empty and everyone hears where 1 is. Do
not crash on the next 1: go back to the ride.

### S-4. Paradiddle around the kit (2 bars)
Tempo 80–130. Sticking R L R R  L R L L throughout. Bar 1: accents move to the toms, the
rest stays on the snare. Bar 2: every right-hand note on the floor tom, every left-hand
note on the snare.

```
steps=16 bpm=80-130
bar 1
Low Floor Tom (41)    RH  | a... .... a... ....
High Tom (50)         LH  | .... a... .... a...
Acoustic Snare (38)   RH  | ..nn .n.. ..nn .n..
Acoustic Snare (38)   LH  | .n.. ..nn .n.. ..nn
Bass Drum 1 (36)      RF  | n... n... n... n...
bar 2
Low Floor Tom (41)    RH  | a.nn .n.. a.nn .n..
Acoustic Snare (38)   LH  | .n.. a.nn .n.. a.nn
Bass Drum 1 (36)      RF  | n... n... n... n...
```
Limbs: as the sticking; right foot on the beats. Velocities: one accent per group of four;
drop the snare notes in bar 1 to `g` for a sharper contrast. Listen for: a two-note tune
(floor tom, high tom) coming out of a steady stream of sixteenths; in bar 2 the low and
high sounds arriving in the long-short pattern of the sticking instead of strictly
alternating.

### S-5. Double-kick break grouped in threes (2 bars)
Tempo 110–180. Each group of three sixteenths is one hand note and two kicks (right foot,
then left). The hands alternate: right on the floor tom, left on the snare. The groups run
across the bar line and resolve in four snare sixteenths.

```
steps=16 bpm=110-180
bar 1
Low Floor Tom (41)    RH  | a... ..a. .... a...
Acoustic Snare (38)   LH  | ...a .... .a.. ...a
Bass Drum 1 (36)      RF  | .n.. n..n ..n. .n..
Bass Drum 1 (36)      LF  | ..n. .n.. n..n ..n.
bar 2
Low Floor Tom (41)    RH  | ..a. .... a... ....
Acoustic Snare (38)   LH  | .... .a.. ...a ....
Acoustic Snare (38)   R/L | .... .... .... aaaa
Bass Drum 1 (36)      RF  | n..n ..n. .n.. ....
Bass Drum 1 (36)      LF  | .n.. n..n ..n. ....
```
Limbs: all four. Velocities: hand notes `a`, kicks level at `n`. Listen for: the low-high
melody of the hands landing in a different place in each beat (step 1, then 4, 7, 10 …);
the unbroken stream of sixteenths shared between hands and feet; the four snare notes that
square it up before the crash.

### S-6. "Getting back in" cue fill (2 bars)
Tempo 100–140. The last two bars of any solo. Bar 1 brings the pulse back in the feet and
returns to a simple motif; bar 2 is an eighth-note build with both hands together, then
four sixteenths.

```
steps=16 bpm=100-140
bar 1
Acoustic Snare (38)   RH  | a... ..n. a... ..n.
Bass Drum 1 (36)      RF  | n... .... n... ....
Pedal Hi-Hat (44)     LF  | n... n... n... n...
bar 2
Low Floor Tom (41)    RH  | n.n. n.n. a.a. ....
Acoustic Snare (38)   LH  | n.n. n.n. a.a. ....
Acoustic Snare (38)   R/L | .... .... .... aaaa
Bass Drum 1 (36)      RF  | n... n... n... n...
Pedal Hi-Hat (44)     LF  | n... n... n... ....
```
Limbs: bar 1 one hand and both feet; bar 2 both hands in unison, then alternating.
Velocities: ramp bar 2 from about 70 to 125. Listen for: the hi-hat foot stating four
clear beats, which is the count-in; nothing clever in bar 2; the crash and the band on the
next 1.

---

## 15. Limb check results

Method: as in `styles.md`. For each grid every limb's hits were collected in time order
(over all bars for the solos, and around the loop for the one-bar grooves). A grid fails
if one limb has two pieces on one step, if a hand exceeds 9.5 strokes a second or a foot 7
a second at the top tempo, or if Open Hi-Hat and Pedal Hi-Hat share a step.

All 25 grids pass (19 metal grooves, 6 solos).

Fastest limb in each grid at the top of its tempo range (strokes per second):

| Grid | Top tempo | Fastest hand | Fastest foot | Note |
|---|---|---|---|---|
| M-1 gallop on the kick | 180 | 6.0 | 6.0 | Right foot plays the eighths |
| M-2 gallop in the hands | 140 | 9.3 | 4.7 | The right hand's two sixteenths set the limit |
| M-3 gallop on one foot | 105 | 3.5 | 7.0 | The two sixteenths on one foot set the limit |
| M-4 triplet gallop | 200 | 3.3 | 5.0 | |
| M-5 reverse gallop | 180 | 3.0 | 6.0 | |
| M-6 traditional blast | 250 | 8.3 | 4.2 | With one foot the foot plays 8.3 at 250; 7.0 at 210 |
| M-7 hammer blast | 250 | 8.3 | 4.2 | The snare hand; one foot as M-6 |
| M-8 bomb blast | 210 | 7.0 | 7.0 | Each foot plays eighths; this sets the limit |
| M-9 half-time breakdown | 140 | 2.3 | 4.7 | |
| M-10, M-11, M-13 groupings | 170 | 5.7 | 5.7 | |
| M-12 dotted-eighth cymbal | 190 | 4.2 | 6.3 | Same kick as `styles.md` 9A |
| M-14 sixteenth-triplet kick | 140 | 2.3 | 7.0 | Each foot plays triplet eighths |
| M-15 d-beat | 200 | 6.7 | 6.7 | One foot, kicks an eighth apart |
| M-16 punk polka | 220 | 7.3 | 1.8 | Eighth-note hi-hat is the hard part |
| M-17 punk, extra kick | 210 | 7.0 | 7.0 | |
| M-18 skank | 220 | 3.7 | 3.7 | With eighth-note cymbal (`styles.md` 9C) the hand plays 7.3 |
| M-19 skank with pickup kick | 190 | 3.2 | 3.2 | Could go faster; kept near M-18 |
| S-1 ostinato solo | 120 | 4.0 | 2.0 | |
| S-2 rock break | 140 | 4.7 | 4.7 | |
| S-3 trading fours | 180 | 9.0 | 1.5 | The ×2 double at the end of bar 3 sets the limit |
| S-4 paradiddle | 130 | 8.7 | 2.2 | The doubles (two sixteenths, one hand) set the limit |
| S-5 double kick in threes | 180 | 6.0 | 4.0 | Each foot plays once per group |
| S-6 cue fill | 140 | 4.7 | 2.3 | |

Limb for each piece, where it differs from `styles.md`: the Chinese, ride or crash cymbal
is always the right hand and the snare the left in the metal grooves; in M-6, M-7 and S-5
the two feet are written on separate Bass Drum rows because they alternate hit by hit, not
by odd and even step; in the solos, toms and snare are played by both hands alternating
unless a row names one hand.

## 16. Reading list

Scholarly
- Jose M. Garza Jr., "Transcending Time (Feels): Riff Types, Timekeeping Cymbals, and Time
  Feels in Contemporary Metal Music", *Music Theory Online* 27.1 (2021).
  <https://www.mtosmt.org/issues/mto.21.27.1/mto.21.27.1.garza.html>
- Paris, doctoral dissertation on the history of double bass drumming, Arizona State
  University. <https://keep.lib.asu.edu/items/157342> (listed in `styles.md`; not read)
- Matt Brennan, *Kick It: A Social History of the Drum Kit* (Oxford University Press, 2020).
- Bill Bruford, *Uncharted: Creativity and the Expert Drummer* (University of Michigan
  Press, 2018).

Percussive Arts Society
- PAS International Drum Rudiments, page and sheet. <https://pas.org/rudiments/>
- Dave Stark, "The Art of the Drum Solo: Playing 'Lead' Drums" (2020). <https://pas.org/?p=29464>
- "Maintaining Song Form During Drum Solos" (members only; not read). <https://pas.org/?p=19089>

Magazines and teaching sites
- Jason Gianni, "Ostinato Studies, part 1: The Building Blocks", Modern Drummer, September 2011.
- Joel Rothman, "Odd Groupings in Four-Bar Phrases", Modern Drummer, October 2017.
- Bobby Rondinelli, "The Encyclopedia of Double Bass Drumming" series, Modern Drummer,
  2023–2024.
- Brandon Toews, "A Drummer's Guide to Metal", Drumeo. <https://www.drumeo.com/beat/?p=7217>
- Brett Clur, "How to Craft and Execute Memorable Drum Solos", Drumeo.
- Hayden Merrick, "The history of the punk beat in 10 songs", Paste (2026).

Books named by the sources, **not opened; details to be checked before publishing**: Mick
Berry and Jason Gianni, *The Drummer's Bible*; Derek Roddy, *The Evolution of Blast Beats*;
Ted Reed, *Progressive Steps to Syncopation for the Modern Drummer*; Gary Chester, *The New
Breed*; John Riley, *The Art of Bop Drumming*; George Lawrence Stone, *Stick Control*;
Charles Wilcoxon, *The All-American Drummer: 150 Rudimental Solos*; Martin Popoff's
histories of British heavy metal; Nolan Stolz, *Experiencing Black Sabbath* (2017).

## 17. Limits of this research

- Most metal definitions rest on two Wikipedia articles that carry "possible original
  research" flags (Blast beat, D-beat), supported in part by Garza 2021 and Drumeo. No
  method book was opened.
- The Modern Drummer lessons on double bass and odd groupings are paywalled; only their
  introductions or search summaries were seen.
- Nothing reliable was found on how early-1980s British drummers placed the gallop, on the
  line between skank and polka beat, or on how players cue the band back in. Those parts
  are common practice, marked UNVERIFIED.
- Every tempo range is a design choice checked only against the speed limits, except the
  blast range (M11).

## 18. Open questions

1. Should the foot speed limit stay at 7 a second for the metal lessons?
   - A. Keep 7 for every grid, and show the one-foot blast and faster ranges as text only
     (as written here).
   - B. Raise it to about 8.5 for grids marked "advanced", which allows one-foot blasts to
     250 and the bomb blast to 250.
2. The sixteenth-triplet kick needs the 12-step bar with ×2, so straight eighth-note
   cymbals cannot sit above it. How should the lesson handle that?
   - A. Teach it on the 12-step bar with quarter-note cymbals (as written here).
   - B. Add a 24-step bar (six per beat) to the grid.
3. Flams cannot be written on the grid. What should the rudiment lesson do?
   - A. Teach flams as two drums on one step, and say plainly that a true flam needs a
     grace note.
   - B. Add a "flam" marking to a cell (a soft hit a few milliseconds early).
   - C. Leave flams and drags out of the grid lessons.
4. The PAS list of 40 names is given here with credit. For the app:
   - A. Show the names with a credit line and a link to the PAS sheet, and ask PAS before
     reproducing anything more than names.
   - B. Link to PAS only and name just the four families.
5. Should the gallop lesson name drummers at all?
   - A. No: describe it by genre and era only, since no opened source ties a drummer to it.
   - B. Yes, after someone reads the Invisible Oranges article and the Popoff books.
