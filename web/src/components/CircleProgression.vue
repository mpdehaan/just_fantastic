<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// One page of circle_progressions.pdf: a progression as a numbered path on the
// circle, what it is, and its chords each voiced as close as possible to the
// one before (blue keys stay, red keys move). The play triangle plays it; the
// sounding chord lights up on the circle, its cell and its keyboard.
import { computed } from 'vue'
import { play, sounding } from '../audio/engine'
import CircleChordCell from './CircleChordCell.vue'
import CircleWheel, { type Wedge } from './CircleWheel.vue'
import PlayButton from './PlayButton.vue'

export interface ProgChord { name: string; roman: string; pitches: number[]; names: string[]; position: [number, number]; stay: number[] }
export interface ProgKey { chords: ProgChord[]; lo: number; hi: number; printPage: number }

const props = defineProps<{
  id: string; name: string; romans: string[]; about: string; keyName: string; data: ProgKey
  wedges: Wedge[]; stay: string; move: string
}>()

const owner = computed(() => `circle:prog:${props.id}:${props.keyName}`)
const SECONDS = 1.5 // each chord: two beats at 80 BPM

const litIndex = computed(() => {
  const ids = sounding.ids[owner.value] ?? []
  const hit = ids.find((id) => id.startsWith('c'))
  return hit === undefined ? -1 : Number(hit.slice(1))
})
const path = computed(() => props.data.chords.map((c) => c.position))
const highlight = computed(() => props.data.chords.map((c) => `${c.position[0]}:${c.position[1]}`))
const lit = computed(() => (litIndex.value < 0 ? [] : [highlight.value[litIndex.value]]))

function playAll() {
  play(owner.value, props.data.chords.flatMap((c, k) =>
    c.pitches.map((pitch) => ({ time: k * SECONDS, duration: k === props.data.chords.length - 1 ? 2.2 : SECONDS - 0.05, pitch, id: `c${k}` }))))
}
function playOne(k: number) {
  play(owner.value, props.data.chords[k].pitches.map((pitch) => ({ time: 0, duration: 1.6, pitch, id: `c${k}` })))
}
const fills = (c: ProgChord) => Object.fromEntries(c.pitches.map((p) => [p, c.stay.includes(p) ? props.stay : props.move]))
</script>

<template>
  <div>
    <div class="top">
      <div class="wheel">
        <CircleWheel :wedges="wedges" :owner="`${owner}:wheel`" :highlight="highlight" :path="path" :lit="lit" />
      </div>
      <div class="about">
        <div class="names">
          <PlayButton :owner="owner" :label="`${name} in ${keyName}`" :size="34" @play="playAll" />
          <span v-for="(c, k) in data.chords" :key="k" :class="{ on: k === litIndex }">{{ c.name }}</span>
        </div>
        <div class="romans"><span v-for="(r, k) in romans" :key="k" :class="{ on: k === litIndex }">{{ r }}</span></div>
        <p class="text">{{ about }}</p>
        <p class="small">On the circle: the numbered dots are the chords in order. A step counter-clockwise is a fifth
          down, the strongest pull toward home. The same pattern works in every key: turn the circle.</p>
        <p class="small">Below, each chord is played as close as possible to the one before: blue keys stay, red keys move.</p>
      </div>
    </div>
    <div class="cells">
      <CircleChordCell v-for="(c, k) in data.chords" :key="k" :name="c.name" :roman="c.roman" :names="c.names"
        :pitches="c.pitches" :lo="data.lo" :hi="data.hi" :fills="fills(c)" :active="k === litIndex"
        :owner="k === litIndex ? owner : `${owner}:cell${k}`" :play-owner="`${owner}:one${k}`"
        @play="playOne(k)" />
    </div>
  </div>
</template>

<style scoped>
.top { display: grid; grid-template-columns: 300px 1fr; gap: 40px; align-items: start; margin-bottom: 24px; }
.names { display: flex; align-items: center; gap: 22px; font-size: 30px; font-weight: 700; color: #1a1a1a; margin-top: 8px; }
.names span, .romans span { transition: color 100ms; }
.names span.on { color: #c98a00; }
.romans { display: flex; gap: 22px; font-family: "Times New Roman", Times, serif; font-weight: 700; font-size: 22px;
  color: #6b6b6b; margin: 8px 0 18px 56px; }
.romans span.on { color: #c98a00; }
.text { font-size: 14px; line-height: 1.5; color: #1a1a1a; margin: 0 0 14px; }
.small { font-size: 12px; color: #6b6b6b; line-height: 1.5; margin: 0 0 6px; }
.cells { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
</style>
