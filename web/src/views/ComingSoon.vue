<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
import PageFrame from '../components/PageFrame.vue'
defineProps<{ title: string }>()
</script>

<template>
  <PageFrame :title="title" detail="being built">
    <p style="color:#6b6b6b">This section is on its way.</p>
  </PageFrame>
</template>
