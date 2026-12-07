<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Drumming: the contents page, then a page per topic (the same pages as
// drumming.pdf): the kit, feel, first grooves, fills, drums through a song, and
// a drum grid workshop.
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getJSON } from '../api'
import { stop } from '../audio/engine'
import DrumContents from '../components/drums/DrumContents.vue'
import DrumPage from '../components/drums/DrumPage.vue'
import type { DrumContents as Contents, DrumPage as Page } from '../components/drums/drumData'

const route = useRoute()
const router = useRouter()
const contents = ref<Contents | null>(null)
const pages = ref<Record<string, Page>>({})
const error = ref('')
const id = computed(() => (route.params.page as string) || '')
const page = computed(() => pages.value[id.value] ?? null)

onMounted(async () => {
  try { contents.value = await getJSON<Contents>('/api/drumming') } catch (e) { error.value = String(e) }
})
watch(id, async (p) => {
  stop()
  if (!p || pages.value[p]) return
  try { pages.value[p] = await getJSON<Page>(`/api/drumming/page/${p}`) } catch (e) { error.value = String(e) }
}, { immediate: true })

function go(p: string | null) {
  router.push(p ? `/drumming/${p}` : '/drumming')
}
</script>

<template>
  <div>
    <p v-if="error" class="error">{{ error }}</p>
    <DrumPage v-if="id && page" :key="page.id" :page="page" @go="go" />
    <DrumContents v-else-if="!id && contents" :data="contents" @go="go" />
  </div>
</template>

<style scoped>
.error { color: #e5484d; max-width: 1160px; margin: 0 0 12px; }
</style>
