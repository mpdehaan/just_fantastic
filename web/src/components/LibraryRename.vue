<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// A name you can click to rename in place: Enter saves, Escape cancels.
import { nextTick, ref } from 'vue'

const props = defineProps<{ name: string; tag?: string; disabled?: boolean }>()
const emit = defineEmits<{ rename: [name: string] }>()
const editing = ref(false)
const draft = ref('')
const input = ref<HTMLInputElement | null>(null)

async function start() {
  if (props.disabled) return
  draft.value = props.name
  editing.value = true
  await nextTick()
  input.value?.select()
}
function save() {
  if (!editing.value) return
  editing.value = false
  const name = draft.value.trim()
  if (name && name !== props.name) emit('rename', name)
}
defineExpose({ start })
</script>

<template>
  <span class="rename">
    <input v-if="editing" ref="input" v-model="draft" class="field" @keydown.enter.prevent="save"
      @keydown.escape.prevent="editing = false" @blur="save" />
    <component :is="tag ?? 'span'" v-else class="shown" :class="{ editable: !disabled }"
      :title="disabled ? undefined : 'Click to rename'" @click="start">{{ name }}</component>
  </span>
</template>

<style scoped>
.rename { display: inline-flex; min-width: 0; max-width: 100%; }
.shown { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; border-radius: 4px; padding: 1px 3px; margin: -1px -3px; }
.shown.editable { cursor: text; }
.shown.editable:hover { background: #f2f2ef; box-shadow: inset 0 -1px 0 #c8c8c4; }
.field { font: inherit; color: inherit; border: 1px solid #3d63dd; border-radius: 4px; padding: 0 4px; margin: -2px -5px;
  outline: 3px solid rgba(61, 99, 221, 0.15); min-width: 12ch; width: 100%; background: #fff; }
</style>
