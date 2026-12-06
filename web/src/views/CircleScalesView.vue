<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Circle of 5ths Scales: each key's page of circle.pdf on its own, going round
// the circle: the small circle with the key's six chords highlighted, its scale,
// its neighbours, and its chords laid out in the circle's shape.
//   /circle-scales/<key>   (F# is written Fsharp)
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getJSON } from '../api'
import CircleKeyPage, { type KeyPage } from '../components/CircleKeyPage.vue'
import type { Wedge } from '../components/CircleWheel.vue'
import PageFrame from '../components/PageFrame.vue'

const data = ref<{ wedges: Wedge[]; keys: KeyPage[] } | null>(null)
const route = useRoute()
const router = useRouter()
onMounted(async () => { data.value = await getJSON('/api/circle') })

const slug = (key: string) => key.replace('#', 'sharp')
const page = computed(() => data.value?.keys.find((k) => slug(k.key) === route.params.key) ?? data.value?.keys[0])
function select(i: number) {
  if (data.value) router.replace(`/circle-scales/${slug(data.value.keys[i].key)}`)
}
</script>

<template>
  <div v-if="data && page">
    <PageFrame :title="page.title" :detail="`Circle of Fifths (${page.printPage} of 13)`" landscape
      :print-href="`/api/print/study/circle#page=${page.printPage}`" print-label="Print this key's page (opens the PDF)">
      <CircleKeyPage :page="page" :wedges="data.wedges" @select="select" />
    </PageFrame>
  </div>
</template>
