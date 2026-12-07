<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// A small grid to write a melody on: a row per scale step (degree colors, home
// rows tinted), a column per eighth note. Click a cell to put a note there (it
// sounds); click just after a note on the same row to make it longer; click a
// note to take it away. One note at a time: a new note in a column replaces the old.
import { computed } from 'vue'
import { isNoteLit, playNote } from '../../audio/engine'
import { darkTextOn, theme } from '../../theme'
import { pitchName, stepDegree, stepPitch, labKey, type LabNote } from './swData'

const props = withDefaults(defineProps<{
  notes: LabNote[]; length: number; owner: string; sLo?: number; sHi?: number; step?: number; beatsPerBar?: number
  chords?: { t: number; name: string }[]; cell?: number; idPrefix?: string
}>(), { sLo: -3, sHi: 9, step: 0.5, beatsPerBar: 4, chords: () => [], cell: 22, idPrefix: 'n' })
const emit = defineEmits<{ 'update:notes': [notes: LabNote[]] }>()

const rows = computed(() => Array.from({ length: props.sHi - props.sLo + 1 }, (_, i) => props.sHi - i))
const cols = computed(() => Math.round(props.length / props.step))
const labelW = 46
const rowH = 18
const top = computed(() => (props.chords.length ? 18 : 2))
const width = computed(() => labelW + cols.value * props.cell)
const height = computed(() => top.value + rows.value.length * rowH + 2)
const cx = (t: number) => labelW + (t / props.step) * props.cell
const ry = (s: number) => top.value + (props.sHi - s) * rowH

function click(s: number, c: number) {
  const t = c * props.step
  const notes = props.notes.map((n) => ({ ...n }))
  const here = notes.find((n) => n.t <= t + 1e-9 && t < n.t + n.d - 1e-9)
  if (here && here.s === s && !here.a) {
    emit('update:notes', notes.filter((n) => n !== here))
    return
  }
  if (here) {
    here.s = s
    here.a = 0
    emit('update:notes', notes)
    playNote(stepPitch(here), props.owner, 0.5)
    return
  }
  const before = notes.find((n) => n.s === s && Math.abs(n.t + n.d - t) < 1e-9)
  if (before) before.d += props.step
  else {
    const next = notes.filter((n) => n.t > t).sort((a, b) => a.t - b.t)[0]
    notes.push({ s, t, d: Math.min(props.step, next ? next.t - t : props.step) })
  }
  emit('update:notes', notes.sort((a, b) => a.t - b.t))
  playNote(stepPitch({ s }), props.owner, 0.5)
}
const bars = computed(() => {
  const out: number[] = []
  for (let b = 0; b <= props.length + 1e-6; b += props.beatsPerBar) out.push(b)
  return out
})
</script>

<template>
  <div class="gridwrap">
    <svg class="grid" :viewBox="`0 0 ${width} ${height}`" :style="{ maxWidth: `${width}px` }" role="grid" aria-label="melody grid">
      <g v-for="s in rows" :key="`r${s}`">
        <rect :x="labelW" :y="ry(s)" :width="cols * cell" :height="rowH" :fill="stepDegree(s) === 1 ? '#fbeaea' : s % 2 ? '#fbfbfa' : '#fff'" />
        <rect x="2" :y="ry(s) + 2" width="16" :height="rowH - 4" rx="3" :fill="theme.degrees[stepDegree(s)]" />
        <text x="10" :y="ry(s) + rowH / 2 + 3.5" text-anchor="middle" font-size="9.5" font-weight="700"
          :fill="darkTextOn(stepDegree(s)) ? theme.ink : '#fff'">{{ stepDegree(s) }}</text>
        <text x="22" :y="ry(s) + rowH / 2 + 3.5" font-size="9.5" :fill="theme.muted">{{ pitchName(stepPitch({ s }, labKey.tonic)) }}</text>
      </g>
      <line v-for="c in cols + 1" :key="`c${c}`" :x1="cx((c - 1) * step)" :x2="cx((c - 1) * step)" :y1="top" :y2="height - 2"
        :stroke="((c - 1) * step) % 1 === 0 ? '#e2e2e0' : '#f0f0ee'" stroke-width="0.8" />
      <line v-for="b in bars" :key="`b${b}`" :x1="cx(b)" :x2="cx(b)" :y1="top" :y2="height - 2" stroke="#9a9a9a" stroke-width="1.2" />
      <text v-for="(ch, i) in chords" :key="`ch${i}`" :x="cx(ch.t) + 4" :y="13" font-size="11" font-weight="700" :fill="theme.ink">{{ ch.name }}</text>
      <g v-for="s in rows" :key="`hit${s}`">
        <rect v-for="c in cols" :key="`h${s}-${c}`" class="hit" :x="cx((c - 1) * step)" :y="ry(s)" :width="cell" :height="rowH"
          @pointerdown.prevent="click(s, c - 1)" />
      </g>
      <g v-for="(n, i) in notes" :key="`n${i}`" class="note" :class="{ lit: isNoteLit(owner, `${idPrefix}${i}`) }"
        @pointerdown.prevent="click(n.s, Math.round(n.t / step))">
        <rect :x="cx(n.t) + 1" :y="ry(n.s) + 1.5" :width="Math.max(n.d / step * cell - 2, 4)" :height="rowH - 3" rx="4"
          :fill="n.a ? theme.chromatic : theme.degrees[stepDegree(n.s)]" />
        <text v-if="n.syl" :x="cx(n.t) + 4" :y="ry(n.s) + rowH / 2 + 3.5" font-size="9.5" font-weight="700"
          :fill="darkTextOn(stepDegree(n.s)) ? theme.ink : '#fff'">{{ n.syl }}</text>
      </g>
    </svg>
  </div>
</template>

<style scoped>
.gridwrap { overflow-x: auto; }
.grid { width: 100%; display: block; font-family: Helvetica, Arial, sans-serif; user-select: none; }
.hit { fill: transparent; cursor: pointer; }
.hit:hover { fill: rgba(61, 99, 221, 0.12); }
.note { cursor: pointer; }
.note.lit rect { filter: brightness(1.25) saturate(1.2) drop-shadow(0 0 4px #ffe9a8) drop-shadow(0 0 10px #ffb320); }
</style>
