<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// A melody as a piano roll: a lane per pitch, notes colored by their degree in
// the key, chord names over the bars, bar lines; notes glow while they sound and
// play when clicked. Used for the Songwriting examples and the labs' rows.
import { computed, ref, useId } from 'vue'
import { isNoteLit, playCell } from '../../audio/engine'
import { darkTextOn, theme } from '../../theme'
import { pitchColor, pitchDegree, pitchName } from './swData'

interface RollNote { t: number; d: number; pitch: number; id?: string; label?: string; ring?: boolean; dim?: boolean }
const props = withDefaults(defineProps<{
  notes: RollNote[]; chords?: { t: number; name: string }[]; length: number; beatsPerBar?: number; owner: string
  tonic?: number; mode?: 'major' | 'minor'; laneH?: number; width?: number; names?: boolean; lo?: number; hi?: number
  bpm?: number; inKey?: boolean
}>(), { inKey: false, chords: () => [], beatsPerBar: 4, tonic: 0, mode: 'major', laneH: 9, width: 1000, names: true, bpm: 100 })

const glowId = `swglow-${useId()}`
const lo = computed(() => props.lo ?? Math.min(...props.notes.map((n) => n.pitch), 72) - 1)
const hi = computed(() => props.hi ?? Math.max(...props.notes.map((n) => n.pitch), 60) + 1)
// a lane per pitch; with inKey, only the key's notes (and any other note used) get one
const lanePitches = computed(() => {
  const used = new Set(props.notes.map((n) => n.pitch))
  const out: number[] = []
  for (let p = hi.value; p >= lo.value; p--) {
    if (!props.inKey || used.has(p) || pitchDegree(p, props.tonic, props.mode) !== null) out.push(p)
  }
  return out
})
const lanes = computed(() => Math.max(1, lanePitches.value.length))
const labelW = computed(() => (props.names ? 34 : 0))
const top = computed(() => (props.chords.length ? 16 : 3))
const height = computed(() => top.value + lanes.value * props.laneH + 3)
const bw = computed(() => (props.width - labelW.value) / Math.max(props.length, 1))
const bx = (b: number) => labelW.value + b * bw.value
const ly = (p: number) => {
  const i = lanePitches.value.indexOf(p)
  return top.value + (i < 0 ? hi.value - p : i) * props.laneH
}
const bars = computed(() => {
  const out: number[] = []
  for (let b = 0; b <= props.length + 1e-6; b += props.beatsPerBar) out.push(b)
  return out
})
const beats = computed(() => Array.from({ length: Math.floor(props.length) + 1 }, (_, b) => b))
const chordMarks = computed(() => {
  const out: { x: number; name: string }[] = []
  let last = -100
  for (const c of props.chords) {
    const x = bx(c.t)
    if (x - last > c.name.length * 6.5 + 4) { out.push({ x, name: c.name }); last = x }
  }
  return out
})
const homes = computed(() => {
  const out: number[] = []
  for (let p = lo.value; p <= hi.value; p++) if ((((p - props.tonic) % 12) + 12) % 12 === 0) out.push(p)
  return out
})
// the lane under the mouse, named under the roll's right edge (only the tonic's lanes are labelled)
const hover = ref('')
function onHover(e: MouseEvent) {
  const r = (e.currentTarget as SVGSVGElement).getBoundingClientRect()
  const vy = ((e.clientY - r.top) / r.height) * height.value - top.value
  const vx = ((e.clientX - r.left) / r.width) * props.width
  const i = Math.floor(vy / props.laneH)
  hover.value = vx >= labelW.value && i >= 0 && i < lanePitches.value.length ? pitchName(lanePitches.value[i]) : ''
}
function click(n: RollNote) {
  playCell(props.owner, [n.pitch], n.id ? [n.id] : [], 'melody', n.d * 60 / props.bpm)
}
</script>

<template>
  <div class="swroll-wrap">
  <svg class="swroll" :viewBox="`0 0 ${width} ${height}`" role="img" aria-label="melody" @mousemove="onHover" @mouseleave="hover = ''">
    <defs><linearGradient :id="glowId" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.1" /><stop offset="0.6" stop-color="#ffffff" stop-opacity="0.45" />
      <stop offset="1" stop-color="#fffbe8" stop-opacity="0.9" /></linearGradient></defs>
    <rect :x="labelW" :y="top" :width="width - labelW" :height="lanes * laneH" fill="#fbfbfa" />
    <rect v-for="p in homes" :key="`h${p}`" :x="labelW" :y="ly(p)" :width="width - labelW" :height="laneH" fill="#fbeaea" />
    <template v-if="names">
      <text v-for="p in homes" :key="`n${p}`" :x="labelW - 5" :y="ly(p) + laneH * 0.78" text-anchor="end" font-size="9"
        font-weight="700" :fill="theme.ink">{{ pitchName(p) }}</text>
    </template>
    <line v-for="b in beats" :key="`b${b}`" :x1="bx(b)" :x2="bx(b)" :y1="top" :y2="top + lanes * laneH" stroke="#ececea" stroke-width="0.6" />
    <line v-for="b in bars" :key="`bar${b}`" :x1="bx(b)" :x2="bx(b)" :y1="top" :y2="top + lanes * laneH" stroke="#a8a8a8" stroke-width="1" />
    <text v-for="(m, i) in chordMarks" :key="`c${i}`" :x="m.x + 3" :y="top - 4" font-size="10.5" font-weight="700" :fill="theme.ink">{{ m.name }}</text>
    <g v-for="(n, i) in notes" :key="n.id ?? `x${i}`" class="note" :class="{ lit: n.id && isNoteLit(owner, n.id) }"
      @pointerdown.prevent="click(n)">
      <rect :x="bx(n.t) + 0.6" :y="ly(n.pitch) + 0.6" :width="Math.max(n.d * bw - 1.2, 2)" :height="laneH - 1.2" rx="2.5"
        :fill="pitchColor(n.pitch, tonic, mode)" :stroke="n.ring ? '#1a1a1a' : 'none'" :stroke-width="n.ring ? 1.6 : 0"
        :opacity="n.dim ? 0.35 : 1" />
      <rect v-if="n.id && isNoteLit(owner, n.id)" class="glow" :x="bx(n.t) + 0.6" :y="ly(n.pitch) + 0.6"
        :width="Math.max(n.d * bw - 1.2, 2)" :height="laneH - 1.2" rx="2.5" :fill="`url(#${glowId})`" />
      <text v-if="n.label" :x="bx(n.t) + 3" :y="ly(n.pitch) - 2" font-size="9.5" font-weight="700" :fill="theme.ink">{{ n.label }}</text>
      <text v-else-if="laneH >= 11 && n.d * bw > 16" :x="bx(n.t) + 3.5" :y="ly(n.pitch) + laneH * 0.72" font-size="8.5" font-weight="700"
        :fill="darkTextOn(pitchDegree(n.pitch, tonic, mode)) ? theme.ink : '#fff'">{{ pitchDegree(n.pitch, tonic, mode) ?? '' }}</text>
    </g>
  </svg>
  <div class="hover-note" aria-live="off">{{ hover }}</div>
  </div>
</template>

<style scoped>
.swroll { width: 100%; display: block; font-family: Helvetica, Arial, sans-serif; overflow: visible; }
.note { cursor: pointer; }
.hover-note { height: 14px; line-height: 14px; text-align: right; font-size: 11px; font-weight: 700; color: #1a1a1a;
  font-family: Helvetica, Arial, sans-serif; }
.note.lit rect { filter: brightness(1.25) saturate(1.2) drop-shadow(0 0 4px #ffe9a8) drop-shadow(0 0 12px #ffb320); }
.note .glow { filter: none; pointer-events: none; }
</style>
