<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The learn packet's Chord Order pages (chord_chart.draw_chord_pages, three
// columns): each chord in the order first played, its name and roman numeral,
// its notes, and a keyboard spanning all the song's chords with its keys pressed
// in blue, as the PDF draws them. Each chord has a play triangle.
import { play } from '../audio/engine'
import Keyboard from './Keyboard.vue'
import PlayButton from './PlayButton.vue'
import type { ChartChord } from './libraryTypes'

const props = defineProps<{ chart: { lo: number; hi: number; showKey: boolean; chords: ChartChord[] }; owner: string }>()
const BLACK = [1, 3, 6, 8, 10]
const blue = (pitches: number[]) => Object.fromEntries(pitches.map((p) => [p, BLACK.includes(p % 12) ? '#1d4fb8' : '#4f8ef7']))
const labels = (c: ChartChord) => Object.fromEntries(c.pitches.map((p, i) => [p, c.names[i] ?? '']))
const own = (i: number) => `${props.owner}:chart${i}`
const sound = (c: ChartChord, i: number) => play(own(i), c.pitches.map((pitch) => ({ time: 0, duration: 1.6, pitch })), 'chords')
const details = (c: ChartChord) => [c.notes, c.name !== c.label ? `full chord: ${c.name}` : '', props.chart.showKey && c.key ? `in ${c.key}` : '']
  .filter(Boolean).join('    ')
</script>

<template>
  <div class="chart">
    <div v-for="(c, i) in chart.chords" :key="c.label + i" class="cell">
      <div class="top">
        <PlayButton :owner="own(i)" :label="c.label" :size="22" @play="sound(c, i)" />
        <span class="label">{{ c.label }}</span>
        <span class="roman">{{ c.roman }}</span>
      </div>
      <div class="notes">{{ details(c) }}</div>
      <Keyboard :lo="chart.lo" :hi="chart.hi" :fills="blue(c.pitches)" :labels="labels(c)" :owner="own(i)" :height="210" octave-labels />
    </div>
  </div>
</template>

<style scoped>
.chart { display: grid; grid-template-columns: repeat(3, 1fr); gap: 26px 28px; }
.top { display: flex; align-items: center; gap: 8px; }
.label { font-size: 21px; font-weight: 700; }
.roman { margin-left: auto; font-family: Times, 'Times New Roman', serif; font-weight: 700; font-size: 19px; }
.notes { font-size: 11px; color: #6b6b6b; margin: 4px 0 8px 30px; letter-spacing: 0.03em; }
</style>
