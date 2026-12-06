<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// One chord, as chord_chart.draw_chord_cell draws it: the name (bold) and roman
// numeral (Times), its notes, and a keyboard with the notes pressed and named.
// The play triangle sounds the chord; every key plays its note.
import { computed } from 'vue'
import { play } from '../audio/engine'
import Keyboard from './Keyboard.vue'
import PlayButton from './PlayButton.vue'

const props = withDefaults(defineProps<{
  name: string
  roman?: string
  names: string[]
  pitches: number[]
  lo: number
  hi: number
  fills: Record<number, string>
  owner: string // what the keyboard lights for
  playOwner?: string // what the play triangle plays as (default: owner)
  darkText?: number[]
  active?: boolean // this chord is the one sounding in a progression
  height?: number // the keyboard's height in its viewBox (width 1000)
}>(), { roman: '', darkText: () => [], active: false, height: 300 })
const emit = defineEmits<{ play: [] }>()

const labels = computed(() => Object.fromEntries(props.pitches.map((p, k) => [p, props.names[k] ?? ''])))

function playChord() {
  if (props.playOwner) {
    emit('play')
    return
  }
  play(props.owner, props.pitches.map((pitch) => ({ time: 0, duration: 1.6, pitch })))
}
</script>

<template>
  <div class="cell" :class="{ active }">
    <div class="head">
      <PlayButton :owner="playOwner ?? owner" :label="name" :size="22" @play="playChord" />
      <span class="name">{{ name }}</span>
      <span class="roman">{{ roman }}</span>
    </div>
    <div class="notes">{{ names.join(' ') }}</div>
    <Keyboard :lo="lo" :hi="hi" :fills="fills" :labels="labels" :dark-text="darkText" :owner="owner" octave-labels
      :height="height" :label-size="44" />
  </div>
</template>

<style scoped>
.cell { padding: 4px 6px 6px; border-radius: 6px; transition: box-shadow 120ms, background 120ms; }
.cell.active { background: #fffaf0; box-shadow: 0 0 0 2px #ffb800; }
.head { display: flex; align-items: center; gap: 8px; }
.name { font-weight: 700; font-size: 21px; color: #1a1a1a; }
.roman { margin-left: auto; font-family: "Times New Roman", Times, serif; font-weight: 700; font-size: 20px; color: #1a1a1a; }
.notes { font-size: 11.5px; color: #6b6b6b; margin: 2px 0 8px 30px; }
</style>
