import {
  BookOpen,
  Building2,
  Contrast,
  HandHeart,
  Quote,
  Ratio,
  UserRound,
  type LucideIcon,
} from "lucide-react"

import type { Suggestion, SuggestionKind } from "@/lib/suggestions"

const ICONS: Record<SuggestionKind, LucideIcon> = {
  topic: BookOpen,
  theme: Contrast,
  person: UserRound,
  guidance: HandHeart,
  testimonial: Quote,
  shape: Ratio,
  company: Building2,
}

type Props = { suggestions: Suggestion[]; onPick: (sentence: string) => void }

export function Suggestions({ suggestions, onPick }: Props) {
  return (
    <div className="flex flex-wrap gap-3" role="group" aria-label="Common tags">
      {suggestions.map(({ text, kind }) => {
        const Icon = ICONS[kind]
        return (
          <button
            key={text}
            type="button"
            onClick={() => onPick(text)}
            className="flex items-center gap-2 rounded-full bg-card px-4 py-2 text-base text-secondary-foreground transition hover:text-foreground hover:shadow-md"
          >
            <Icon className="size-5" strokeWidth={1.5} />
            {text}
          </button>
        )
      })}
    </div>
  )
}
