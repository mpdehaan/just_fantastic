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

const route = useRoute()
const router = useRouter()
const tabs = ref<{ key: string; tab: string }[]>([])
const sheets = ref<Record<string, AccSheet>>({})
const error = ref('')

const key = computed(() => (route.params.sheet as string) || 'basics')
const slug = computed(() => (route.params.style as string) || '')
const sheet = computed(() => sheets.value[key.value])
const style = computed(() => sheet.value?.styles.find((s) => s.slug === slug.value) ?? null)

async function load(k: string) {
  if (sheets.value[k]) return
  try {
    sheets.value[k] = await getJSON<AccSheet>(`/api/accompaniment/${k}`)
  } catch (e) {
    error.value = String(e)
  }
}

onMounted(async () => {
  tabs.value = (await getJSON<{ sheets: { key: string; tab: string }[] }>('/api/accompaniment')).sheets
})
watch(key, (k) => { load(k) }, { immediate: true })
watch([key, slug], () => stop())

function go(s: string | null) {
  router.push(s ? `/accompaniment/${key.value}/${s}` : `/accompaniment/${key.value}`)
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
