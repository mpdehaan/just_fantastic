<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// One style's page, like accompaniment.style_page: the name and what it is on
// the left, the keys it uses and how to practice it on the right, and two bars
// of it as a piano roll along the bottom, with the play triangle.
import { computed } from 'vue'
import { play } from '../audio/engine'
import PageFrame from './PageFrame.vue'
import PlayButton from './PlayButton.vue'
import AccKeysUsed from './AccKeysUsed.vue'
import AccRoll from './AccRoll.vue'
import AccChordPicker from './AccChordPicker.vue'
import { HAND_INK, styleEvents, type AccSheet, type AccStyle } from './AccData'

const props = defineProps<{ sheet: AccSheet; style: AccStyle }>()
const emit = defineEmits<{ go: [slug: string | null] }>()
const owner = computed(() => `acc:${props.sheet.key}:${props.style.slug}`)
const index = computed(() => props.sheet.styles.findIndex((s) => s.slug === props.style.slug))
const prev = computed(() => props.sheet.styles[index.value - 1] ?? null)
const next = computed(() => props.sheet.styles[index.value + 1] ?? null)

const printLabel = computed(() => props.sheet.chord.symbol === 'C' ? 'Print (opens the PDF at this page)' : 'Print (opens the PDF at this page, in C)')

function playIt() { play(owner.value, styleEvents(props.style, 2)) }
</script>

<template>
  <PageFrame landscape :title="style.name" :detail="`${sheet.label} (${style.page} of ${sheet.total})`"
    :print-href="`/api/print/study/${sheet.pdf}#page=${style.page}`" :print-label="printLabel">
    <template #tools><AccChordPicker /></template>
    <template #left>
      <nav class="crumbs">
        <a href="#" @click.prevent="emit('go', null)">Contents</a>
        <a v-if="prev" href="#" @click.prevent="emit('go', prev.slug)">‹ {{ prev.name }}</a>
        <a v-else-if="sheet.instrument" href="#" @click.prevent="emit('go', 'the-organ')">‹ {{ sheet.instrument.heading }}</a>
        <a v-if="next" href="#" @click.prevent="emit('go', next.slug)">{{ next.name }} ›</a>
      </nav>
    </template>
    <div class="top">
      <div class="text">
        <div class="name-line">
          <PlayButton :owner="owner" :label="style.name" :size="30" @play="playIt" />
          <h1>{{ style.name }}</h1>
        </div>
        <p class="summary">{{ style.summary }}</p>
        <p class="description">{{ style.description }}</p>
        <h3>Where you hear it</h3>
        <p class="hear">{{ style.hear }}</p>
      </div>
      <div class="right">
        <AccKeysUsed :style="style" :owner="owner" :chord-name="sheet.chord.name" :root-name="sheet.chord.tones['1']" />
        <h3>Practice it</h3>
        <ul class="tips">
          <li v-for="t in style.tips" :key="t"><span class="dot" :style="{ background: HAND_INK.R }" />{{ t }}</li>
        </ul>
        <p v-if="style.onOrgan" class="organ"><b :style="{ color: HAND_INK.P }">On organ</b> {{ style.onOrgan }}</p>
      </div>
    </div>
    <div class="bars-head">
      <PlayButton :owner="owner" :label="`${style.name}, two bars`" @play="playIt" />
      <b>Two bars of it</b>
      <span>time runs left to right, one lane per key; dotted lines are the "&amp;"s between beats</span>
    </div>
    <AccRoll :style="style" :owner="owner" />
  </PageFrame>
</template>

<style scoped>
.crumbs { display: flex; gap: 14px; font-size: 13px; padding-top: 4px; flex-wrap: wrap; }
.crumbs a { color: #3d63dd; text-decoration: none; }
.crumbs a:hover { text-decoration: underline; }
.top { display: grid; grid-template-columns: 42fr 54fr; gap: 0 4%; margin-bottom: 22px; }
.name-line { display: flex; align-items: center; gap: 12px; }
h1 { font-size: 32px; font-weight: 700; margin: 0; line-height: 1.15; }
.summary { font-size: 16px; font-weight: 700; color: #6b6b6b; margin: 10px 0 8px; line-height: 1.35; }
.description { font-size: 14px; line-height: 1.5; margin: 0 0 12px; }
h3 { font-size: 13.5px; margin: 14px 0 4px; }
.hear { font-size: 13px; color: #6b6b6b; line-height: 1.45; margin: 0; }
.tips { list-style: none; padding: 0; margin: 0; }
.tips li { position: relative; padding-left: 16px; font-size: 13px; line-height: 1.45; margin-bottom: 5px; }
.dot { position: absolute; left: 3px; top: 7px; width: 5px; height: 5px; border-radius: 50%; }
.organ { font-size: 13px; line-height: 1.45; margin: 8px 0 0; }
.organ b { margin-right: 6px; }
.bars-head { display: flex; align-items: center; gap: 10px; margin-bottom: 6px; }
.bars-head b { font-size: 15px; }
.bars-head span { font-size: 12px; color: #6b6b6b; }
</style>
