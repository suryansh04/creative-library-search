import { useRef, useState } from "react"

import { searchCreatives, type SearchResults } from "@/lib/api"

export type SearchState =
  | { step: "idle" }
  | { step: "searching" }
  | { step: "failed" }
  | { step: "done"; results: SearchResults }

export function useSearch() {
  const [state, setState] = useState<SearchState>({ step: "idle" })
  const request = useRef<AbortController>(null)

  async function search(sentence: string) {
    request.current?.abort()
    const current = new AbortController()
    request.current = current
    setState({ step: "searching" })
    try {
      const results = await searchCreatives(sentence, current.signal)
      if (!current.signal.aborted) setState({ step: "done", results })
    } catch {
      // Aborted means a newer search or a clear, so it isn't a failure.
      if (!current.signal.aborted) setState({ step: "failed" })
    }
  }

  function clear() {
    request.current?.abort()
    setState({ step: "idle" })
  }

  return { state, search, clear }
}
