import { useEffect, useState } from "react"

import { fetchCreatives, fetchStatus, type Creative, type LibraryStatus } from "@/lib/api"

const STATUS_INTERVAL_MS = 3000

/** Keeps the library up to date, so a new image appears without a page refresh. */
export function useLibrary() {
  const [creatives, setCreatives] = useState<Creative[] | null>(null)
  const [status, setStatus] = useState<LibraryStatus | null>(null)
  const [isOffline, setIsOffline] = useState(false)

  useEffect(() => {
    let isActive = true
    let timer: number | undefined
    let loadedVersion = ""

    async function refresh() {
      try {
        const newStatus = await fetchStatus()
        // Get the full list only when a check is complete or a new image has tags.
        const version = `${newStatus.last_check} ${newStatus.tagged}`
        const newCreatives = version === loadedVersion ? null : await fetchCreatives()
        if (!isActive) return
        loadedVersion = version
        setStatus(newStatus)
        if (newCreatives) setCreatives(newCreatives)
        setIsOffline(false)
      } catch {
        if (isActive) setIsOffline(true)
      }
      if (isActive) timer = window.setTimeout(refresh, STATUS_INTERVAL_MS)
    }

    refresh()
    return () => {
      isActive = false
      window.clearTimeout(timer)
    }
  }, [])

  return { creatives, status, isOffline }
}
