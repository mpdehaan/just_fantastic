<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// One chord, as on chords.pdf (chord_chart.draw_chord_cell): its name big, the
// roman numeral on the right, its notes underneath, and a keyboard from lo to hi
// with the chord's keys filled in its color and named. The play triangle plays
// it as a block chord, then rolled up.
import { computed } from 'vue'
import { play } from '../audio/engine'
import { darkTextOn, degreeColor } from '../theme'
import Keyboard from './Keyboard.vue'
import PlayButton from './PlayButton.vue'

export interface ChordData { name: string; roman: string; notes: string[]; pitches: number[]; degree: number }

const props = defineProps<{ chord: ChordData; lo: number; hi: number; owner: string }>()
const color = computed(() => degreeColor(props.chord.degree))
const fills = computed(() => Object.fromEntries(props.chord.pitches.map((p) => [p, color.value])))
const labels = computed(() => Object.fromEntries(props.chord.pitches.map((p, i) => [p, props.chord.notes[i] ?? ''])))
const dark = computed(() => (darkTextOn(props.chord.degree) ? props.chord.pitches : []))

function playChord() {
  const block = props.chord.pitches.map((pitch) => ({ time: 0, duration: 1.1, pitch }))
  const rolled = props.chord.pitches.map((pitch, i) => ({ time: 1.35 + i * 0.16, duration: 1.4 - i * 0.16, pitch }))
  play(props.owner, [...block, ...rolled])
}
</script>

<template>
  <div class="cell">
    <div class="top">
      <PlayButton :owner="owner" :label="chord.name" :size="24" @play="playChord" />
      <span class="name">{{ chord.name }}</span>
      <span class="roman">{{ chord.roman }}</span>
    </div>
    <div class="notes">{{ chord.notes.join(' ') }}</div>
    <Keyboard :lo="lo" :hi="hi" :fills="fills" :labels="labels" :dark-text="dark" :owner="owner" :height="240"
      :label-size="26" octave-labels />
  </div>
</template>

<style scoped>
.cell { margin-bottom: 22px; }
.top { display: flex; align-items: center; gap: 9px; }
.name { font-weight: 700; font-size: 21px; color: #1a1a1a; }
.roman { margin-left: auto; font-family: "Times New Roman", Times, serif; font-weight: 700; font-size: 20px; color: #1a1a1a; }
.notes { font-size: 11.5px; color: #6b6b6b; margin: 4px 0 8px 33px; letter-spacing: 0.04em; }
</style>
