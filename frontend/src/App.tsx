import { useReducedMotion } from "motion/react"
import { useMemo, useState } from "react"

import { CreativeCard, findCardPlaces } from "@/components/CreativeCard"
import { CreativeDialog } from "@/components/CreativeDialog"
import { CreativeGrid, LoadingGrid } from "@/components/CreativeGrid"
import { SearchBar } from "@/components/SearchBar"
import { MAX_MOVING_IMAGES, SearchOrbit } from "@/components/SearchOrbit"
import { Message, SearchSummary } from "@/components/SearchSummary"
import { StatusLine } from "@/components/StatusLine"
import { Suggestions } from "@/components/Suggestions"
import { useLibrary } from "@/hooks/useLibrary"
import { useSearch } from "@/hooks/useSearch"
import type { CloseResult, Creative } from "@/lib/api"
import { findCommonTags } from "@/lib/suggestions"

/** The images that move in the search animation, and where each card was when the search started. */
type Orbit = { images: Creative[]; startPlaces: Map<string, DOMRect> }

export function App() {
  const { creatives, status, isOffline } = useLibrary()
  const { state, search, clear } = useSearch()
  const [sentence, setSentence] = useState("")
  // Null when there is no animation.
  const [orbit, setOrbit] = useState<Orbit | null>(null)
  const prefersLessMotion = useReducedMotion()
  const [openCreative, setOpenCreative] = useState<Creative | null>(null)
  const suggestions = useMemo(() => findCommonTags(creatives ?? []), [creatives])

  function searchFor(newSentence: string) {
    setSentence(newSentence)
    if (!prefersLessMotion && creatives?.length) {
      const places = findCardPlaces()
      setOrbit((current) => ({
        // A new image from Drive must not change the wheel while it turns.
        images: current?.images ?? creatives.slice(0, MAX_MOVING_IMAGES),
        // There are no cards while a search runs. Then keep the places from before.
        startPlaces: current && places.size === 0 ? current.startPlaces : places,
      }))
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
            isImageHidden={orbit?.images.some((image) => image.file_id === creative.file_id) ?? false}
            onOpen={setOpenCreative}
          />
        ))}
      />
    )
  }

  function showContent() {
    if (state.step === "searching") {
      if (!orbit) return <LoadingGrid />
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
      if (!status?.last_check) {
        return <Message title="Reading the Drive folder." detail="Each image appears when its tags are ready." />
      }
      return <Message title="The library is empty." detail="Add an image to the Drive folder." />
    }
    return showCards(creatives.map(withNoMismatch))
  }

  return (
    <div className="mx-auto max-w-[1800px] overflow-x-clip px-5 pb-16 sm:px-10 lg:pr-24 lg:pl-28">
      <p
        className={`fixed top-1/2 left-9 hidden -translate-y-1/2 rotate-180 text-2xl font-semibold tracking-tight text-muted-foreground transition-opacity duration-500 [writing-mode:vertical-rl] lg:block ${
          orbit ? "opacity-0" : ""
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
          <Suggestions suggestions={suggestions} onPick={searchFor} />
        )}
        {showContent()}
        {orbit && (
          <SearchOrbit
            creatives={orbit.images}
            startPlaces={orbit.startPlaces}
            isSearching={state.step === "searching"}
            onSettled={() => setOrbit(null)}
          />
        )}
      </main>
      <CreativeDialog openCreative={openCreative} onClose={() => setOpenCreative(null)} />
    </div>
  )
}

// One shared list. A new list each time would make every card render again.
const NO_MISMATCH: string[] = []
const withNoMismatch = (creative: Creative): CloseResult => ({ creative, not_matched: NO_MISMATCH })
