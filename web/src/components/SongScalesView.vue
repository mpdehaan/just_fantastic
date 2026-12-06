<!-- just_fantastic: learn music at the keyboard | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The keys the song uses (key_guide's key pages): each key's scale, its notes
// numbered by degree with any out-of-key notes the song plays in grey, then the
// seven chords built on it (colored where the song plays them, grey where it
// doesn't, with how often) and any chords borrowed from outside the key.
import { play } from '../audio/engine'
import { darkTextOn, degreeColor } from '../theme'
import Keyboard from './Keyboard.vue'
import PlayButton from './PlayButton.vue'
import { fillsOf, type KeyChord, type ScaleView } from './libraryTypes'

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
const playChord = (k: ScaleView, c: KeyChord) => play(own(k, c.roman), c.pitches.map((pitch) => ({ time: 0, duration: 1.5, pitch })), 'chords')
const chordLabels = (c: KeyChord) => Object.fromEntries(c.pitches.map((p, i) => [p, c.names[i] ?? '']))
</script>

<template>
  <div>
    <section v-for="k in scales" :key="k.tonic + k.scale" class="key">
      <div class="title"><PlayButton :owner="own(k, 'scale')" :label="`the ${k.tonic} ${k.scale} scale`" :size="24" @play="playScale(k)" />
        The {{ k.tonic }} {{ k.scale }} scale: &nbsp;{{ scaleNames(k) }}</div>
      <p class="caption">Each note's number is its scale degree. The colors match the piano roll.<template v-if="k.notes.some((n) => !n.degree)"> Grey keys are notes the song plays from outside the key.</template></p>
      <Keyboard :lo="60" :hi="83" :fills="scaleFills(k)" :labels="scaleLabels(k)" :dark-text="dark(k)" :owner="own(k, 'scale')" :height="130" octave-labels />
      <h4>The seven chords of {{ k.tonic }} {{ k.scale }}</h4>
      <p class="caption">Built by stacking every other note of the scale. Colored = played in this song; grey = not used.</p>
      <div class="chords">
        <div v-for="c in k.triads" :key="c.roman" class="chord">
          <div class="top"><PlayButton :owner="own(k, c.roman)" :label="c.label" :size="20" @play="playChord(k, c)" />
            <span class="roman">{{ c.roman }}</span><span class="name">{{ c.label }}</span></div>
          <div class="notes">{{ c.names.join('  ') }} &nbsp;·&nbsp; {{ c.count ? `played ${c.count}×` : 'not used' }}</div>
          <Keyboard :lo="60" :hi="83" :fills="fillsOf(c.fills)" :labels="chordLabels(c)" :owner="own(k, c.roman)" :height="170" />
        </div>
      </div>
      <template v-if="k.borrowed.length">
        <h4>Chords borrowed from outside the key</h4>
        <p class="caption">These add color: they use notes that aren't in the scale above.</p>
        <div class="chords">
          <div v-for="c in k.borrowed" :key="c.roman" class="chord">
            <div class="top"><PlayButton :owner="own(k, c.roman)" :label="c.label" :size="20" @play="playChord(k, c)" />
              <span class="roman">{{ c.roman }}</span><span class="name">{{ c.label }}</span></div>
            <div class="notes">{{ c.names.join('  ') }} &nbsp;·&nbsp; played {{ c.count }}×</div>
            <Keyboard :lo="Math.min(60, ...c.pitches)" :hi="Math.min(60, ...c.pitches) + 23" :fills="fillsOf(c.fills)" :labels="chordLabels(c)"
              :owner="own(k, c.roman)" :height="170" />
          </div>
        </div>
      </template>
    </section>
  </div>
</template>

<style scoped>
.key { margin-bottom: 34px; }
.title { display: flex; align-items: center; gap: 10px; font-size: 17px; font-weight: 700; }
.caption { font-size: 12px; color: #6b6b6b; margin: 4px 0 10px; }
h4 { font-size: 15px; margin: 22px 0 0; }
.chords { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px 22px; }
.top { display: flex; align-items: center; gap: 8px; }
.roman { font-family: Times, 'Times New Roman', serif; font-weight: 700; font-size: 18px; }
.name { margin-left: auto; font-weight: 700; font-size: 16px; }
.notes { font-size: 10.5px; color: #6b6b6b; margin: 3px 0 6px; }
</style>
