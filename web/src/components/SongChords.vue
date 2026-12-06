<!-- just_fantastic: learn music at the keyboard | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The song's chords on small keyboards, as on the chord chart: each with its
// name, roman numeral, notes and a play triangle; every key plays its note.
import { computed } from 'vue'
import { play } from '../audio/engine'
import { degreeColor, darkTextOn } from '../theme'
import Keyboard from './Keyboard.vue'
import PlayButton from './PlayButton.vue'
import type { SongView } from './libraryTypes'

const props = defineProps<{ view: SongView; owner: string }>()
const range = computed(() => {
  const all = props.view.uniqueChords.flatMap((c) => c.pitches)
  if (!all.length) return [48, 71]
  const lo = Math.floor(Math.min(...all) / 12) * 12
  let hi = Math.floor(Math.max(...all) / 12) * 12 + 11
  if (hi - lo < 23) hi = lo + 23
  return [lo, hi]
})
const key = (c: { name: string; label: string }) => `${props.owner}:${c.name || c.label}`
function playChord(c: SongView['uniqueChords'][number]) {
  play(key(c), c.pitches.map((pitch, i) => ({ time: i * 0.03, duration: 1.4, pitch })))
}
const fills = (c: SongView['uniqueChords'][number]) => Object.fromEntries(c.pitches.map((p) => [p, degreeColor(c.degree)]))
const labels = (c: SongView['uniqueChords'][number]) => Object.fromEntries(c.pitches.map((p, i) => [p, c.names[i] ?? '']))
</script>

<template>
  <div v-if="view.uniqueChords.length" class="chords">
    <div v-for="c in view.uniqueChords" :key="c.name || c.label" class="cell">
      <div class="top">
        <PlayButton :owner="key(c)" :label="c.label" :size="20" @play="playChord(c)" />
        <span class="name">{{ c.label }}</span>
        <span class="roman">{{ c.roman }}</span>
      </div>
      <div class="notes">{{ c.names.join(' ') }}<span v-if="c.name && c.name !== c.label" class="full"> · {{ c.name }}</span></div>
      <Keyboard :lo="range[0]" :hi="range[1]" :fills="fills(c)" :labels="labels(c)" :owner="key(c)" :height="140"
        :dark-text="darkTextOn(c.degree) ? c.pitches : []" :octave-labels="true" :label-size="20" />
    </div>
  </div>
</template>

<style scoped>
.chords { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 22px 26px; }
.top { display: flex; align-items: center; gap: 8px; }
.name { font-size: 18px; font-weight: 400; color: #1a1a1a; }
.roman { margin-left: auto; font-family: Times, "Times New Roman", serif; font-size: 16px; color: #1a1a1a; }
.notes { font-size: 11px; color: #6b6b6b; margin: 2px 0 6px 28px; letter-spacing: 0.04em; }
.full { color: #9a9a96; }
</style>
