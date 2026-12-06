<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The song's piano roll, drawn like the learn PDF's (outputs/piano_roll.py):
// rows of four bars, one lane per letter of the scale (the tonic's lane
// tinted), notes in their scale-degree color with their letter, counting under
// each row and the chords below it. Notes and chords light up as they play,
// and a playhead follows along. Clicking a note plays it; clicking a chord
// plays the chord. ``rows`` draws just some rows (a page of the learn packet).
import { computed, useId } from 'vue'
import { isNoteLit, playCell, sounding } from '../audio/engine'
import { darkTextOn, degreeColor, theme } from '../theme'
import type { SongView, ViewChord, ViewNote, ViewRow } from './libraryTypes'

const props = withDefaults(defineProps<{ view: SongView; owner: string; rows?: ViewRow[] | null; playOffset?: number }>(),
  { rows: null, playOffset: 0 })
const shown = computed(() => props.rows ?? props.view.rows)

const W = 1000
const X0 = 50
const TOP = 24
const LANE = 17
const COUNT = 15
const CHORD = 38
const GAP = 4

const rowBeats = computed(() => Math.max(...[...props.view.rows, ...shown.value].map((r) => r.end - r.start), 4))
const beatW = computed(() => (W - X0) / rowBeats.value)
const bx = (row: ViewRow, beat: number) => X0 + (beat - row.start) * beatW.value
const laneCount = (row: ViewRow) => row.hi - row.lo + 1
const rollH = (row: ViewRow) => laneCount(row) * LANE
const height = (row: ViewRow) => TOP + rollH(row) + COUNT + CHORD + GAP
const laneY = (row: ViewRow, lane: number) => TOP + (row.hi - lane) * LANE

function tint(hex: string, amount: number): string {
  const n = parseInt(hex.replace('#', ''), 16)
  const ch = [n >> 16, (n >> 8) & 255, n & 255].map((c) => Math.round(c + (255 - c) * amount))
  return `rgb(${ch.join(',')})`
}

function notesIn(row: ViewRow) {
  return props.view.melody
    .filter((n) => n.start < row.end - 1e-6 && n.start + n.duration > row.start + 1e-6 && n.lane >= row.lo && n.lane <= row.hi)
    .map((n) => {
      const start = Math.max(n.start, row.start)
      const stop = Math.min(n.start + n.duration, row.end)
      const x = bx(row, start) + 0.8
      return { n, x, w: Math.max(bx(row, stop) - x - 1.2, 2), y: laneY(row, n.lane) + 1 }
    })
}

interface Block { start: number; stop: number; label: string; chord: ViewChord; ids: string[]; continued: boolean }
function chordBlocks(row: ViewRow): Block[] {
  const blocks: Block[] = []
  for (const c of props.view.chords) {
    const start = Math.max(c.start, row.start)
    const stop = Math.min(c.start + c.duration, row.end)
    if (stop <= start + 1e-6) continue
    const last = blocks[blocks.length - 1]
    if (last && last.label === c.label && Math.abs(last.stop - start) < 1e-6) {
      last.stop = stop
      last.ids.push(c.id)
    } else blocks.push({ start, stop, label: c.label, chord: c, ids: [c.id], continued: c.start < row.start - 1e-6 })
  }
  return blocks
}

function counts(row: ViewRow) {
  const out: { x: number; text: string; beat: boolean }[] = []
  for (const bar of row.bars) {
    for (let i = 0; i < bar.beats; i++) {
      out.push({ x: bx(row, bar.start + i) + 3, text: String(i + 1), beat: true })
      if (i + 0.5 < bar.beats) out.push({ x: bx(row, bar.start + i + 0.5) + 3, text: '&', beat: false })
    }
  }
  return out
}

function beatLines(row: ViewRow) {
  const out: { x: number; bar: boolean }[] = []
  const starts = row.bars.map((b) => b.start)
  for (let b = row.start; b <= row.end + 1e-6; b += 1) out.push({ x: bx(row, b), bar: starts.some((s) => Math.abs(s - b) < 1e-6) || Math.abs(b - row.end) < 1e-6 })
  return out
}

const sectionsIn = (row: ViewRow) => props.view.sections.filter((s) => s.beat >= row.start - 1e-6 && s.beat < row.end - 1e-6)

// seconds -> beats, through the tempo changes
const playBeat = computed(() => {
  if (sounding.playing !== props.owner) return null
  let left = sounding.progress + props.playOffset
  const tempos = props.view.tempos
  for (let i = 0; i < tempos.length; i++) {
    const next = tempos[i + 1]
    const span = next ? (next.beat - tempos[i].beat) * 60 / tempos[i].bpm : Infinity
    if (left <= span) return tempos[i].beat + left * tempos[i].bpm / 60
    left -= span
  }
  return null
})
const lit = (id: string) => isNoteLit(props.owner, id)
const glowId = `noteglow-${useId()}`
const clickNote = (n: ViewNote) => playCell(props.owner, [n.pitch], [n.id], 'melody', n.dur)
const clickChord = (b: Block) => playCell(props.owner, b.chord.pitches, b.chord.pitches.map(() => b.ids[0]), 'chords',
  Math.min(b.chord.dur, 1.6))
</script>

<template>
  <div class="roll">
    <svg v-for="row in shown" :key="row.start" :viewBox="`0 0 ${W} ${height(row)}`" class="row">
      <defs v-if="row === shown[0]"><linearGradient :id="glowId" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#ffffff" stop-opacity="0.1" /><stop offset="0.6" stop-color="#ffffff" stop-opacity="0.45" />
        <stop offset="1" stop-color="#fffbe8" stop-opacity="0.9" /></linearGradient></defs>
      <!-- lanes: the tonic's tinted, each named by letter and scale degree -->
      <g v-for="l in row.lanes" :key="l.lane">
        <rect v-if="l.degree === 1" :x="X0" :y="laneY(row, l.lane)" :width="W - X0" :height="LANE" fill="#fbf0f0" />
        <text :x="X0 - 17" :y="laneY(row, l.lane) + LANE / 2 + 4" text-anchor="end" font-size="11"
          :font-weight="l.degree === 1 ? 700 : 400" :fill="l.degree === 1 ? theme.ink : theme.muted">{{ l.letter }}</text>
        <text :x="X0 - 5" :y="laneY(row, l.lane) + LANE / 2 + 4" text-anchor="end" font-size="10" font-weight="700"
          :fill="degreeColor(l.degree)">{{ l.degree }}</text>
      </g>
      <!-- beats and bars -->
      <line v-for="(b, i) in beatLines(row)" :key="'b' + i" :x1="b.x" :x2="b.x" :y1="TOP" :y2="TOP + rollH(row)"
        :stroke="b.bar ? '#9a9a9a' : '#e4e4e4'" :stroke-width="b.bar ? 1.1 : 0.6" />
      <text v-for="(bar, i) in row.bars" :key="'n' + i" :x="bx(row, bar.start) + 3" :y="TOP - 6" font-size="10" fill="#6b6b6b">{{ row.barNumber + i }}</text>
      <text v-for="s in sectionsIn(row)" :key="s.name + s.beat" :x="bx(row, s.beat) + 20" :y="TOP - 6" font-size="12" font-weight="700" :fill="theme.ink">{{ s.name }}</text>
      <!-- the melody -->
      <g v-for="{ n, x, w, y } in notesIn(row)" :key="n.id" class="note" :class="{ lit: lit(n.id) }" @pointerdown.prevent="clickNote(n)">
        <rect v-if="n.degree" :x="x" :y="y" :width="w" :height="LANE - 2" rx="3" :fill="degreeColor(n.degree)" />
        <rect v-else :x="x" :y="y" :width="w" :height="LANE - 2" rx="3" :fill="tint(theme.chromatic, 0.5)" stroke="#1a1a1a"
          stroke-width="1" stroke-dasharray="2 1.5" />
        <rect v-if="lit(n.id)" class="glow" :x="x" :y="y" :width="w" :height="LANE - 2" rx="3" :fill="`url(#${glowId})`" />
        <text v-if="w > 13" :x="x + 3.5" :y="y + LANE - 6" font-size="11" font-weight="700"
          :fill="!n.degree || darkTextOn(n.degree) ? theme.ink : '#ffffff'">{{ n.name }}</text>
      </g>
      <!-- counting -->
      <text v-for="(c, i) in counts(row)" :key="'c' + i" :x="c.x" :y="TOP + rollH(row) + 11" font-size="9.5"
        :fill="c.beat ? theme.ink : theme.muted" :font-weight="c.beat ? 700 : 400">{{ c.text }}</text>
      <!-- the chords -->
      <g v-for="(b, i) in chordBlocks(row)" :key="'ch' + i" class="chord" :class="{ lit: b.ids.some(lit) }" @pointerdown.prevent="clickChord(b)">
        <rect :x="bx(row, b.start) + 1" :y="TOP + rollH(row) + COUNT" :width="bx(row, b.stop) - bx(row, b.start) - 2" :height="CHORD - 4"
          rx="4" :fill="tint(degreeColor(b.chord.degree), b.ids.some(lit) ? 0.25 : 0.72)" stroke="#fff" stroke-width="1.5" />
        <text :x="bx(row, b.start) + 6" :y="TOP + rollH(row) + COUNT + 15" font-size="13.5" font-weight="700" :fill="theme.ink">{{ b.continued ? `(${b.label})` : b.label }}</text>
        <text :x="bx(row, b.start) + 6" :y="TOP + rollH(row) + COUNT + 28" font-size="10.5" font-family="Times, 'Times New Roman', serif" :fill="theme.muted">{{ b.chord.roman }}</text>
      </g>
      <!-- where it's playing -->
      <line v-if="playBeat !== null && playBeat >= row.start && playBeat < row.end" :x1="bx(row, playBeat)" :x2="bx(row, playBeat)"
        :y1="TOP - 2" :y2="TOP + rollH(row) + COUNT + CHORD - 4" stroke="#3d63dd" stroke-width="2" />
    </svg>
  </div>
</template>

<style scoped>
.roll { display: flex; flex-direction: column; gap: 10px; }
.row { width: 100%; display: block; overflow: visible; font-family: Helvetica, Arial, sans-serif; }
.note rect, .chord rect { transition: filter 60ms, fill 60ms; }
.note, .chord { cursor: pointer; }
.note.lit rect, .chord.lit rect { filter: brightness(1.25) saturate(1.2) drop-shadow(0 0 4px #ffe9a8) drop-shadow(0 0 12px #ffb320); }
.note .glow, .chord .glow { filter: none; pointer-events: none; animation: light-up 70ms ease-out; }
@keyframes light-up { from { opacity: 0.2 } to { opacity: 1 } }
.note.lit rect { stroke-dasharray: none; }
</style>
