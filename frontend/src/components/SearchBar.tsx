import { X } from "lucide-react"
import type { FormEvent } from "react"

import { Input } from "@/components/watermelon-ui/input"

// The backend accepts 2 to 300 characters.
const MIN_LENGTH = 2
const MAX_LENGTH = 300

type Props = {
  sentence: string
  isSearching: boolean
  onChange: (sentence: string) => void
  onSearch: (sentence: string) => void
  onClear: () => void
}

export function SearchBar({ sentence, isSearching, onChange, onSearch, onClear }: Props) {
  function submit(event: FormEvent) {
    event.preventDefault()
    const trimmed = sentence.trim()
    if (trimmed.length >= MIN_LENGTH) onSearch(trimmed)
  }

  return (
    <form role="search" onSubmit={submit} className="group relative">
      <Input
        autoFocus
        aria-label="Search my creatives"
        placeholder="Search my creatives..."
        maxLength={MAX_LENGTH}
        value={sentence}
        onChange={(event) => (event.target.value ? onChange(event.target.value) : onClear())}
        onKeyDown={(event) => event.key === "Escape" && onClear()}
        className="h-auto rounded-none border-0 bg-transparent px-0 pt-2 pb-4 font-serif text-[clamp(2.5rem,6.2vw,5.75rem)] leading-tight tracking-tight text-foreground italic shadow-none placeholder:text-placeholder focus-visible:ring-0 sm:pr-44 md:text-[clamp(2.5rem,6.2vw,5.75rem)]"
      />
      {sentence && (
        <div className="absolute right-0 bottom-full flex items-center gap-2 sm:top-1/2 sm:bottom-auto sm:-translate-y-1/2">
          <button
            type="submit"
            className="rounded bg-accent px-3 py-1 text-sm font-semibold text-muted-foreground transition-colors hover:bg-primary hover:text-white"
          >
            Enter to search
          </button>
          <button
            type="button"
            aria-label="Clear the search"
            onClick={onClear}
            className="rounded-full p-1 text-muted-foreground hover:text-foreground"
          >
            <X className="size-5" />
          </button>
        </div>
      )}
      <div className="h-px bg-border">
        <div
          className={`h-px bg-muted-foreground transition-[width] duration-700 ${
            isSearching ? "w-full" : "w-1/5 group-focus-within:w-2/5"
          }`}
        />
      </div>
    </form>
  )
}
