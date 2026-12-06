<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Accompaniment: a tab per accompaniment sheet (the same sheets as the
// accompaniment*.pdf study sheets); each opens on its contents page, and each
// style has its own page with the keys it uses and two bars that play.
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getJSON } from '../api'
import { stop } from '../audio/engine'
import AccOrganPage from '../components/AccOrganPage.vue'
import AccOverview from '../components/AccOverview.vue'
import AccStylePage from '../components/AccStylePage.vue'
import type { AccSheet } from '../components/AccData'
import { accChord, chordSymbol, parseChord, setChord } from '../accChord'

const route = useRoute()
const router = useRouter()
const tabs = ref<{ key: string; tab: string }[]>([])
const sheets = ref<Record<string, AccSheet>>({})
const error = ref('')

const key = computed(() => (route.params.sheet as string) || 'basics')
const slug = computed(() => (route.params.style as string) || '')
const chord = computed(() => chordSymbol(accChord.pc, accChord.minor))
const sheet = computed(() => sheets.value[`${key.value}|${chord.value}`])
const style = computed(() => sheet.value?.styles.find((s) => s.slug === slug.value) ?? null)

async function load(k: string, c: string) {
  if (sheets.value[`${k}|${c}`]) return
  try {
    sheets.value[`${k}|${c}`] = await getJSON<AccSheet>(`/api/accompaniment/${k}?chord=${encodeURIComponent(c)}`)
  } catch (e) {
    error.value = String(e)
  }
}

onMounted(async () => {
  tabs.value = (await getJSON<{ sheets: { key: string; tab: string }[] }>('/api/accompaniment')).sheets
})
watch([key, chord], ([k, c]) => { load(k, c) }, { immediate: true })
watch([key, slug, chord], () => stop())
// the chord rides in the address (?chord=Dm), both ways
watch(() => route.query.chord, (q) => {
  const c = parseChord(typeof q === 'string' ? q : null)
  if (c && (c.pc !== accChord.pc || c.minor !== accChord.minor)) setChord(c.pc, c.minor)
}, { immediate: true })
watch([chord, () => route.path], ([c]) => {
  if (route.query.chord !== c) router.replace({ query: { ...route.query, chord: c } })
}, { immediate: true })

function go(s: string | null) {
  router.push({ path: s ? `/accompaniment/${key.value}/${s}` : `/accompaniment/${key.value}`, query: { chord: chord.value } })
}
</script>

<template>
  <div>
    <p v-if="error" class="error">{{ error }}</p>
    <template v-if="sheet">
      <AccOrganPage v-if="slug === 'the-organ' && sheet.instrument" :sheet="sheet" @go="go" />
      <AccStylePage v-else-if="style" :key="style.slug" :sheet="sheet" :style="style" @go="go" />
      <AccOverview v-else :sheet="sheet" @go="go" />
    </template>
  </div>
</template>

<style scoped>
.error { color: #e5484d; max-width: 1160px; margin: 0 0 12px; }
</style>
