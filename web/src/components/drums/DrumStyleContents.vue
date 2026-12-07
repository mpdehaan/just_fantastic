<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// A style's contents page, like drum_styles.sheet_contents_page: what the style
// is, where it came from and the drummers known for it on the left, a card per
// page on the right, and the first groove on the grid.
import { onMounted, ref } from 'vue'
import AccompanyButton from '../AccompanyButton.vue'
import PageFrame from '../PageFrame.vue'
import DrumGrid from './DrumGrid.vue'
import { fetchGroove, type DrumGroove, type DrumStyleSheet } from './drumData'

const props = defineProps<{ data: DrumStyleSheet }>()
const emit = defineEmits<{ go: [id: string | null]; overview: [] }>()
const first = ref<DrumGroove | null>(null)
onMounted(async () => { first.value = await fetchGroove(props.data.first) })
</script>

<template>
  <PageFrame landscape :title="data.title" :detail="`${data.title} (1 of ${data.total})`" :print-href="`/api/print/study/${data.pdf}#page=1`"
    :print-label="`Print the ${data.title} pages (opens the PDF)`">
    <template #tools><AccompanyButton /></template>
    <template #left>
      <nav class="crumbs"><a href="#" @click.prevent="emit('overview')">All drum styles</a></nav>
    </template>
    <div class="chapter" :style="{ color: data.color }"><i :style="{ background: data.color }" />Drum Styles</div>
    <div class="top">
      <div class="text">
        <h1>{{ data.heading }}</h1>
        <p class="summary">{{ data.blurb }}</p>
        <p v-for="(b, i) in data.intro" :key="i" class="body">{{ b }}</p>
        <div v-if="data.research.length" class="box research">
          <h3>From the research</h3>
          <ul><li v-for="r in data.research" :key="r">{{ r }}</li></ul>
        </div>
        <div v-if="data.where.length" class="box history">
          <h3>Where it came from</h3>
          <ul><li v-for="h in data.where" :key="h">{{ h }}</li></ul>
        </div>
        <div v-if="data.drummers.length" class="box drummers">
          <h3>Drummers known for it</h3>
          <ul><li v-for="d in data.drummers" :key="d.name"><b>{{ d.name }}</b>: {{ d.text }}</li></ul>
        </div>
      </div>
      <div class="cards">
        <a v-for="p in data.pages" :key="p.id" href="#" class="card" :style="{ '--c': data.color }" @click.prevent="emit('go', p.id)">
          <b>{{ p.title }}</b><em>page {{ p.page }}</em>
          <span>{{ p.summary }}</span>
          <small v-if="p.simplified">simplified</small>
        </a>
      </div>
    </div>
    <h3 v-if="first" class="try">{{ first.name }}: press play, then click the squares</h3>
    <DrumGrid v-if="first" :groove="first" :owner="`drum-styles:${data.id}:contents`" :title="first.name" />
  </PageFrame>
</template>

<style scoped>
.crumbs { display: flex; gap: 14px; font-size: 13.5px; padding-top: 4px; }
.crumbs a { color: #3d63dd; text-decoration: none; }
.crumbs a:hover { text-decoration: underline; }
.chapter { font-size: 12px; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase; display: flex; align-items: center; gap: 8px; margin-bottom: 8px; }
.chapter i { width: 22px; height: 5px; border-radius: 3px; }
.top { display: grid; grid-template-columns: 1fr 1fr; gap: 34px; align-items: start; }
h1 { font-size: 34px; margin: 0; line-height: 1.15; }
.summary { font-size: 16.5px; font-weight: 600; color: #6b6b6b; margin: 10px 0 12px; line-height: 1.4; }
.body { font-size: 14.5px; line-height: 1.55; margin: 0 0 10px; }
.box { border-radius: 10px; padding: 12px 14px; margin-top: 12px; }
.box h3 { margin: 0 0 6px; font-size: 13.5px; }
.box ul { margin: 0; padding-left: 16px; }
.box li { font-size: 13px; line-height: 1.45; margin-bottom: 4px; }
.research { background: #f2f5fd; }
.research h3 { color: #3e63dd; }
.history { background: #faf5f0; }
.history h3 { color: #ad7f58; }
.drummers { background: #eff8f2; }
.drummers h3 { color: #30a46c; }
.cards { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; align-content: start; }
.card { display: grid; grid-template-columns: 1fr auto; gap: 2px 8px; border: 1px solid #e4e4e4; border-left: 4px solid var(--c);
  border-radius: 8px; padding: 8px 10px; color: #1a1a1a; text-decoration: none; transition: box-shadow 120ms, transform 80ms; }
.card:hover { box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08); transform: translateY(-1px); }
.card b { font-size: 13px; }
.card em { font-style: normal; font-size: 11px; color: #8b8d98; }
.card span { grid-column: 1 / -1; font-size: 11.5px; color: #6b6b6b; line-height: 1.35; }
.card small { grid-column: 1 / -1; font-size: 10.5px; color: #ad5700; }
.try { font-size: 15px; margin: 26px 0 4px; }
</style>
