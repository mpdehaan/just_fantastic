<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Arrangement or Orchestration (``section``): the contents page, then a page per topic
// (the same pages as arrangement.pdf and orchestration.pdf), ending in a workshop.
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getJSON } from '../api'
import { stop } from '../audio/engine'
import ArrangeContents from '../components/arrange/ArrangeContents.vue'
import ArrangePage from '../components/arrange/ArrangePage.vue'
import type { ArrangeContents as Contents, ArrangePage as Page } from '../components/arrange/arrangeData'

const props = withDefaults(defineProps<{ section?: string }>(), { section: 'arrangement' })
const route = useRoute()
const router = useRouter()
const contents = ref<Contents | null>(null)
const pages = ref<Record<string, Page>>({})
const error = ref('')
const id = computed(() => (route.params.page as string) || '')
const page = computed(() => pages.value[id.value] ?? null)

onMounted(async () => {
  try { contents.value = await getJSON<Contents>(`/api/${props.section}`) } catch (e) { error.value = String(e) }
})
watch(id, async (p) => {
  stop()
  if (!p || pages.value[p]) return
  try { pages.value[p] = await getJSON<Page>(`/api/${props.section}/page/${p}`) } catch (e) { error.value = String(e) }
}, { immediate: true })

function go(p: string | null) {
  router.push(p ? `/${props.section}/${p}` : `/${props.section}`)
}
</script>

<template>
  <div>
    <p v-if="error" class="error">{{ error }}</p>
    <ArrangePage v-if="id && page" :key="page.id" :page="page" @go="go" />
    <ArrangeContents v-else-if="!id && contents" :data="contents" @go="go" />
  </div>
</template>

<style scoped>
.error { color: #e5484d; max-width: 1160px; margin: 0 0 12px; }
</style>
