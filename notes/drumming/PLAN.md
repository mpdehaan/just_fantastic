# Drumming: plan and status

## Aim
Teach people who know how drums sound, but have never programmed a kit, to see and
program realistic drums: typical patterns and fills for each style, built on a drum
grid like a DAW's, with General MIDI sounds. It is for learning, not a production
tool: the pages come with ready-made grooves, and nothing a user makes is saved.

## Two top-level sections
**Drumming**: how drums work, in order.
1. The kit: every GM drum sound (click to hear), the kits (Standard, Room, Power,
   Electronic, 808-style, Jazz, Brush), hands and feet, reading the grid.
2. Feel: velocity (ghost, normal, accent), hi-hat dynamics across the bar, swing (in
   drum-machine percentages), ahead, on and behind the beat, humanize (off by
   default), syncopation and groove.
3. First grooves: rock eighths, 16th hats, four on the floor, backbeat, half-time,
   double-time, shuffle.
4. Fills: what a fill is for, lengths, the fills catalog, where fills go.
5. Drums through a song: sections, intros, endings.
6. Drum grid workshop: start blank or from any groove, edit, play, print; not saved.

**Drum Styles**: one sheet per style, each a contents page with cards, then one page
per groove plus the style's typical fill. Sheets: Rock, 60s Pop and Motown, Pop,
Funk, R&B and Soul, Disco/House/Techno, Hip-hop, Reggae and Ska, Latin, Jazz, Blues,
Country, Metal, Breakbeat and Drum & Bass, Afrobeat, Ballads, then
Drum Solos.

## The drum grid (shared by every page)
- Rows are kit pieces, each with a small limb label (RH, LH, RF, LF) colored by limb;
  informational only, with no warnings.
- 16 steps per bar; 12 for shuffle and 12/8; 24 where 16th triplets need it; 3/4 for
  waltzes; bars of other lengths and multi-bar patterns for odd meters, the second
  line and breaks.
- Click to place a hit, click again to cycle ghost, normal, accent; a velocity lane
  for fine adjustment.
- A per-cell repeat (×2, ×3, ×4) for rolls such as trap hi-hats.
- A flam mark: a soft grace note about 20–30 ms before the stroke.
- A choked crash is approximated by cutting the crash off after its step (GM can't
  choke), and the page says so.
- Per-row timing offsets in ms, for laid-back and pushed feels.
- Swing, tempo, kit, mute and solo per row, loop, a sweeping playhead and lit pads.
- A counting row ("1 e & a") under the grid.
- Playability is an internal test only: every ready-made groove must be playable by
  two hands and two feet, at the tempos the sources give. There is no speed cap of
  our own.
- Every groove page has "Build it up" buttons (kick, + snare, + hats, + ghost notes,
  + fill) and "Try this" toggles (e.g. add ghost notes, open the hat on the ands).
- Optional chord backing from the accompaniment styles, to hear drums in context.
- Printing prints the grid as on screen, with a legend.

## Content decisions
- "Drummers known for it" lines name many drummers across eras and styles, only where
  a reliable source backs it; the drummers point to the drumming (a grid sketch of
  their feel), not biography.
- History appears as short notes where they fit (a "where it came from" paragraph on
  each sheet's contents page, notes on groove, kit and feel pages), with optional
  "then and now" grid pairs. There is no separate history chapter.
- **Generic styles only (decision 86, 7 December 2026; replaces the earlier decisions on
  famous beats and Classic Breaks).** The pages teach each style's typical grooves and
  never name or reproduce a copyrighted song or record, so one rule holds across every
  section (Songwriting already uses only public-domain songs). There is no Classic
  Breaks sheet: the breakbeat style is taught with generic breakbeat patterns. The
  research on the breaks stays in notes/ (classic-breaks.md, verify-breaks-2.md) as
  background only.
- Drummer names stay on the pages (decision 88): they are people, not songs, and only
  names on the verify files' safe-to-publish lists appear.
- Latin tempos are shown as charts write them (half the 16th-step rate), with a note.
- Grooves that are unverified as notation (songo, Afrobeat, gospel chops, go-go and
  others listed in the verify files) are included, labelled "simplified: check with
  a teacher or a recording".
- Ahead, on and behind the beat uses the measured offsets (Câmara et al. 2020, 96
  bpm: laid-back snare about +17 ms, pushed about −52 ms against the click; Danielsen
  et al. 2015: laid back about 25–30 ms later than the same drummer's "on"); only the
  snare moves by default, against a fixed reference.
- Drums on song pages (a drums choice beside the accompaniment icon, with fills at
  section changes): undecided; a mockup is shown once the sections are mostly done
  and the owner has tried them.

## Status
- **Part 1 built (Drumming section).** `src/just_fantastic/drums.py` is the grid
  model (shared with Drum Styles); `drumming.py` the 24 pages, their grooves and
  `drumming.pdf`; `server/drums_api.py` the API; `web/src/components/drums/` the
  grid (`DrumGrid.vue`) and pages. The sounds panel has a Drums tab (kit, remembered).
  Tests: `tests/test_drums.py` (playability over every groove and Try this; swing,
  offsets, flams, rolls, chokes, humanize; the API; the PDF).
- **Part 2 (Drum Styles) builds on it:** add a module `src/just_fantastic/drum_<sheet>.py`
  per style sheet that calls `drums.register(drums.groove(id, name, grid_text, ...))`
  with the grids from `styles.md`, `styles-more.md` and `metal-and-solos.md` pasted as
  they are (corrected by the verify files); `drums.load_all()` imports it, the
  playability test covers it, and `DrumGrid.vue` plays it. Give unverified grooves
  `simplified=True`. No Classic Breaks (decision 86).
- Web search ran out during the first verification pass, so a fresh pass re-checks
  the remaining items before Drum Styles is built. Done 7 December 2026:
  verify-grooves-2.md and verify-breaks-2.md (drummers are not researched now; see
  IDEAS.md).
- **Part 2 built (Drum Styles), 7 December 2026:** `drum_styles.py` (the frame) and 17
  sheets in `drum_<sheet>.py` (Rock is the model), 110 pages; a PDF per sheet and
  `drum-styles.pdf`. Left out: baião (verify file says wait for a Brazilian drumset
  method), Afrobeat 11A, and anything naming a record. Latin clave grooves are written
  as two bars of eighths so the bpm reads as charts write it. Try this can't yet change
  a kit, a roll's repeat count or a groove's length, so a few listed toggles were
  dropped.
- Drums on song pages: still undecided (mockup at the end).
