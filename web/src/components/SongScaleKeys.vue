<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The scale keyboards at the top of a learn page (piano_roll._draw_keyboards):
// for each key, "D minor / scale" and a one-octave keyboard from its tonic, the
// scale's notes in their degree colors with letter and number, and out-of-key
// notes the song plays there in grey. All of a page's keyboards share one span,
// so they line up key for key. The play triangle plays the scale; keys play too.
import { computed } from 'vue'
import { play } from '../audio/engine'
import { darkTextOn, degreeColor, theme } from '../theme'
import Keyboard from './Keyboard.vue'
import PlayButton from './PlayButton.vue'
import type { ScaleKeys } from './libraryTypes'

const props = withDefaults(defineProps<{ keys: ScaleKeys[]; owner: string; small?: boolean }>(), { small: false })
const BLACK = [1, 3, 6, 8, 10]
const isBlack = (p: number) => BLACK.includes(((p % 12) + 12) % 12)
const tonicPitch = (k: ScaleKeys) => k.notes.find((n) => n.degree === 1)?.pitch ?? 60
const span = computed(() => {
  let lo = Math.min(...props.keys.map(tonicPitch))
  let hi = Math.max(...props.keys.map(tonicPitch)) + 11
  while (isBlack(lo)) lo--
  while (isBlack(hi)) hi++
  let whites = 0
  for (let p = lo; p <= hi; p++) if (!isBlack(p)) whites++
  return { lo, hi, whites }
})
function fills(k: ScaleKeys) {
  return Object.fromEntries(k.notes.map((n) => [n.pitch, n.degree ? degreeColor(n.degree) : '#c5c6cb']))
}
function labels(k: ScaleKeys) {
  return Object.fromEntries(k.notes.map((n) => [n.pitch, n.degree ? `${n.name}\n${n.degree}` : n.name]))
}
const dark = (k: ScaleKeys) => k.notes.filter((n) => !n.degree || darkTextOn(n.degree)).map((n) => n.pitch)
function playScale(k: ScaleKeys) {
  const scale = k.notes.filter((n) => n.degree).map((n) => n.pitch)
  const run = [...scale, scale[0] + 12]
  play(`${props.owner}:${k.tonic} ${k.scale}`, run.map((pitch, i) => ({ time: i * 0.3, duration: 0.28, pitch })), 'melody')
}
const whiteW = computed(() => (props.small ? 16 : 22))
</script>

<template>
  <div class="scales">
    <div v-for="k in keys" :key="k.tonic + k.scale" class="scale">
      <PlayButton :owner="`${owner}:${k.tonic} ${k.scale}`" :label="`the ${k.tonic} ${k.scale} scale`" :size="20" @play="playScale(k)" />
      <div class="name"><b>{{ k.tonic }} {{ k.scale }}</b><span>scale</span></div>
      <div class="kb" :style="{ width: span.whites * whiteW + 'px' }">
        <Keyboard :lo="span.lo" :hi="span.hi" :visible="[tonicPitch(k), tonicPitch(k) + 11]" :fills="fills(k)" :labels="labels(k)"
          :dark-text="dark(k)" :owner="`${owner}:${k.tonic} ${k.scale}`" :height="small ? 170 : 150" :label-size="small ? 34 : 30" />
      </div>
    </div>
  </div>
</template>

<style scoped>
.scales { display: flex; flex-wrap: wrap; gap: 10px 34px; margin-bottom: 14px; }
.scale { display: flex; align-items: center; gap: 10px; }
.name { display: flex; flex-direction: column; font-size: 13px; color: v-bind('theme.ink'); }
.name span { font-size: 10px; color: #6b6b6b; }
.kb { flex: none; }
</style>
