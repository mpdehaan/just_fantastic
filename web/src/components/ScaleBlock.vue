<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// One labelled one-octave scale keyboard, as on scales.pdf and chords.pdf
// (study.draw_scale_block): the name, a short note, the play triangle, the
// keyboard with each note in its degree color, and what differs, if anything.
import { computed } from 'vue'
import { play } from '../audio/engine'
import { darkTextOn, degreeColor } from '../theme'
import Keyboard from './Keyboard.vue'
import PlayButton from './PlayButton.vue'

export interface ScaleKey { pitch: number; name: string; degree: number; number: string; flag: boolean }
export interface ScaleBlockData {
  label: string; note: string; tonic: string; scale: string; lo: number; hi: number
  visible: [number, number]; keys: ScaleKey[]; differs: string | null; flagged: boolean
}

const props = defineProps<{ block: ScaleBlockData; owner: string; height?: number }>()
const fills = computed(() => Object.fromEntries(props.block.keys.map((k) => [k.pitch, degreeColor(k.degree)])))
const labels = computed(() => Object.fromEntries(props.block.keys.map((k) => [k.pitch, `${k.name}\n${k.number}`])))
const dark = computed(() => props.block.keys.filter((k) => darkTextOn(k.degree)).map((k) => k.pitch))
const flags = computed(() => props.block.keys.filter((k) => k.flag).map((k) => k.pitch))

function playScale() {
  const pitches = [...props.block.keys.map((k) => k.pitch), props.block.keys[0].pitch + 12]
  const run = [...pitches, ...pitches.slice(0, -1).reverse()]
  play(props.owner, run.map((pitch, i) => ({ time: i * 0.32, duration: i === run.length - 1 ? 0.9 : 0.3, pitch })), 'melody')
}
</script>

<template>
  <div class="block">
    <div class="line">
      <PlayButton :owner="owner" :label="block.label" :size="22" @play="playScale" />
      <span class="label">{{ block.label }}</span>
      <span v-if="block.note" class="note">{{ block.note }}</span>
    </div>
    <Keyboard :lo="block.lo" :hi="block.hi" :visible="block.visible" :fills="fills" :labels="labels" :dark-text="dark"
      :flags="flags" :owner="owner" :height="height ?? 190" :label-size="30" />
    <div v-if="block.differs" class="differs" :class="{ flagged: block.flagged }">{{ block.differs }}</div>
  </div>
</template>

<style scoped>
.block { margin-bottom: 16px; }
.line { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }
.label { font-weight: 700; font-size: 15px; color: #1a1a1a; }
.note { font-size: 12px; color: #6b6b6b; }
.differs { font-size: 12px; color: #6b6b6b; margin-top: 5px; }
.differs.flagged { color: #e5484d; }
</style>
