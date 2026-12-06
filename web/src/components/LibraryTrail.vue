<!-- just_fantastic: learn music at the keyboard | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Where you are in the library: Library › Traditional › Sea Shanties.
import { RouterLink } from 'vue-router'
import { libraryLink, type TrailStep } from './libraryTypes'
defineProps<{ trail: TrailStep[]; linkLast?: boolean }>()
</script>

<template>
  <nav class="trail" aria-label="Where you are">
    <template v-for="(s, i) in trail" :key="s.path">
      <span v-if="i" class="sep">›</span>
      <RouterLink v-if="i < trail.length - 1 || linkLast" :to="libraryLink(s.path)">{{ s.name }}</RouterLink>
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
</style>
