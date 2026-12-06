<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// A sheet's first page, like accompaniment.overview_page: the heading and
// intro, the C chord, the color key, and a card per style with a small picture
// of its two bars (and a play triangle). A card opens the style's page.
import { computed } from 'vue'
import { play } from '../audio/engine'
import { chordDegree } from '../accChord'
import { darkTextOn, degreeColor, theme } from '../theme'
import Keyboard from './Keyboard.vue'
import PageFrame from './PageFrame.vue'
import PlayButton from './PlayButton.vue'
import AccRoll from './AccRoll.vue'
import AccChordPicker from './AccChordPicker.vue'
import { HAND_BAND, HAND_INK, HAND_NAME, styleEvents, type AccSheet, type AccStyle } from './AccData'

const props = defineProps<{ sheet: AccSheet }>()
const emit = defineEmits<{ go: [slug: string | null] }>()
const triad = computed(() => props.sheet.chord.pitches)
const tones = computed(() => props.sheet.chord.tones)
const fills = computed(() => Object.fromEntries(triad.value.map((p) => [p, degreeColor(chordDegree(p))])))
const labels = computed(() => Object.fromEntries(triad.value.map((p, i) => [p, [tones.value['1'], tones.value['3'], tones.value['5']][i]])))
const dark = computed(() => triad.value.filter((p) => darkTextOn(chordDegree(p))))
const printLabel = computed(() => props.sheet.chord.symbol === 'C' ? 'Print this sheet (opens the PDF)' : 'Print this sheet (opens the PDF, in C)')
const hands = computed(() => ['R', 'L', 'P'].filter((h) => props.sheet.styles.some((s) => s.hands.includes(h))))
const cols = computed(() => (props.sheet.styles.length <= 8 ? 2 : 3))
const owner = (s: AccStyle) => `acc-card:${props.sheet.key}:${s.slug}`
</script>

<template>
  <PageFrame landscape :title="sheet.title" :detail="`${sheet.label} (1 of ${sheet.total})`"
    :print-href="`/api/print/study/${sheet.pdf}#page=1`" :print-label="printLabel">
    <template #tools><AccChordPicker /></template>
    <div class="top">
      <div>
        <h1>{{ sheet.heading }}</h1>
        <p class="intro">{{ sheet.intro }}</p>
      </div>
      <div class="chord">
        <div class="chord-head"><b>{{ sheet.chord.symbol }}</b><span class="roman">{{ sheet.chord.quality === 'minor' ? 'i' : 'I' }}</span></div>
        <div class="notes">{{ tones['1'] }} {{ tones['3'] }} {{ tones['5'] }}</div>
        <Keyboard :lo="48" :hi="71" :fills="fills" :labels="labels" :dark-text="dark" owner="acc-chord" :height="200"
          :octave-labels="true" :label-size="26" />
      </div>
    </div>
    <div class="legend">
      <span v-for="d in [1, 3, 5, 7]" :key="d" class="deg">
        <i :style="{ background: theme.degrees[d], color: darkTextOn(d) ? theme.ink : '#fff' }">{{ d }}</i>
        {{ { 1: `root (${tones['1']})`, 3: `3rd (${tones['3']})`, 5: `5th (${tones['5']})`, 7: `7th (${tones['7']})` }[d] }}
      </span>
      <span v-for="h in hands" :key="h" class="hand" :style="{ color: HAND_INK[h] }">
        <i :style="{ background: HAND_BAND[h], borderColor: HAND_INK[h] }" />{{ HAND_NAME[h] }}</span>
    </div>
    <a v-if="sheet.instrument" href="#" class="instrument" @click.prevent="emit('go', 'the-organ')">
      <b>How the organ is different</b><span>pedals, no sustain, the swell pedal, drawbars, the rotating speaker</span><em>page 2</em>
    </a>
    <div class="cards" :class="`c${cols}`">
      <div v-for="s in sheet.styles" :key="s.slug" class="card" role="link" tabindex="0" @click="emit('go', s.slug)"
        @keydown.enter="emit('go', s.slug)">
        <div class="card-text">
          <div class="card-head">
            <PlayButton :owner="owner(s)" :label="s.name" :size="20" @click.stop @play="play(owner(s), styleEvents(s, 1))" />
            <b>{{ s.name }}</b><em>page {{ s.page }}</em>
          </div>
          <p>{{ s.summary }}</p>
        </div>
        <div class="mini"><AccRoll :style="s" :owner="owner(s)" :detail="false" :width="cols === 2 ? 300 : 280" /></div>
      </div>
    </div>
  </PageFrame>
</template>

<style scoped>
.top { display: grid; grid-template-columns: 1fr 330px; gap: 30px; align-items: start; }
h1 { font-size: 32px; margin: 0 0 10px; }
.intro { font-size: 15px; color: #6b6b6b; line-height: 1.45; margin: 0; max-width: 620px; }
.chord-head { display: flex; justify-content: space-between; align-items: baseline; }
.chord-head b { font-size: 22px; font-weight: 400; }
.roman { font-family: "Times New Roman", Times, serif; font-size: 20px; }
.notes { font-size: 11px; color: #6b6b6b; letter-spacing: 0.08em; margin: 2px 0 6px; }
.legend { display: flex; flex-wrap: wrap; gap: 8px 20px; align-items: center; font-size: 12.5px; margin: 18px 0 16px; }
.legend i { display: inline-block; width: 24px; height: 14px; border-radius: 3px; margin-right: 6px; vertical-align: -2px;
  font-style: normal; font-size: 10px; font-weight: 700; text-align: center; line-height: 14px; }
.hand { font-weight: 700; }
.hand i { border: 1px solid; border-radius: 0; }
.instrument { display: flex; gap: 14px; align-items: baseline; border: 1px solid #e4e4e4; border-radius: 9px; padding: 12px 16px;
  margin-bottom: 14px; color: #1a1a1a; text-decoration: none; }
.instrument:hover { border-color: #6e56cf; }
.instrument span { color: #6b6b6b; font-size: 13px; flex: 1; }
.instrument em, .card-head em { font-style: normal; font-size: 12px; color: #6b6b6b; }
.cards { display: grid; gap: 14px; }
.cards.c2 { grid-template-columns: 1fr 1fr; }
.cards.c3 { grid-template-columns: 1fr 1fr 1fr; }
.card { border: 1px solid #e4e4e4; border-radius: 9px; padding: 12px 14px; cursor: pointer; transition: border-color 120ms, box-shadow 120ms;
  display: grid; gap: 10px; }
.c2 .card { grid-template-columns: 210px 1fr; align-items: center; }
.card:hover, .card:focus { border-color: #3d63dd; box-shadow: 0 2px 10px rgba(61, 99, 221, 0.12); outline: none; }
.card-head { display: flex; align-items: center; gap: 8px; }
.card-head b { font-size: 15px; flex: 1; }
.card p { font-size: 12.5px; color: #6b6b6b; margin: 6px 0 0; line-height: 1.4; }
</style>
