import { X } from "lucide-react"
import { useRef, type FormEvent } from "react"

import { Input } from "@/components/watermelon-ui/input"

// The backend accepts 2 to 300 characters.
const MIN_LENGTH = 2
const MAX_LENGTH = 300

// A long sentence gets smaller letters, so that a person can read all of it.
const LONG_SENTENCE = 30
const NORMAL_SIZE = "clamp(2.5rem, 6.2vw, 5.75rem)"
const LONG_SENTENCE_SIZE = "clamp(1.5rem, 3.5vw, 3.75rem)"

type Props = {
  sentence: string
  isSearching: boolean
  onChange: (sentence: string) => void
  onSearch: (sentence: string) => void
  onClear: () => void
}

export function SearchBar({ sentence, isSearching, onChange, onSearch, onClear }: Props) {
  const input = useRef<HTMLInputElement>(null)

  function submit(event: FormEvent) {
    event.preventDefault()
    const trimmed = sentence.trim()
    // The backend counts an emoji as one character. "length" counts it as two.
    if ([...trimmed].length >= MIN_LENGTH) onSearch(trimmed)
  }

  function clear() {
    onClear()
    // The clear button goes away, so put the cursor back in the search box.
    input.current?.focus()
  }

  return (
    <form role="search" onSubmit={submit} className="group relative">
      <Input
        ref={input}
        autoFocus
        aria-label="Search my creatives"
        placeholder="Search my creatives..."
        maxLength={MAX_LENGTH}
        value={sentence}
        onChange={(event) => (event.target.value ? onChange(event.target.value) : onClear())}
        onKeyDown={(event) => event.key === "Escape" && onClear()}
        style={{ fontSize: sentence.length > LONG_SENTENCE ? LONG_SENTENCE_SIZE : NORMAL_SIZE }}
        className="h-[clamp(4.6rem,9.2vw,8.7rem)] rounded-none border-0 bg-transparent px-0 pt-2 pb-4 font-serif tracking-tight text-foreground italic shadow-none transition-[font-size] duration-300 placeholder:text-placeholder focus-visible:ring-0 sm:pr-44"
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
            onClick={clear}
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
