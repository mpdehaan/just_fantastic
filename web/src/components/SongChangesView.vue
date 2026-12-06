<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The learn packet's Chord Changes page (chord_changes.draw_chord_changes_page):
// each move between chords, in the order the song first makes it, how often it
// happens, and the two chords voiced as close as can be: blue keys stay under
// your fingers, red keys move. The play triangle plays the move.
import { play } from '../audio/engine'
import Keyboard from './Keyboard.vue'
import PlayButton from './PlayButton.vue'
import { fillsOf, type ChangeItem, type LearnChord } from './libraryTypes'

const props = defineProps<{ changes: ChangeItem[]; owner: string }>()
const own = (i: number) => `${props.owner}:change${i}`
const labels = (c: LearnChord) => Object.fromEntries(c.pitches.map((p, i) => [p, c.names[i] ?? '']))
function sound(ch: ChangeItem, i: number) {
  play(own(i), [...ch.from.pitches.map((pitch) => ({ time: 0, duration: 1.0, pitch })),
    ...ch.to.pitches.map((pitch) => ({ time: 1.1, duration: 1.3, pitch }))], 'chords')
}
</script>

<template>
  <div>
    <p class="caption">Each move between chords, in the order the song first makes it. Blue keys stay under your fingers;
      red keys move to the next chord.</p>
    <div v-if="!changes.length" class="caption">This song has only one chord.</div>
    <div v-for="(ch, i) in changes" :key="i" class="change">
      <div class="words">
        <div class="names"><PlayButton :owner="own(i)" :label="`${ch.from.label} to ${ch.to.label}`" :size="22" @play="sound(ch, i)" />
          {{ ch.from.label }} &nbsp;→&nbsp; {{ ch.to.label }}</div>
        <div class="small">{{ ch.from.roman }} → {{ ch.to.roman }} &nbsp; · &nbsp; {{ ch.times }}× in the song</div>
        <div class="small">stay: {{ ch.kept }}</div>
        <div class="small">move: {{ ch.moves }}</div>
      </div>
      <div class="kb"><Keyboard :lo="ch.lo" :hi="ch.hi" :fills="fillsOf(ch.fromFills)" :labels="labels(ch.from)" :owner="own(i)" :height="230" /></div>
      <div class="arrow">→</div>
      <div class="kb"><Keyboard :lo="ch.lo" :hi="ch.hi" :fills="fillsOf(ch.toFills)" :labels="labels(ch.to)" :owner="own(i)" :height="230" /></div>
    </div>
  </div>
</template>

<style scoped>
.caption { font-size: 12.5px; color: #6b6b6b; margin: 0 0 16px; }
.change { display: grid; grid-template-columns: 220px 230px 40px 230px; align-items: center; margin-bottom: 22px; }
.names { display: flex; align-items: center; gap: 8px; font-size: 18px; font-weight: 700; }
.small { font-size: 11px; color: #6b6b6b; margin: 3px 0 0 30px; }
.arrow { text-align: center; font-size: 22px; font-weight: 700; }
</style>
