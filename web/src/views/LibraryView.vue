<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The Song Library: the category tree beside the selected category or song.
// Everything is folders on disk; the server reports what's there.
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getJSON } from '../api'
import LibraryCategory from '../components/LibraryCategory.vue'
import LibrarySearch from '../components/LibrarySearch.vue'
import SongPage from '../components/SongPage.vue'
import { libraryLink, type LibraryItem } from '../components/libraryTypes'
import { libraryVersion } from '../nav'
import { moveError } from '../libraryDrag'

const route = useRoute()
const router = useRouter()
const item = ref<LibraryItem | null>(null)
const error = ref('')
// the search and the favorites switch stay as they were while you move around
// ?q=… and ?favorites=1 in the address start a search (handy for links and screenshots)
const query = ref(String(route.query.q ?? sessionStorage.getItem('library-query') ?? ''))
const favoritesOnly = ref(route.query.favorites === '1' || sessionStorage.getItem('library-favorites') === '1')
watch(query, (v) => sessionStorage.setItem('library-query', v))
watch(favoritesOnly, (v) => sessionStorage.setItem('library-favorites', v ? '1' : ''))
const searching = computed(() => !!query.value.trim() || favoritesOnly.value)

const path = computed(() => {
  const p = route.params.path
  return (Array.isArray(p) ? p : p ? [p] : []).join('/')
})

async function load() {
  error.value = ''
  try {
    item.value = await getJSON<LibraryItem>(`/api/library/item?path=${encodeURIComponent(path.value)}`)
  } catch (e) {
    error.value = e instanceof Error ? e.message : String(e)
    item.value = null
  }
}
watch(path, load, { immediate: true })
watch(libraryVersion, load) // a move or import elsewhere (e.g. dragged in the sidebar)
watch(libraryVersion, load) // songs arriving from a background import

async function changed(go?: string) {
  libraryVersion.value++ // the sidebar's tree fetches the library again
  if (go !== undefined && go !== path.value) await router.push(libraryLink(go))
  else await load()
}
</script>

<template>
  <div class="library">
    <div class="content">
      <LibrarySearch v-model:query="query" v-model:favorites="favoritesOnly" />
      <div v-if="moveError" class="error">{{ moveError }} <button class="x" @click="moveError = ''">×</button></div>
      <template v-if="!searching">
        <div v-if="error" class="error">{{ error }}</div>
        <SongPage v-if="item?.kind === 'song'" :path="path" :favorite="item.favorite" @changed="changed" />
        <LibraryCategory v-else-if="item?.kind === 'category'" :item="item" @changed="changed" />
      </template>
    </div>
  </div>
</template>

<style scoped>
.library { max-width: 1160px; margin: 0; }
.side { background: #fff; border-radius: 8px; border: 1px solid #ececea; padding: 14px 10px 16px; position: sticky; top: 26px; }
.side-head { display: flex; align-items: center; justify-content: space-between; padding: 0 4px 8px 8px; margin-bottom: 6px; border-bottom: 1px solid #ececea; }
.lib { font-size: 11.5px; letter-spacing: 0.07em; text-transform: uppercase; color: #9a9a96; font-weight: 700; text-decoration: none; }
.lib.on, .lib:hover { color: #1a1a1a; }
.add { width: 28px; height: 28px; border: none; border-radius: 7px; background: none; cursor: pointer; display: grid; place-items: center; }
.add:hover { background: #f2f2ef; }
.add svg { width: 16px; height: 16px; stroke: #1a1a1a; stroke-width: 1.8; stroke-linecap: round; fill: none; }
.add-row input { width: 100%; font: inherit; font-size: 14px; padding: 7px 9px; border: 1px solid #3d63dd; border-radius: 7px; outline: none; margin-bottom: 6px;
  box-shadow: 0 0 0 3px rgba(61, 99, 221, 0.15); }
.side-empty { font-size: 13px; color: #9a9a96; padding: 8px; }
.content { min-width: 0; }
.error { background: #fdecec; color: #b42318; border-radius: 7px; padding: 10px 14px; font-size: 13.5px; margin-bottom: 14px; }
</style>
