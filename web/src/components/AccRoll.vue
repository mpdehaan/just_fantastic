<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// "Two bars of it": accompaniment.draw_roll in SVG, in the PDF's own units
// (points), so it scales like the page. A lane per hand and key, the hands'
// bands and names, dotted subdivisions, the counting and words to say, the chord
// marks, the meter and the swell curve. Notes light up while they sound.
import { computed, useId } from 'vue'
import { isNoteLit, playCell } from '../audio/engine'
import { chordDegree } from '../accChord'
import { darkTextOn, degreeColor, noteName, theme } from '../theme'
import {
  BAR_LINE, COUNT_WORDS, GRID, HAND_BAND, HAND_INK, HAND_NAME, SWELL, noteId, spellOf, tint, type AccStyle,
} from './AccData'

const props = withDefaults(defineProps<{ style: AccStyle; owner: string; detail?: boolean; width?: number; laneMax?: number }>(),
  { detail: true, width: 706, laneMax: 22 })

const BARS = 2
const glowId = `noteglow-${useId()}`
const s = computed(() => props.style)
const lanes = computed(() => s.value.lanes)
const labelW = computed(() => (props.detail ? 64 : 0))
const swellH = computed(() => (props.detail && s.value.swell.length ? 26 : 0))
const topH = computed(() => (props.detail ? 16 : 2) + swellH.value)
const underH = computed(() => (props.detail ? 30 : 2))
const laneH = computed(() => (props.detail ? props.laneMax : Math.min(9, 64 / lanes.value.length)))
const x0 = computed(() => labelW.value)
const x1 = computed(() => props.width)
const total = computed(() => s.value.length)
const beatW = computed(() => (x1.value - x0.value) / total.value)
const rollTop = computed(() => topH.value)
const rollBottom = computed(() => rollTop.value + laneH.value * lanes.value.length)
const height = computed(() => rollBottom.value + underH.value)
const spell = computed(() => spellOf(s.value))

const bx = (beat: number) => x0.value + beat * beatW.value
const ly = (i: number) => rollTop.value + i * laneH.value
const laneIndex = (hand: string, p: number) => lanes.value.findIndex(([h, q]) => h === hand && q === p)

const groups = computed(() => {
  const out: { hand: string; first: number; last: number }[] = []
  lanes.value.forEach(([hand], i) => {
    const g = out[out.length - 1]
    if (g && g.hand === hand) g.last = i + 1
    else out.push({ hand, first: i, last: i + 1 })
  })
  return out
})

const notes = computed(() => {
  const out: { id: string; x: number; y: number; w: number; p: number; hit: number }[] = []
  s.value.hits.forEach((h, i) => {
    for (const p of h.pitches) {
      out.push({ id: noteId(i, p), x: bx(h.start) + 0.8, y: ly(laneIndex(h.hand, p)) + 1, w: h.length * beatW.value - 1.6, p, hit: i })
    }
  })
  return out
})
// clicking a note plays it; clicking a chord name plays the notes struck at that beat
const secondsPerBeat = computed(() => 60 / (s.value.bpm || 90))
function clickNote(n: { id: string; p: number }, i: number) {
  if (!props.detail) return  // the small rolls on the contents cards open their style instead
  const hit = s.value.hits[i]
  playCell(props.owner, [n.p], [n.id], 'chords', (hit?.length ?? 1) * secondsPerBeat.value)
}
function clickMark(beat: number) {
  if (!props.detail) return
  const hits = s.value.hits.map((h, i) => ({ h, i })).filter(({ h }) => Math.abs(h.start - beat) < 1e-6)
  const pitches = hits.flatMap(({ h }) => h.pitches)
  const ids = hits.flatMap(({ h, i }) => h.pitches.map((p) => noteId(i, p)))
  if (pitches.length) playCell(props.owner, pitches, ids, 'chords', 1.2)
}
const radius = computed(() => Math.min(3, laneH.value / 3))
const noteSize = computed(() => Math.min(laneH.value - 6, 9))

const subLines = computed(() => {
  const out: number[] = []
  if (!props.detail) return out
  for (let b = 0; b < total.value; b++) for (let k = 1; k < s.value.split; k++) out.push(b + k / s.value.split)
  return out
})
const beatLines = computed(() => Array.from({ length: total.value + 1 }, (_, b) => b))
const counts = computed(() => {
  const out: { x: number; text: string; beat: boolean }[] = []
  for (let b = 0; b < total.value; b++) {
    out.push({ x: bx(b) + 3, text: String((b % s.value.beats) + 1), beat: true })
    COUNT_WORDS[s.value.split].slice(1).forEach((w, k) => {
      out.push({ x: bx(b + (k + 1) / s.value.split) + (s.value.split < 4 ? 3 : 1.5), text: w, beat: false })
    })
  }
  return out
})

const swellBase = computed(() => rollTop.value - 18)
const swellPeak = computed(() => swellH.value - 6)
const swellArea = computed(() => {
  const sw = s.value.swell
  if (!sw.length) return ''
  const pts = [[bx(sw[0][0]), swellBase.value], ...sw.map(([b, l]) => [bx(b), swellBase.value - l * swellPeak.value]),
    [bx(sw[sw.length - 1][0]), swellBase.value]]
  return pts.map(([x, y]) => `${x},${y}`).join(' ')
})
const swellLine = computed(() => s.value.swell.map(([b, l]) => `${bx(b)},${swellBase.value - l * swellPeak.value}`).join(' '))
const meterText = computed(() => s.value.meter + (s.value.swing ? ', swing the eighths: long-short' : ''))
</script>

<template>
  <svg class="roll" :viewBox="`0 0 ${width} ${height}`" role="img" :aria-label="`${style.name}: two bars`">
    <defs><linearGradient :id="glowId" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.1" /><stop offset="0.6" stop-color="#ffffff" stop-opacity="0.45" />
      <stop offset="1" stop-color="#fffbe8" stop-opacity="0.9" /></linearGradient></defs>
    <!-- hand bands and lane labels -->
    <g v-for="([hand, p], i) in lanes" :key="`lane${i}`">
      <rect :x="x0" :y="ly(i)" :width="x1 - x0" :height="laneH" :fill="HAND_BAND[hand]" />
      <template v-if="detail">
        <text :x="x0 - 14" :y="ly(i) + laneH / 2 + 3" text-anchor="end" :font-size="8"
          :font-weight="p % 12 === 0 ? 700 : 400" :fill="p % 12 === 0 ? theme.ink : theme.muted">{{ noteName(p, true, spell) }}</text>
        <text :x="x0 - 4" :y="ly(i) + laneH / 2 + 2.6" text-anchor="end" font-size="7.5" font-weight="700"
          :fill="degreeColor(chordDegree(p))">{{ chordDegree(p) ?? '' }}</text>
      </template>
    </g>
    <line v-for="i in lanes.length + 1" :key="`h${i}`" :x1="x0" :x2="x1" :y1="rollTop + (i - 1) * laneH" :y2="rollTop + (i - 1) * laneH"
      :stroke="GRID" stroke-width="0.4" />
    <!-- the hands' names down the left, and the lines between them -->
    <template v-if="detail">
      <g v-for="g in groups" :key="`g${g.hand}`">
        <line :x1="6" :x2="6" :y1="ly(g.first) + 2" :y2="ly(g.last) - 2" :stroke="HAND_INK[g.hand]" stroke-width="1.4" />
        <text :transform="`translate(2.5 ${(ly(g.first) + ly(g.last)) / 2}) rotate(-90)`" text-anchor="middle" font-size="7"
          font-weight="700" :fill="HAND_INK[g.hand]">{{ g.last - g.first > 1 ? HAND_NAME[g.hand].toUpperCase() : (g.hand === 'P' ? 'PED' : g.hand + 'H') }}</text>
      </g>
    </template>
    <line v-for="g in groups.slice(1)" :key="`sep${g.hand}`" :x1="x0" :x2="x1" :y1="ly(g.first)" :y2="ly(g.first)"
      :stroke="theme.ink" stroke-width="1" />
    <!-- beats and bars -->
    <line v-for="b in subLines" :key="`d${b}`" :x1="bx(b)" :x2="bx(b)" :y1="rollTop" :y2="rollBottom" :stroke="GRID"
      stroke-width="0.3" stroke-dasharray="1 2" />
    <line v-for="b in beatLines" :key="`b${b}`" :x1="bx(b)" :x2="bx(b)" :y1="rollTop" :y2="rollBottom"
      :stroke="b % style.beats === 0 ? BAR_LINE : GRID" :stroke-width="b % style.beats === 0 ? 1 : 0.5" />
    <!-- notes -->
    <g v-for="n in notes" :key="n.id" :class="{ lit: isNoteLit(owner, n.id) }" class="note" @pointerdown.prevent="clickNote(n, n.hit)">
      <rect :x="n.x" :y="n.y" :width="Math.max(n.w, 1.5)" :height="laneH - 2" :rx="radius" :fill="degreeColor(chordDegree(n.p))" />
      <rect v-if="isNoteLit(owner, n.id)" class="glow" :x="n.x" :y="n.y" :width="Math.max(n.w, 1.5)" :height="laneH - 2" :rx="radius"
        :fill="`url(#${glowId})`" />
      <text v-if="detail && n.w > 12" :x="n.x + 3.5" :y="n.y + (laneH - 2) / 2 + noteSize * 0.35" :font-size="noteSize"
        font-weight="700" :fill="darkTextOn(chordDegree(n.p)) ? theme.ink : '#fff'">{{ noteName(n.p, false, spell) }}</text>
    </g>
    <template v-if="detail">
      <!-- over the grid: bars, chords, meter, swell -->
      <text v-for="bar in BARS" :key="`bar${bar}`" :x="bx((bar - 1) * style.beats) + 2" :y="rollTop - 4" font-size="7"
        :fill="theme.muted">bar {{ bar }}</text>
      <text v-for="([beat, name], i) in style.chordMarks" :key="`c${i}`" :x="bx(beat) + (beat % style.beats === 0 ? 34 : 3)"
        :y="rollTop - 4" font-size="10" font-weight="700" :fill="theme.ink" class="mark" @pointerdown.prevent="clickMark(beat)">{{ name }}</text>
      <text :x="x1" :y="rollTop - 4" text-anchor="end" font-size="7.5" :fill="theme.muted">{{ meterText }}</text>
      <template v-if="style.swell.length">
        <text :x="x0 - 4" :y="swellBase - 2" text-anchor="end" font-size="7" :fill="SWELL">{{ style.swellLabel }}</text>
        <line :x1="x0" :x2="x1" :y1="swellBase" :y2="swellBase" :stroke="GRID" stroke-width="0.4" />
        <polygon :points="swellArea" :fill="tint(SWELL, 0.75)" />
        <polyline :points="swellLine" fill="none" :stroke="SWELL" stroke-width="1.2" />
      </template>
      <!-- under it: counting and words to say -->
      <text :x="x0 - 4" :y="rollBottom + 11" text-anchor="end" font-size="7" :fill="theme.muted">count</text>
      <text v-for="(c, i) in counts" :key="`n${i}`" :x="c.x" :y="rollBottom + 11" :font-size="c.beat ? 8 : 7.5"
        :font-weight="c.beat ? 700 : 400" :fill="c.beat ? theme.ink : theme.muted">{{ c.text }}</text>
      <template v-if="style.say.length">
        <text :x="x0 - 4" :y="rollBottom + 24" text-anchor="end" font-size="7" :fill="theme.muted">say</text>
        <text v-for="([beat, word], i) in style.say" :key="`s${i}`" :x="bx(beat) + 3" :y="rollBottom + 24" font-size="8.5"
          font-weight="700" font-style="italic" :fill="HAND_INK.R">{{ word }}</text>
      </template>
    </template>
  </svg>
</template>

<style scoped>
.roll { width: 100%; display: block; font-family: Helvetica, Arial, sans-serif; overflow: visible; }
.note rect { transition: filter 60ms; }
.note.lit rect, .chord.lit rect { filter: brightness(1.25) saturate(1.2) drop-shadow(0 0 4px #ffe9a8) drop-shadow(0 0 12px #ffb320); }
.note .glow, .chord .glow { filter: none; pointer-events: none; animation: light-up 70ms ease-out; }
@keyframes light-up { from { opacity: 0.2 } to { opacity: 1 } }
.note, .mark { cursor: pointer; }
</style>
