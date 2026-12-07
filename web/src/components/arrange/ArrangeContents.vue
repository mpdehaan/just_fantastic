<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The contents page of Arrangement or Orchestration, like arranging.contents_page:
// the heading, a column of page cards per chapter, and an example to hear (the band
// playing When the Saints; the orchestra playing Ode to Joy).
import PageFrame from '../PageFrame.vue'
import ScoreRoll from './ScoreRoll.vue'
import type { ArrangeContents } from './arrangeData'

defineProps<{ data: ArrangeContents }>()
const emit = defineEmits<{ go: [id: string | null] }>()
</script>

<template>
  <PageFrame landscape :title="data.title" :detail="`${data.title} (1 of ${data.total})`" :print-href="`/api/print/study/${data.pdf}#page=1`"
    :print-label="`Print the ${data.title} pages (opens the PDF)`">
    <h1>{{ data.heading }}</h1>
    <p class="intro">{{ data.intro }}</p>
    <div class="chapters">
      <div v-for="ch in data.chapters" :key="ch.key" class="chapter" :style="{ '--c': data.colors[ch.key] }">
        <div class="bar" />
        <h2>{{ ch.title }}</h2>
        <p class="blurb">{{ ch.blurb }}</p>
        <a v-for="p in ch.pages" :key="p.id" href="#" class="page" @click.prevent="emit('go', p.id)">
          <b>{{ p.title }}</b><span>{{ p.summary }}</span><em>page {{ p.page }}</em>
        </a>
      </div>
    </div>
    <template v-if="data.demo.id">
      <h3 class="try">{{ data.demo.heading }}</h3>
      <ScoreRoll :id="data.demo.id" :owner="`${data.section}:contents`" :title="data.demo.title" stage />
    </template>
  </PageFrame>
</template>

<style scoped>
h1 { font-size: 34px; margin: 0 0 10px; }
.intro { font-size: 15.5px; color: #6b6b6b; line-height: 1.5; max-width: 820px; margin: 0 0 22px; }
.chapters { display: grid; grid-template-columns: repeat(7, 1fr); gap: 12px; align-items: start; }
.chapter .bar { height: 6px; border-radius: 3px; background: var(--c); margin-bottom: 10px; }
.chapter h2 { font-size: 15px; margin: 0 0 4px; color: var(--c); }
.blurb { font-size: 12.5px; color: #6b6b6b; margin: 0 0 10px; line-height: 1.4; min-height: 52px; }
.page { display: grid; grid-template-columns: 1fr auto; gap: 2px 8px; border: 1px solid #e4e4e4; border-left: 4px solid var(--c);
  border-radius: 8px; padding: 8px 10px; margin-bottom: 7px; color: #1a1a1a; text-decoration: none; transition: box-shadow 120ms, transform 80ms; }
.page:hover { box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08); transform: translateY(-1px); }
.page b { font-size: 13px; }
.page em { font-style: normal; font-size: 11px; color: #8b8d98; }
.page span { grid-column: 1 / -1; font-size: 11.5px; color: #6b6b6b; line-height: 1.35; }
.try { font-size: 15px; margin: 28px 0 4px; }
</style>
