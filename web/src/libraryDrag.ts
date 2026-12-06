// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

// Dragging songs and categories onto categories (or onto the library itself, the
// top level) to move them. Shared by the sidebar tree and the library pages.
import { ref } from 'vue'
import type { Router } from 'vue-router'
import { postJSON } from './api'
import { libraryLink } from './components/libraryTypes'
import { libraryVersion } from './nav'

const TYPE = 'application/x-just-fantastic-path'
export const dragging = ref<string | null>(null) // the library path being dragged
export const moveError = ref('')

export function startDrag(e: DragEvent, path: string) {
  dragging.value = path
  e.dataTransfer?.setData(TYPE, path)
  e.dataTransfer?.setData('text/plain', path)
  if (e.dataTransfer) e.dataTransfer.effectAllowed = 'move'
}

export function endDrag() { dragging.value = null }

const parentOf = (path: string) => path.split('/').slice(0, -1).join('/')

/** The library path of the page at ``routePath`` (/library/a/b -> "a/b"). */
export function libraryPathOf(routePath: string): string {
  return routePath.startsWith('/library') ? decodeURIComponent(routePath.slice('/library'.length).replace(/^\//, '')) : ''
}

/** Whether what's being dragged can go into the category ``target`` ("" = top level). */
export function canDrop(target: string): boolean {
  const from = dragging.value
  if (from === null || from === '') return false
  if (target === from || target.startsWith(from + '/')) return false // not into itself
  return parentOf(from) !== target // already there
}

/** Handle a drop on ``target``: move it, refresh the library, and follow the page if it moved. */
export async function dropOn(e: DragEvent, target: string, router: Router, currentPath: string) {
  e.preventDefault()
  const from = e.dataTransfer?.getData(TYPE) || dragging.value
  dragging.value = null
  if (!from || target === from || target.startsWith(from + '/') || parentOf(from) === target) return
  moveError.value = ''
  try {
    const r = await postJSON<{ path: string }>('/api/library/move', { path: from, to: target })
    libraryVersion.value++
    if (currentPath === from || currentPath.startsWith(from + '/')) {
      await router.replace(libraryLink(r.path + currentPath.slice(from.length)))
    }
  } catch (err) {
    moveError.value = err instanceof Error ? err.message : String(err)
  }
}
