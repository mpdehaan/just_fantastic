<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Songwriting: the contents page, then a page per topic (the same pages as
// songwriting.pdf): song shapes, the parts of a song, hooks, five hook labs and
// a chorus workshop.
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getJSON } from '../api'
import { stop } from '../audio/engine'
import SwContents from '../components/sw/SwContents.vue'
import SwPage from '../components/sw/SwPage.vue'
import type { SwContents as Contents, SwPage as Page } from '../components/sw/swData'

const route = useRoute()
const router = useRouter()
const contents = ref<Contents | null>(null)
const pages = ref<Record<string, Page>>({})
const error = ref('')
const id = computed(() => (route.params.page as string) || '')
const page = computed(() => pages.value[id.value] ?? null)

onMounted(async () => {
  try { contents.value = await getJSON<Contents>('/api/songwriting') } catch (e) { error.value = String(e) }
})
watch(id, async (p) => {
  stop()
  if (!p || pages.value[p]) return
  try { pages.value[p] = await getJSON<Page>(`/api/songwriting/page/${p}`) } catch (e) { error.value = String(e) }
}, { immediate: true })

function go(p: string | null) {
  router.push(p ? `/songwriting/${p}` : '/songwriting')
}
</script>

<template>
  <div>
    <p v-if="error" class="error">{{ error }}</p>
    <SwPage v-if="id && page" :key="page.id" :page="page" @go="go" />
    <SwContents v-else-if="!id && contents" :data="contents" @go="go" />
  </div>
</template>

<style scoped>
.error { color: #e5484d; max-width: 1160px; margin: 0 0 12px; }
</style>
