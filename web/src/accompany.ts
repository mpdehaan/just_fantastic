// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

// How songs play their chords: as written (the default), block chords on every
// beat, or in any accompaniment style ("<sheet>:<slug>"). One choice for every
// song, remembered. The melody always plays as written.
import { reactive } from 'vue'
import { getJSON } from './api'
import type { NoteEvent } from './audio/engine'
import { songEvents, type SongView } from './components/libraryTypes'

const STORE = 'jf.accompany'
function saved(): string {
  try { return localStorage.getItem(STORE) || 'written' } catch { return 'written' }
}
export const accompany = reactive({ style: saved(), name: '' })

export function setAccompany(style: string, name: string) {
  accompany.style = style
  accompany.name = name
  try { localStorage.setItem(STORE, style) } catch { /* private mode */ }
}

export interface StyleGroup { key: string; tab: string; styles: { id: string; name: string; summary: string }[] }
let groups: Promise<StyleGroup[]> | null = null
/** Every accompaniment style, grouped by sheet (fetched once). */
export function styleGroups(): Promise<StyleGroup[]> {
  groups ??= getJSON<{ sheets: StyleGroup[] }>('/api/accompaniment/styles').then((r) => r.sheets)
  return groups
}

/** A song's notes to play: the melody as written, the chords in the chosen way.
 *  ``printed`` asks for the song as the Sections view prints it. */
export async function accompaniedEvents(view: SongView, path: string, simple = false, printed = false): Promise<NoteEvent[]> {
  const written = songEvents(view)
  if (accompany.style === 'written') return written
  const q = `path=${encodeURIComponent(path)}&style=${encodeURIComponent(accompany.style)}&simple=${simple}&printed=${printed}`
  const r = await getJSON<{ events: NoteEvent[] }>(`/api/library/song/accompany?${q}`)
  return [...r.events, ...written.filter((e) => e.part === 'melody')]
}
