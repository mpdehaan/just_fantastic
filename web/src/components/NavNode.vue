<!-- just_fantastic: learn music at the keyboard | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// One node of the sidebar tree: a twisty to open and close it (when it has
// children), its name as a link, and its children below when open.
import { computed } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { open, type NavNode } from '../nav'

const props = defineProps<{ node: NavNode; depth: number }>()
const route = useRoute()
const isOpen = computed(() => open.has(props.node.id))
const active = computed(() => !!props.node.to && decodeURIComponent(route.path) === decodeURIComponent(props.node.to))
const hasKids = computed(() => !!props.node.children?.length)

function toggle() {
  if (isOpen.value) open.delete(props.node.id)
  else open.add(props.node.id)
}
</script>

<template>
  <li>
    <div class="row" :class="{ active }" :style="{ paddingLeft: depth * 16 + 'px' }">
      <button v-if="hasKids" class="twisty" :class="{ open: isOpen }" :aria-label="isOpen ? 'Collapse' : 'Expand'"
        :aria-expanded="isOpen" @click="toggle">
        <svg viewBox="0 0 10 10"><path d="M3 1.5 7 5 3 8.5" /></svg>
      </button>
      <span v-else class="twisty-space" />
      <RouterLink v-if="node.to" :to="node.to" class="label" :class="node.kind" :title="node.title"
        @click="hasKids && !isOpen && toggle()">{{ node.title }}</RouterLink>
      <button v-else class="label as-button" :title="node.title" @click="toggle">{{ node.title }}</button>
      <svg v-if="node.favorite" class="fav" viewBox="0 0 24 24" aria-label="favorite">
        <path d="M12 3.4l2.6 5.5 6 .8-4.4 4.1 1.1 5.9L12 16.8l-5.3 2.9 1.1-5.9L3.4 9.7l6-.8z" /></svg>
    </div>
    <ul v-if="hasKids && isOpen">
      <NavNode v-for="c in node.children" :key="c.id" :node="c" :depth="depth + 1" />
    </ul>
  </li>
</template>

<style scoped>
ul { list-style: none; margin: 0; padding: 0; }
li { margin: 0; }
.row { display: flex; align-items: center; min-height: 32px; border-radius: 6px; }
.row:hover { background: #f4f4f1; }
.row.active { background: #eef2fd; }
.row.active .label { color: #2b4fc7; font-weight: 700; }
.twisty { width: 20px; height: 24px; border: none; background: none; padding: 0; cursor: pointer; display: grid; place-items: center; flex: none; }
.twisty svg { width: 9px; height: 9px; fill: none; stroke: #8a8a86; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round; transition: transform 120ms; }
.twisty.open svg { transform: rotate(90deg); }
.twisty-space { width: 20px; flex: none; }
.label { flex: 1; min-width: 0; font-size: 17.5px; color: #1a1a1a; text-decoration: none; white-space: nowrap; overflow: hidden;
  text-overflow: ellipsis; padding: 4px 8px 4px 2px; }
.label.song { color: #4a4a4a; }
.as-button { border: none; background: none; text-align: left; cursor: pointer; font-family: inherit; }
.fav { width: 15px; height: 15px; fill: #f5b800; stroke: #e2a203; stroke-width: 1.5; stroke-linejoin: round; flex: none; margin-right: 8px; }
</style>
