<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// One Arrangement page, like arranging.page_pdf: the title and what it is on the
// left with what to listen for; In a word and From the research on the right;
// then the page's examples on the score roll (with the stage on the band page),
// or the workshop.
import { computed, ref } from 'vue'
import { sounding, stop } from '../../audio/engine'
import PageFrame from '../PageFrame.vue'
import PlayButton from '../PlayButton.vue'
import ArrangeWorkshop from './ArrangeWorkshop.vue'
import ScoreRoll from './ScoreRoll.vue'
import type { ArrangePage } from './arrangeData'

const props = defineProps<{ page: ArrangePage }>()
const emit = defineEmits<{ go: [id: string | null] }>()
const asked = Number(new URLSearchParams(location.search).get('example') ?? 0) // ?example=2 (screenshots)
const chosen = ref(Math.min(Math.max(0, asked), Math.max(0, props.page.examples.length - 1)))
const ex = computed(() => props.page.examples[chosen.value])
const roll = ref<InstanceType<typeof ScoreRoll> | null>(null)
const owner = (i: number) => `arr:${props.page.id}:${i}`

// switching examples while one plays carries on from the same place in the new one
async function choose(i: number) {
  if (i === chosen.value) return
  const was = sounding.playing === owner(chosen.value) ? roll.value?.beat() ?? null : null
  chosen.value = i
  if (was === null) return
  stop()
  for (let k = 0; k < 60 && !roll.value?.ready(); k++) await new Promise((r) => setTimeout(r, 50))
  await roll.value?.start(was)
}

async function playIt(i: number) {
  if (sounding.playing === owner(i)) { stop(); return }
  chosen.value = i
  await new Promise((r) => setTimeout(r, 60))
  await roll.value?.start()
}
</script>

<template>
  <PageFrame landscape :title="page.title" :detail="`${page.label} (${page.page} of ${page.total})`"
    :print-href="`/api/print/study/${page.pdf}#page=${page.page}`"
    :print-label="page.kind === 'workshop' ? 'Print this page (opens the PDF; Print prints what you built)' : 'Print (opens the PDF at this page)'">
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
          <PlayButton v-if="page.examples.length" :owner="owner(chosen)" :label="ex?.label" :size="30" @play="playIt(chosen)" />
          <h1>{{ page.title }}</h1>
        </div>
        <p class="summary">{{ page.summary }}</p>
        <p v-for="(b, i) in page.body" :key="i" class="body">{{ b }}</p>
        <template v-if="page.listen.length">
          <h3>What to listen for</h3>
          <ul class="listen"><li v-for="l in page.listen" :key="l"><span class="dot" />{{ l }}</li></ul>
        </template>
      </div>
      <div v-if="page.kinds.length || page.research.length" class="right">
        <div v-if="page.kinds.length" class="kinds">
          <h3>In a word</h3>
          <dl><template v-for="k in page.kinds" :key="k.name"><dt :style="{ color: page.color }">{{ k.name }}</dt><dd>{{ k.text }}</dd></template></dl>
        </div>
        <div v-if="page.research.length" class="box research">
          <h3>From the research</h3>
          <ul><li v-for="r in page.research" :key="r">{{ r }}</li></ul>
        </div>
      </div>
    </div>
    <p v-if="page.note" class="note">{{ page.note }}</p>
    <ArrangeWorkshop v-if="page.kind === 'workshop'" :section="page.section" />
    <div v-else-if="page.examples.length" class="examples">
      <div v-if="page.examples.length > 1" class="choices">
        <button v-for="(e, i) in page.examples" :key="e.label" class="choice" :class="{ on: i === chosen }" @click="choose(i)">
          <PlayButton :owner="owner(i)" :label="e.label" :size="22" @click.stop @play="playIt(i)" />
          <span>{{ e.label }}</span>
        </button>
      </div>
      <ScoreRoll v-if="ex" ref="roll" :key="ex.arrangement" :id="ex.arrangement" :owner="owner(chosen)" :title="ex.label"
        :stage="page.kind === 'stage'" />
    </div>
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
.note { font-size: 12.5px; color: #8b8d98; font-style: italic; margin: 14px 0 0; }
.examples { margin-top: 22px; }
.choices { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; }
.choice { display: flex; align-items: center; gap: 8px; border: 1px solid #e4e4e4; background: #fff; border-radius: 999px;
  padding: 4px 14px 4px 5px; font-size: 13.5px; font-weight: 600; cursor: pointer; color: #1a1a1a; }
.choice.on { border-color: #3d63dd; background: #f6f8fc; }
</style>
