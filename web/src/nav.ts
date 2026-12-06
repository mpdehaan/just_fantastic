// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

// The sidebar's tree: its nodes, which ones are open (remembered between
// visits), and a signal the library raises when its songs or categories change.
import { reactive, ref, watch } from 'vue'

export interface NavNode {
  id: string; title: string; to?: string; children?: NavNode[]; kind?: 'song' | 'category'; favorite?: boolean
  path?: string // a library song's or category's path (they can be dragged)
}

const saved = JSON.parse(localStorage.getItem('nav-open') ?? '[]') as string[]
export const open = reactive(new Set<string>(saved))
watch(open, () => localStorage.setItem('nav-open', JSON.stringify([...open])), { deep: true })

/** The sidebar shows only favorite songs (and the categories holding them) when on. */
export const favoritesOnly = ref(localStorage.getItem('nav-favorites') === '1')
watch(favoritesOnly, (v) => localStorage.setItem('nav-favorites', v ? '1' : ''))

/** Bumped whenever the library changes, so the sidebar fetches its tree again. */
export const libraryVersion = ref(0)

/** Give every node an id from its place in the tree (titles joined by /). */
export function withIds(nodes: Omit<NavNode, 'id'>[], parent = ''): NavNode[] {
  return nodes.map((n) => {
    const id = `${parent}/${n.title}`
    return { ...n, id, children: n.children ? withIds(n.children, id) : undefined }
  })
}

export function allIds(nodes: NavNode[], out: string[] = []): string[] {
  for (const n of nodes) {
    if (n.children?.length) {
      out.push(n.id)
      allIds(n.children, out)
    }
  }
  return out
}

/** The ids of the nodes above the one that goes to ``path`` (to open them). */
export function ancestorsOf(nodes: NavNode[], path: string, trail: string[] = []): string[] | null {
  for (const n of nodes) {
    if (n.to === path) return trail
    if (n.children) {
      const found = ancestorsOf(n.children, path, [...trail, n.id])
      if (found) return found
    }
  }
  return null
}
