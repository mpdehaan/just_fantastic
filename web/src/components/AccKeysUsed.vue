<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// "The keys it uses" (accompaniment.draw_keys_used): every key the pattern
// plays in its scale-degree color, and a bracket under each hand's keys
// (overlapping brackets drop a row). The keys light up as the example plays.
import { computed } from 'vue'
import { chordDegree } from '../accChord'
import { darkTextOn, degreeColor, noteName } from '../theme'
import Keyboard from './Keyboard.vue'
import { HAND_INK, HAND_NAME, spellOf, type AccStyle } from './AccData'

const props = defineProps<{ style: AccStyle; owner: string; chordName?: string; rootName?: string }>()
const BLACK = [1, 3, 6, 8, 10]
const isBlack = (p: number) => BLACK.includes(((p % 12) + 12) % 12)

const used = computed(() => {
  const set = new Map<string, [string, number]>()
  for (const h of props.style.hits) for (const p of h.pitches) set.set(`${h.hand}${p}`, [h.hand, p])
  return [...set.values()]
})
const pitches = computed(() => [...new Set(used.value.map(([, p]) => p))].sort((a, b) => a - b))
const lo = computed(() => Math.floor(pitches.value[0] / 12) * 12)
const hi = computed(() => Math.floor(pitches.value[pitches.value.length - 1] / 12) * 12 + 11)
const fills = computed(() => Object.fromEntries(pitches.value.map((p) => [p, degreeColor(chordDegree(p))])))
const labels = computed(() => {
  const spell = spellOf(props.style)
  return Object.fromEntries(pitches.value.map((p) => [p, `${noteName(p, false, spell)}\n${chordDegree(p) ?? ''}`]))
})
const dark = computed(() => pitches.value.filter((p) => darkTextOn(chordDegree(p))))

const brackets = computed(() => {
  const whites: number[] = []
  for (let p = lo.value; p <= hi.value; p++) if (!isBlack(p)) whites.push(p)
  const ww = 1000 / whites.length
  const kx = (p: number) => (isBlack(p) ? (whites.indexOf(p - 1) + 1) * ww : (whites.indexOf(p) + 0.5) * ww)
  const hands = [...new Set(used.value.map(([h]) => h))]
    .map((h) => ({ h, ps: used.value.filter(([x]) => x === h).map(([, p]) => p).sort((a, b) => a - b) }))
    .sort((a, b) => a.ps[0] - b.ps[0])
  const rowEnds: number[] = []
  return hands.map(({ h, ps }) => {
    const a = kx(ps[0]) - ww * 0.4
    const b = kx(ps[ps.length - 1]) + ww * 0.4
    let row = rowEnds.findIndex((end) => a > end + 2)
    if (row < 0) { row = rowEnds.length; rowEnds.push(b) }
    rowEnds[row] = b
    const half = HAND_NAME[h].length * 6.5  // keep the name on the page near either end
    return { h, a, b, y: 8 + row * 36, tx: Math.min(Math.max((a + b) / 2, half), 1000 - half) }
  })
})
const bracketH = computed(() => 36 + 36 * Math.max(0, ...brackets.value.map((b) => (b.y - 8) / 36)))
</script>

<template>
  <div class="keys">
    <div class="head"><b>The keys it uses</b><span>colors and numbers: the note's place in the {{ chordName }} scale (1 = {{ rootName }}, the root)</span></div>
    <Keyboard :lo="lo" :hi="hi" :fills="fills" :labels="labels" :dark-text="dark" :owner="owner" :height="180"
      :octave-labels="true" :label-size="16" />
    <svg class="brackets" :viewBox="`0 0 1000 ${bracketH}`">
      <g v-for="b in brackets" :key="b.h" :stroke="HAND_INK[b.h]" :fill="HAND_INK[b.h]">
        <path :d="`M${b.a} ${b.y - 6} V${b.y} H${b.b} V${b.y - 6}`" fill="none" stroke-width="2.4" />
        <text :x="b.tx" :y="b.y + 22" text-anchor="middle" font-size="22" font-weight="700" stroke="none">{{ HAND_NAME[b.h] }}</text>
      </g>
    </svg>
  </div>
</template>

<style scoped>
.head { display: flex; align-items: baseline; gap: 10px; margin-bottom: 6px; }
.head b { font-size: 15px; }
.head span { font-size: 12px; color: #6b6b6b; }
.brackets { width: 100%; display: block; margin-top: 4px; font-family: Helvetica, Arial, sans-serif; }
</style>
