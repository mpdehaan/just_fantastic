// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

// Talking to the just_fantastic server.

export async function getJSON<T>(url: string): Promise<T> {
  const r = await fetch(url)
  if (!r.ok) throw new Error(await errorText(r))
  return r.json() as Promise<T>
}

export async function postJSON<T>(url: string, body: unknown): Promise<T> {
  const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
  if (!r.ok) throw new Error(await errorText(r))
  return r.json() as Promise<T>
}

export async function postForm<T>(url: string, form: FormData): Promise<T> {
  const r = await fetch(url, { method: 'POST', body: form })
  if (!r.ok) throw new Error(await errorText(r))
  return r.json() as Promise<T>
}

async function errorText(r: Response): Promise<string> {
  try {
    const data = await r.json()
    return typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail)
  } catch {
    return `${r.status} ${r.statusText}`
  }
}
