<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// One Songwriting page, like songwriting.notes_page: the title and what it is on
// the left with what to listen for; named kinds and "From the research" on the
// right; then the page's example (a strip and a roll), chart, table, or lab.
import { computed } from 'vue'
import AccompanyButton from '../AccompanyButton.vue'
import PageFrame from '../PageFrame.vue'
import PlayButton from '../PlayButton.vue'
import SwChorusTable from './SwChorusTable.vue'
import SwDecades from './SwDecades.vue'
import SwExample from './SwExample.vue'
import SwExpectLab from './SwExpectLab.vue'
import SwFiguresLab from './SwFiguresLab.vue'
import SwMotifLab from './SwMotifLab.vue'
import SwSkeletonLab from './SwSkeletonLab.vue'
import SwWordsLab from './SwWordsLab.vue'
import SwWorkshop from './SwWorkshop.vue'
import { CHAPTER_COLORS, playDemo, type SwPage } from './swData'

const props = defineProps<{ page: SwPage }>()
const emit = defineEmits<{ go: [id: string | null] }>()
const color = computed(() => CHAPTER_COLORS[props.page.chapter] ?? '#3d63dd')
const first = computed(() => props.page.demos[0] ?? null)
const isLab = computed(() => props.page.kind.startsWith('lab-') || props.page.kind === 'workshop')
const printLabel = computed(() => (isLab.value ? 'Print this page (opens the PDF; the lab prints what you built from its own button)'
  : 'Print (opens the PDF at this page)'))
</script>

<template>
  <PageFrame landscape :title="page.title" :detail="`Songwriting (${page.page} of ${page.total})`"
    :print-href="`/api/print/study/songwriting#page=${page.page}`" :print-label="printLabel">
    <template #tools><AccompanyButton /></template>
    <template #left>
      <nav class="crumbs">
        <a href="#" @click.prevent="emit('go', null)">Contents</a>
        <a v-if="page.prev" href="#" @click.prevent="emit('go', page.prev)">‹ {{ page.prevTitle }}</a>
        <a v-if="page.next" href="#" @click.prevent="emit('go', page.next)">{{ page.nextTitle }} ›</a>
      </nav>
    </template>
    <div class="chapter" :style="{ color }"><i :style="{ background: color }" />{{ page.chapterTitle }}</div>
    <div class="top" :class="{ single: !page.research.length && !page.kinds.length }">
      <div class="text">
        <div class="name-line">
          <PlayButton v-if="first" :owner="`sw:${first.id}`" :label="first.label" :size="30" @play="playDemo(`sw:${first.id}`, first.id)" />
          <h1>{{ page.title }}</h1>
        </div>
        <p class="summary">{{ page.summary }}</p>
        <p v-for="(b, i) in page.body" :key="i" class="body">{{ b }}</p>
        <template v-if="page.listen.length">
          <h3>What to listen for</h3>
          <ul class="listen">
            <li v-for="l in page.listen" :key="l"><span class="dot" />{{ l }}</li>
          </ul>
        </template>
      </div>
      <div v-if="page.research.length || page.kinds.length" class="right">
        <div v-if="page.kinds.length" class="kinds">
          <h3>The kinds</h3>
          <dl>
            <template v-for="k in page.kinds" :key="k.name"><dt :style="{ color }">{{ k.name }}</dt><dd>{{ k.text }}</dd></template>
          </dl>
        </div>
        <div v-if="page.research.length" class="research">
          <h3>From the research</h3>
          <ul><li v-for="r in page.research" :key="r">{{ r }}</li></ul>
        </div>
      </div>
    </div>
    <SwDecades v-if="page.kind === 'decades' && page.decades" :decades="page.decades" :note="page.note" />
    <SwChorusTable v-if="page.kind === 'table' && page.table" :rows="page.table" />
    <SwMotifLab v-if="page.kind === 'lab-motif'" :page="page.id" />
    <SwSkeletonLab v-if="page.kind === 'lab-skeleton'" :page="page.id" />
    <SwExpectLab v-if="page.kind === 'lab-expectation'" :page="page.id" :note="page.note" />
    <SwFiguresLab v-if="page.kind === 'lab-figures'" :page="page.id" />
    <SwWordsLab v-if="page.kind === 'lab-words'" :page="page.id" />
    <SwWorkshop v-if="page.kind === 'workshop'" />
    <SwExample v-if="page.demos.length" :key="page.id" :demos="page.demos" :first="page.strip" />
  </PageFrame>
</template>

<style scoped>
.crumbs { display: flex; gap: 14px; font-size: 13px; padding-top: 4px; flex-wrap: wrap; }
.crumbs a { color: #3d63dd; text-decoration: none; }
.crumbs a:hover { text-decoration: underline; }
.chapter { font-size: 12px; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; margin-bottom: 8px;
  display: flex; align-items: center; gap: 8px; }
.chapter i { width: 22px; height: 5px; border-radius: 3px; display: inline-block; }
.top { display: grid; grid-template-columns: 50fr 46fr; gap: 0 4%; margin-bottom: 22px; }
.top.single { grid-template-columns: minmax(0, 760px); }
.name-line { display: flex; align-items: center; gap: 12px; }
h1 { font-size: 32px; font-weight: 700; margin: 0; line-height: 1.15; }
.summary { font-size: 16px; font-weight: 700; color: #6b6b6b; margin: 10px 0 10px; line-height: 1.35; }
.body { font-size: 14px; line-height: 1.55; margin: 0 0 10px; }
h3 { font-size: 13.5px; margin: 14px 0 6px; }
.listen { list-style: none; padding: 0; margin: 0; }
.listen li { position: relative; padding-left: 16px; font-size: 13.5px; line-height: 1.45; margin-bottom: 5px; }
.dot { position: absolute; left: 3px; top: 7px; width: 6px; height: 6px; border-radius: 50%; background: #e5484d; }
.kinds dl { display: grid; grid-template-columns: auto 1fr; gap: 6px 14px; margin: 0 0 14px; font-size: 13px; }
.kinds dt { font-weight: 700; }
.kinds dd { margin: 0; color: #4a4a4a; line-height: 1.4; }
.research { background: #f6f8fc; border-radius: 10px; padding: 12px 16px 6px; }
.research h3 { color: #3d63dd; margin-top: 0; }
.research ul { margin: 0; padding-left: 16px; }
.research li { font-size: 12.5px; line-height: 1.45; margin-bottom: 8px; color: #2a2a2a; }
.research li::marker { color: #3d63dd; }
</style>
