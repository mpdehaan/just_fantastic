// just_fantastic: learn music at the keyboard
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

// Shapes of what /api/library returns.
export interface SongSummary {
  path: string; kind: 'song'; title: string; artist: string; key: string; bpm: number | null
  beats: number; seconds: number; imported: string; source: string; favorite: boolean
}
export interface CategoryNode {
  path: string; kind: 'category'; name: string; categories: CategoryNode[]; songs: SongSummary[]; songCount: number
}
export interface TrailStep { path: string; name: string }
export type LibraryItem = (CategoryNode | SongSummary) & { trail: TrailStep[] }
export interface PluginInfo { name: string; builtIn: boolean; questions: unknown[] }

export interface ViewNote {
  id: string; start: number; duration: number; pitch: number; name: string; lane: number
  degree: number | null; t: number; dur: number; velocity: number
}
export interface ViewChord {
  id: string; start: number; duration: number; name: string; label: string; roman: string
  pitches: number[]; names: string[]; degree: number | null; t: number; dur: number; velocity: number
}
export interface ViewRow {
  start: number; end: number; bars: { start: number; beats: number }[]; barNumber: number; lo: number; hi: number
  lanes: { lane: number; letter: string; degree: number }[]; key: { tonic: string; scale: string }
}
export interface SongView {
  title: string; artist: string; tempo: string; estimated: boolean; key: { tonic: string; scale: string }
  keys: { beat: number; tonic: string; scale: string }[]; sections: { beat: number; name: string }[]
  tempos: { beat: number; bpm: number }[]; rows: ViewRow[]; melody: ViewNote[]; chords: ViewChord[]
  uniqueChords: Omit<ViewChord, 'id' | 'start' | 'duration' | 't' | 'dur' | 'velocity'>[]
  length: number; summary: SongSummary; trail: TrailStep[]
}

export function libraryLink(path: string): string {
  return '/library' + (path ? '/' + path.split('/').map(encodeURIComponent).join('/') : '')
}

export function clock(seconds: number): string {
  const s = Math.round(seconds)
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`
}

/** The notes of a song for the player: melody and chords, each lighting its drawn note. */
export function songEvents(view: SongView) {
  return [
    ...view.chords.flatMap((c) => c.pitches.map((pitch) => ({ time: c.t, duration: c.dur, pitch, velocity: Math.min(c.velocity, 62),
      id: c.id, part: 'chords' as const }))),
    ...view.melody.map((n) => ({ time: n.t, duration: n.dur, pitch: n.pitch, velocity: Math.max(n.velocity, 84), id: n.id,
      part: 'melody' as const })),
  ]
}
