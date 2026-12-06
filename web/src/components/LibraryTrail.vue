<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Where you are in the library: Library › Traditional › Sea Shanties.
import { ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { canDrop, dropOn, libraryPathOf } from '../libraryDrag'
import { libraryLink, type TrailStep } from './libraryTypes'
const props = defineProps<{ trail: TrailStep[]; linkLast?: boolean }>()
const route = useRoute()
const router = useRouter()
const over = ref<string | null>(null)
// the steps above the last are categories: something can be dragged onto them
const isCategory = (i: number) => i < props.trail.length - 1
function onOver(e: DragEvent, i: number, path: string) {
  if (!isCategory(i) || !canDrop(path)) return
  e.preventDefault()
  over.value = path
}
function onDrop(e: DragEvent, path: string) {
  over.value = null
  dropOn(e, path, router, libraryPathOf(route.path))
}
</script>

<template>
  <nav class="trail" aria-label="Where you are">
    <template v-for="(s, i) in trail" :key="s.path">
      <span v-if="i" class="sep">›</span>
      <RouterLink v-if="i < trail.length - 1 || linkLast" :to="libraryLink(s.path)" :class="{ over: over === s.path }"
        @dragover="onOver($event, i, s.path)" @dragleave="over = null" @drop="onDrop($event, s.path)">{{ s.name }}</RouterLink>
      <span v-else class="here">{{ s.name }}</span>
    </template>
  </nav>
</template>

<style scoped>
.trail { font-size: 13px; color: #6b6b6b; display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
a { color: #6b6b6b; text-decoration: none; }
a:hover { color: #3d63dd; }
.sep { color: #c0c0bc; }
.here { color: #1a1a1a; }
a.over { color: #1a1a1a; background: #eef2fd; box-shadow: 0 0 0 2px #3d63dd; border-radius: 4px; }
</style>
