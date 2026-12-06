<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Chords: the pages of chords.pdf, one at a time. For every key going up from C,
// the major key, the natural minor and the harmonic minor: the scale, then the
// chord built on each of its notes.
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { getJSON } from '../api'
import ChordCell, { type ChordData } from '../components/ChordCell.vue'
import PageFrame from '../components/PageFrame.vue'
import ScaleBlock, { type ScaleBlockData } from '../components/ScaleBlock.vue'

interface Page {
  id: string; key: string; tonic: string; scale: string; title: string; caption: string; printPage: number
  scaleBlock: ScaleBlockData; lo: number; hi: number; chords: ChordData[]
}
const data = ref<{ pages: Page[] } | null>(null)
const route = useRoute()
onMounted(async () => { data.value = await getJSON('/api/chords') })

const pages = computed(() => data.value?.pages ?? [])
const key = computed(() => (route.params.key as string) || 'C')
const scale = computed(() => (route.params.scale as string) || 'major')
const page = computed(() =>
  pages.value.find((p) => p.key.toLowerCase() === key.value.toLowerCase() && p.scale.replace(' ', '-') === scale.value) ?? pages.value[0])
const index = computed(() => pages.value.indexOf(page.value!) + 1)
// the PDF fills rows left to right: I ii / iii IV / V vi / vii°
const rows = computed(() => {
  const out: ChordData[][] = []
  page.value?.chords.forEach((c, i) => { (out[Math.floor(i / 2)] ??= []).push(c) })
  return out
})

</script>

<template>
  <div v-if="page">
    <PageFrame :title="page.title" :detail="`Chords (${index} of ${pages.length})`"
      :print-href="`/api/print/study/chords#page=${page.printPage}`" print-label="Print the chords (opens the PDF at this page)">
      <p class="caption">{{ page.caption }}</p>
      <div class="scale"><ScaleBlock :block="page.scaleBlock" :owner="`chords-scale:${page.title}`" :height="150" /></div>
      <div v-for="(row, r) in rows" :key="r" class="row">
        <ChordCell v-for="c in row" :key="c.name + c.roman" :chord="c" :lo="page.lo" :hi="page.hi"
          :owner="`chord:${page.tonic} ${page.scale}:${c.name}`" />
      </div>
    </PageFrame>
  </div>
</template>

<style scoped>
.caption { font-size: 13px; color: #6b6b6b; margin: -4px 0 16px; }
.scale { width: calc(50% - 15px); margin-bottom: 10px; }
.row { display: grid; grid-template-columns: 1fr 1fr; gap: 0 30px; }
</style>
