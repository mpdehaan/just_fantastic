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
- 86 (all sections): teach generic styles; no copyrighted song or record is named or
  reproduced. Examples are public-domain pieces (US: published before 1931) or made up.

## Proposed design (to be confirmed once the research is in)

Shared tools:
- **Stage map**: seating charts (orchestra, rock band, horn section, big band, string
  quartet). Click a seat to hear it; seats light up while they play; each part is panned
  to its seat.
- **Multi-part roll**: one lane per instrument, colored by family, with mute, solo and
  Build it up as on the drum grid; each lane shades the instrument's comfortable range,
  its extremes, and notes it cannot play.
- **Range keyboard**: Keyboard.vue with an instrument's range painted on it; written
  against sounding pitch for transposing instruments.

Arrangement (bands):
1. The instruments: stage layouts, and a pitch map of where each instrument sits.
2. Roles: drums, bass, chords, melody, pad, countermelody; Build it up over a library song.
3. Leave room: register overlap, sparse against busy comping, answers in the melody's gaps.
4. Horn section: voicings for trumpet, sax and trombone; unisons and stabs on the drum
   grid's accents.
5. Through the song: an arrangement timeline (sections against instruments), tied to
   Songwriting's song shapes.

Orchestration:
1. The orchestra: seating, families, ranges and registers.
2. Pull the piano apart: melody, bass, inner voices and figuration, colored.
3. Give each layer to an instrument: drag, hear, range warnings, Try this.
4. Piano habits that don't carry over: broken-chord basses, the sustain pedal, wide chords.
5. Doubling, spacing and textures.
6. One tune, five ensembles; a crescendo built by adding instruments.
7. Orchestration workshop: a library song and an ensemble; the accompaniment engine
   writes starting parts; reassign, edit, play, print.

Behind it: an orchestration module (ensembles, ranges, the layer splitter) and a range
test, as drums.py and its playability test; a PDF per section.

## Status
- First research pass done (7 December 2026): five files here, listed in notes/README.md.
  Next: a verify pass on what it left open (see the end of each file).
- Nothing built.
