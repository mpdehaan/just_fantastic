<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// One Drumming page, like drumming.notes_page: the title and what it is on the
// left with what to listen for; In a word, From the research, History and
// Drummers known for it on the right; then the page's examples on the drum grid
// (or the kit's pads, the song, the workshop). The Drum Styles pages use it too,
// with their own label and PDF.
import { ref } from 'vue'
import AccompanyButton from '../AccompanyButton.vue'
import PageFrame from '../PageFrame.vue'
import PlayButton from '../PlayButton.vue'
import DrumExamples from './DrumExamples.vue'
import DrumKitPads from './DrumKitPads.vue'
import DrumSong from './DrumSong.vue'
import DrumWorkshop from './DrumWorkshop.vue'
import type { DrumPage } from './drumData'

const props = defineProps<{ page: DrumPage }>()
const emit = defineEmits<{ go: [id: string | null] }>()
const examples = ref<InstanceType<typeof DrumExamples> | null>(null)
const firstOwner = () => `drum:${props.page.id}:0`
</script>

<template>
  <PageFrame landscape :title="page.title" :detail="`${page.label ?? 'Drumming'} (${page.page} of ${page.total})`"
    :print-href="`/api/print/study/${page.pdf ?? 'drumming'}#page=${page.page}`"
    :print-label="page.kind === 'workshop' ? 'Print this page (opens the PDF; Print grid prints what you built)' : 'Print (opens the PDF at this page)'">
    <template #tools><AccompanyButton /></template>
    <template #left>
      <nav class="crumbs">
        <a href="#" @click.prevent="emit('go', null)">Contents</a>
        <a v-if="page.prev" href="#" @click.prevent="emit('go', page.prev)">‹ {{ page.prevTitle }}</a>
        <a v-if="page.next" href="#" @click.prevent="emit('go', page.next)">{{ page.nextTitle }} ›</a>
      </nav>
    </template>
    <div class="chapter" :style="{ color: page.color }"><i :style="{ background: page.color }" />{{ page.chapterTitle }}</div>
    <div class="top">
      <div class="text">
        <div class="name-line">
          <PlayButton v-if="page.examples.length && !['kit', 'song', 'workshop'].includes(page.kind)" :owner="firstOwner()"
            :label="page.examples[0].label" :size="30" @play="examples?.playFirst()" />
          <h1>{{ page.title }}</h1>
        </div>
        <p class="summary">{{ page.summary }}</p>
        <p v-for="(b, i) in page.body" :key="i" class="body">{{ b }}</p>
        <template v-if="page.listen.length">
          <h3>What to listen for</h3>
          <ul class="listen"><li v-for="l in page.listen" :key="l"><span class="dot" />{{ l }}</li></ul>
        </template>
      </div>
      <div v-if="page.kinds.length || page.research.length || page.history.length || page.drummers.length" class="right">
        <div v-if="page.kinds.length" class="kinds">
          <h3>In a word</h3>
          <dl><template v-for="k in page.kinds" :key="k.name"><dt :style="{ color: page.color }">{{ k.name }}</dt><dd>{{ k.text }}</dd></template></dl>
        </div>
        <div v-if="page.research.length" class="box research">
          <h3>From the research</h3>
          <ul><li v-for="r in page.research" :key="r">{{ r }}</li></ul>
        </div>
        <div v-if="page.history.length" class="box history">
          <h3>History</h3>
          <ul><li v-for="h in page.history" :key="h">{{ h }}</li></ul>
        </div>
        <div v-if="page.drummers.length" class="box drummers">
          <h3>Drummers known for it</h3>
          <ul><li v-for="d in page.drummers" :key="d.name"><b>{{ d.name }}</b>: {{ d.text }}</li></ul>
        </div>
      </div>
    </div>
    <p v-if="page.note" class="note">{{ page.note }}</p>
    <DrumKitPads v-if="page.kind === 'kit' && page.pieces" :groups="page.pieces" />
    <DrumSong v-if="page.kind === 'song' && page.examples.length" :groove-id="page.examples[0].groove" :page="page.id" />
    <DrumWorkshop v-else-if="page.kind === 'workshop'" />
    <template v-else-if="page.examples.length">
      <h3 v-if="page.kind === 'kit'" class="then-now">Then and now</h3>
      <DrumExamples ref="examples" :key="page.id" :examples="page.examples" :page="page.id"
        :backing="['fills', 'placement'].includes(page.kind) || page.chapter === 'song'" />
    </template>
  </PageFrame>
</template>

<style scoped>
.crumbs { display: flex; flex-wrap: wrap; gap: 14px; font-size: 13.5px; padding-top: 4px; }
.crumbs a { color: #3d63dd; text-decoration: none; }
.crumbs a:hover { text-decoration: underline; }
.chapter { font-size: 12px; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase; display: flex; align-items: center; gap: 8px; margin-bottom: 8px; }
.chapter i { width: 22px; height: 5px; border-radius: 3px; }
.top { display: grid; grid-template-columns: 1.15fr 1fr; gap: 34px; align-items: start; }
.name-line { display: flex; align-items: center; gap: 12px; }
h1 { font-size: 34px; margin: 0; line-height: 1.15; }
.summary { font-size: 16.5px; font-weight: 600; color: #6b6b6b; margin: 10px 0 12px; line-height: 1.4; }
.body { font-size: 14.5px; line-height: 1.55; margin: 0 0 10px; color: #1a1a1a; }
h3 { font-size: 14px; margin: 14px 0 6px; }
.listen { list-style: none; padding: 0; margin: 0; }
.listen li { font-size: 14px; line-height: 1.5; margin-bottom: 3px; display: flex; gap: 8px; align-items: baseline; }
.dot { width: 6px; height: 6px; border-radius: 50%; background: #e5484d; flex: none; transform: translateY(-2px); }
.right { display: flex; flex-direction: column; gap: 12px; }
.kinds h3 { margin-top: 0; }
.kinds dl { display: grid; grid-template-columns: auto 1fr; gap: 5px 12px; margin: 0; font-size: 13.5px; }
.kinds dt { font-weight: 700; }
.kinds dd { margin: 0; color: #4a4a4a; line-height: 1.45; }
.box { border-radius: 10px; padding: 12px 14px; }
.box h3 { margin: 0 0 6px; font-size: 13.5px; }
.box ul { margin: 0; padding-left: 16px; }
.box li { font-size: 13px; line-height: 1.45; margin-bottom: 4px; }
.research { background: #f2f5fd; }
.research h3 { color: #3e63dd; }
.history { background: #faf5f0; }
.history h3 { color: #ad7f58; }
.drummers { background: #eff8f2; }
.drummers h3 { color: #30a46c; }
.note { font-size: 12.5px; color: #8b8d98; font-style: italic; margin: 14px 0 0; }
.then-now { margin-top: 26px; font-size: 15px; }
</style>
