import { useEffect, useState } from 'react'
import { api } from './client'
import type { ApiProject } from './types'

/**
 * Active projects whose name contains `search`, as found by the API.
 * Asks again (after a short pause while typing) whenever the search changes
 * and the picker is open, and keeps the last answer on screen meanwhile.
 */
export function useProjectSearch(search: string, open: boolean): { results: ApiProject[]; failed: boolean } {
  const [results, setResults] = useState<ApiProject[]>([])
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    if (!open) return
    let current = true
    const timer = window.setTimeout(async () => {
      try {
        const rows = await api.projects({ search: search.trim(), active: true })
        if (current) { setResults(rows); setFailed(false) }
      } catch {
        if (current) setFailed(true)
      }
    }, search ? 150 : 0)
    return () => { current = false; window.clearTimeout(timer) }
  }, [search, open])

  return { results, failed }
}
