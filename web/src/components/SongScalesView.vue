<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The scales the song uses, one after another: each scale's notes numbered by
// degree, with any notes the song plays from outside the key in grey.
import { play } from '../audio/engine'
import { darkTextOn, degreeColor } from '../theme'
import Keyboard from './Keyboard.vue'
import PlayButton from './PlayButton.vue'
import type { ScaleView } from './libraryTypes'

const props = defineProps<{ scales: ScaleView[]; owner: string }>()
const own = (k: ScaleView, what: string) => `${props.owner}:${k.tonic}${k.scale}:${what}`
const tonic = (k: ScaleView) => k.notes.find((n) => n.degree === 1)?.pitch ?? 60
const scaleNames = (k: ScaleView) => k.notes.filter((n) => n.degree).map((n) => n.name).join('  ')
function scaleFills(k: ScaleView) {
  const t = tonic(k)
  const fills: Record<number, string> = {}
  for (const n of k.notes) fills[n.pitch] = n.degree ? degreeColor(n.degree) : '#c5c6cb'
  fills[t + 12] = degreeColor(1)
  return fills
}
function scaleLabels(k: ScaleView) {
  const out: Record<number, string> = {}
  for (const n of k.notes) out[n.pitch] = n.degree ? `${n.name}\n${n.degree}` : n.name
  out[tonic(k) + 12] = `${k.notes.find((n) => n.degree === 1)?.name ?? ''}\n1`
  return out
}
const dark = (k: ScaleView) => k.notes.filter((n) => !n.degree || darkTextOn(n.degree)).map((n) => n.pitch)
function playScale(k: ScaleView) {
  const run = [...k.notes.filter((n) => n.degree).map((n) => n.pitch), tonic(k) + 12]
  play(own(k, 'scale'), run.map((pitch, i) => ({ time: i * 0.3, duration: 0.28, pitch })), 'melody')
}
</script>

<template>
  <div>
    <p class="caption">The scales the song uses, in the order it uses them. Each note's number is its scale degree; the
      colors match the piano roll.<template v-if="scales.some((k) => k.notes.some((n) => !n.degree))"> Grey keys are notes the
      song plays from outside the key.</template></p>
    <section v-for="k in scales" :key="k.tonic + k.scale" class="key">
      <div class="title"><PlayButton :owner="own(k, 'scale')" :label="`the ${k.tonic} ${k.scale} scale`" :size="24" @play="playScale(k)" />
        {{ k.tonic }} {{ k.scale }} <span class="names">{{ scaleNames(k) }}</span></div>
      <Keyboard :lo="60" :hi="83" :fills="scaleFills(k)" :labels="scaleLabels(k)" :dark-text="dark(k)" :owner="own(k, 'scale')" :height="130" octave-labels />
    </section>
  </div>
</template>

<style scoped>
.key { margin-bottom: 26px; }
.title { display: flex; align-items: center; gap: 10px; font-size: 17px; font-weight: 700; margin-bottom: 8px; }
.names { font-weight: 400; color: #6b6b6b; font-size: 14px; margin-left: 6px; letter-spacing: 0.04em; }
.caption { font-size: 12px; color: #6b6b6b; margin: 0 0 16px; }
</style>
