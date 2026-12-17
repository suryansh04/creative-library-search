import { useReducedMotion } from "motion/react"
import { useState } from "react"

import { CreativeCard, findCardPlaces } from "@/components/CreativeCard"
import { CreativeDialog } from "@/components/CreativeDialog"
import { CreativeGrid, LoadingGrid } from "@/components/CreativeGrid"
import { SearchBar } from "@/components/SearchBar"
import { SearchOrbit } from "@/components/SearchOrbit"
import { Message, SearchSummary } from "@/components/SearchSummary"
import { StatusLine } from "@/components/StatusLine"
import { Suggestions } from "@/components/Suggestions"
import { useLibrary } from "@/hooks/useLibrary"
import { useSearch } from "@/hooks/useSearch"
import type { CloseResult, Creative } from "@/lib/api"
import { findCommonTags } from "@/lib/suggestions"

export function App() {
  const { creatives, status, isOffline } = useLibrary()
  const { state, search, clear } = useSearch()
  const [sentence, setSentence] = useState("")
  // The places of the images when a search starts. Null when there is no animation.
  const [startPlaces, setStartPlaces] = useState<Map<string, DOMRect> | null>(null)
  const prefersLessMotion = useReducedMotion()
  const [openCreative, setOpenCreative] = useState<Creative | null>(null)

  function searchFor(newSentence: string) {
    setSentence(newSentence)
    if (!prefersLessMotion) {
      // There are no cards while a search runs. Then keep the places from before.
      const places = findCardPlaces()
      if (places.size > 0 || !startPlaces) setStartPlaces(places)
    }
    search(newSentence)
  }

  function clearSearch() {
    setSentence("")
    clear()
  }

  function showCards(items: CloseResult[]) {
    return (
      <CreativeGrid
        cards={items.map(({ creative, not_matched: notMatched }) => (
          <CreativeCard
            key={creative.file_id}
            creative={creative}
            notMatched={notMatched}
            isImageHidden={startPlaces !== null}
            onOpen={() => setOpenCreative(creative)}
          />
        ))}
      />
    )
  }

  function showContent() {
    if (state.step === "searching") {
      if (!startPlaces) return <LoadingGrid />
      return (
        <p
          role="status"
          className="flex h-(--orbit-height) animate-appear items-center justify-center font-serif text-3xl text-muted-foreground italic"
        >
          Searching...
        </p>
      )
    }
    if (state.step === "failed") {
      return <Message title="Search is not available now." detail="Wait a moment, then try again." />
    }
    if (state.step === "done") {
      const { exact, close } = state.results
      return (
        <>
          <SearchSummary results={state.results} />
          {showCards(exact.length > 0 ? exact.map(withNoMismatch) : close)}
        </>
      )
    }
    if (!creatives) return isOffline ? null : <LoadingGrid />
    if (creatives.length === 0) {
      return <Message title="The library is empty." detail="Add an image to the Drive folder." />
    }
    return showCards(creatives.map(withNoMismatch))
  }

  return (
    <div className="mx-auto max-w-[1800px] overflow-x-clip px-5 pb-16 sm:px-10 lg:pr-24 lg:pl-28">
      <p
        className={`fixed top-1/2 left-9 hidden -translate-y-1/2 rotate-180 text-2xl font-semibold tracking-tight text-muted-foreground transition-opacity duration-500 [writing-mode:vertical-rl] lg:block ${
          startPlaces ? "opacity-0" : ""
        }`}
      >
        creative library
      </p>
      <header className="relative flex justify-end pt-6 pb-8 sm:pb-2">
        <span className="absolute top-0 right-0 h-1.5 w-28 rounded-b-full bg-primary" />
        <StatusLine status={status} isOffline={isOffline} />
      </header>
      <SearchBar
        sentence={sentence}
        isSearching={state.step === "searching"}
        onChange={setSentence}
        onSearch={searchFor}
        onClear={clearSearch}
      />
      <main className="relative space-y-6 pt-4">
        {state.step === "idle" && (
          <Suggestions suggestions={findCommonTags(creatives ?? [])} onPick={searchFor} />
        )}
        {showContent()}
        {startPlaces && creatives && (
          <SearchOrbit
            creatives={creatives}
            startPlaces={startPlaces}
            isSearching={state.step === "searching"}
            onSettled={() => setStartPlaces(null)}
          />
        )}
      </main>
      <CreativeDialog creative={openCreative} onClose={() => setOpenCreative(null)} />
    </div>
  )
}

const withNoMismatch = (creative: Creative): CloseResult => ({ creative, not_matched: [] })
