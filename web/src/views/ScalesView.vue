<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Scales: the pages of scales.pdf, one at a time. Major, natural minor and
// harmonic minor scales in every key, then the modes on each note.
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { getJSON } from '../api'
import PageFrame from '../components/PageFrame.vue'
import ScaleBlock, { type ScaleBlockData } from '../components/ScaleBlock.vue'

interface Page { id: string; title: string; caption: string; group?: string; printPage: number; blocks: ScaleBlockData[] }
const data = ref<{ pages: Page[]; pdf: string } | null>(null)
const route = useRoute()

onMounted(async () => { data.value = await getJSON('/api/scales') })

const pages = computed(() => data.value?.pages ?? [])
const page = computed(() => pages.value.find((p) => p.id === route.params.page) ?? pages.value[0])
const index = computed(() => pages.value.indexOf(page.value!) + 1)
const half = computed(() => Math.ceil((page.value?.blocks.length ?? 0) / 2))
const columns = computed(() => page.value ? [page.value.blocks.slice(0, half.value), page.value.blocks.slice(half.value)] : [])

</script>

<template>
  <div v-if="page">
    <PageFrame :title="page.title" :detail="`Scales (${index} of ${pages.length})`"
      :print-href="`/api/print/study/scales#page=${page.printPage}`" print-label="Print the scales (opens the PDF at this page)">
      <p class="caption">{{ page.caption }}</p>
      <div class="cols">
        <div v-for="(col, c) in columns" :key="c" class="col">
          <ScaleBlock v-for="b in col" :key="b.label" :block="b" :owner="`scale:${b.label}`" />
        </div>
      </div>
    </PageFrame>
  </div>
</template>

<style scoped>
.caption { font-size: 13px; color: #6b6b6b; margin: -4px 0 18px; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 0 30px; }
</style>
