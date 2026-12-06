<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// About: the project's ABOUT.md (also the first page of the docs), built into the app.
import { marked } from 'marked'
import about from '../../../ABOUT.md?raw'
import PageFrame from '../components/PageFrame.vue'

const html = marked.parse(about, { async: false }) as string
</script>

<template>
  <PageFrame title="About" detail="just_fantastic">
    <article class="about" v-html="html" />
  </PageFrame>
</template>

<style scoped>
.about { font-size: 15px; line-height: 1.6; color: #1a1a1a; max-width: 720px; }
.about :deep(h1) { font-size: 26px; margin: 0 0 14px; }
.about :deep(h2) { font-size: 15px; text-transform: uppercase; letter-spacing: 0.06em; color: #6b6b6b; margin: 28px 0 8px; }
.about :deep(blockquote) { margin: 0 0 18px; padding: 2px 0 2px 16px; border-left: 3px solid #e5484d; color: #4a4a4a; font-style: italic; }
.about :deep(ul) { padding-left: 20px; }
.about :deep(a) { color: #3d63dd; }
</style>
