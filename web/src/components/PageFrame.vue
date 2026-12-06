<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// One page, laid out like the PDFs: a white sheet, the title and what the page
// is in the upper right (as draw_page_header does), the print icon beside them.
import PrintButton from './PrintButton.vue'
import SoundButton from './SoundButton.vue'

defineProps<{ title: string; detail?: string; printHref?: string; printLabel?: string; landscape?: boolean }>()
</script>

<template>
  <section class="sheet" :class="{ landscape }">
    <header class="head">
      <div class="left"><slot name="left" /></div>
      <div class="titles">
        <div class="title">{{ title }}</div>
        <div v-if="detail" class="detail">{{ detail }}</div>
      </div>
      <slot name="print"><PrintButton v-if="printHref" :href="printHref" :label="printLabel" /></slot>
      <slot name="tools" />
      <SoundButton />
    </header>
    <div class="body"><slot /></div>
  </section>
</template>

<style scoped>
/* a page sits straight on the white app, left-aligned beside the sidebar; pages
   that follow one another are parted by a hairline */
.sheet { background: #fff; margin: 0 0 28px; padding: 6px 0 40px; max-width: 900px; }
.sheet + .sheet { border-top: 1px solid #ececea; padding-top: 30px; }
.sheet.landscape { max-width: 1160px; }
.head { display: flex; align-items: flex-start; gap: 10px; margin-bottom: 18px; }
.titles { margin-right: 6px; }
.left { flex: 1; min-width: 0; }
.titles { text-align: right; }
.title { font-size: 19px; font-weight: 700; color: #1a1a1a; line-height: 1.2; }
.detail { font-size: 13.5px; color: #6b6b6b; margin-top: 3px; }
</style>
