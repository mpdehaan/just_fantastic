<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Drum Styles: the overview (a card per style), each style's contents page, and
// a page per groove and fill (drawn by the Drumming pages' component), the same
// pages as the drum style PDFs.
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getJSON } from '../api'
import { stop } from '../audio/engine'
import DrumPage from '../components/drums/DrumPage.vue'
import DrumStyleContents from '../components/drums/DrumStyleContents.vue'
import DrumStylesOverview from '../components/drums/DrumStylesOverview.vue'
import type { DrumPage as Page, DrumStyleSheet, DrumStylesOverview as Overview } from '../components/drums/drumData'

const route = useRoute()
const router = useRouter()
const overview = ref<Overview | null>(null)
const sheets = ref<Record<string, DrumStyleSheet>>({})
const pages = ref<Record<string, Page>>({})
const error = ref('')
const sheetId = computed(() => (route.params.sheet as string) || '')
const pageId = computed(() => (route.params.page as string) || '')
const key = computed(() => `${sheetId.value}/${pageId.value}`)
const page = computed(() => pages.value[key.value] ?? null)
const sheet = computed(() => sheets.value[sheetId.value] ?? null)

watch([sheetId, pageId], async ([s, p]) => {
  stop()
  try {
    if (!s) { overview.value ??= await getJSON<Overview>('/api/drum-styles'); return }
    if (!p) { if (!sheets.value[s]) sheets.value[s] = await getJSON<DrumStyleSheet>(`/api/drum-styles/${s}`); return }
    if (!pages.value[`${s}/${p}`]) pages.value[`${s}/${p}`] = await getJSON<Page>(`/api/drum-styles/${s}/page/${p}`)
  } catch (e) { error.value = String(e) }
}, { immediate: true })

function goSheet(s: string | null) { router.push(s ? `/drum-styles/${s}` : '/drum-styles') }
function goPage(p: string | null) { router.push(p ? `/drum-styles/${sheetId.value}/${p}` : `/drum-styles/${sheetId.value}`) }
</script>

<template>
  <div>
    <p v-if="error" class="error">{{ error }}</p>
    <DrumPage v-if="pageId && page" :key="key" :page="page" @go="goPage" />
    <DrumStyleContents v-else-if="sheetId && !pageId && sheet" :key="sheet.id" :data="sheet" @go="goPage" @overview="goSheet(null)" />
    <DrumStylesOverview v-else-if="!sheetId && overview" :data="overview" @go="goSheet" />
  </div>
</template>

<style scoped>
.error { color: #e5484d; max-width: 1160px; margin: 0 0 12px; }
</style>
