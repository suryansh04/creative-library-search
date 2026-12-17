import type { Creative } from "@/lib/api"

export type SuggestionKind = "topic" | "theme" | "person" | "guidance" | "testimonial" | "shape" | "company"

/** The text is also the search sentence, so a person sees how to write a search. */
export type Suggestion = { text: string; kind: SuggestionKind }

const MAX_SUGGESTIONS = 8
const SHAPE_NAMES: Record<string, string> = {
  "1:1": "Square",
  "4:5": "Portrait",
  "9:16": "Vertical",
  "16:9": "Landscape",
}

/** Gives the most common tags in the library. Omits a tag that only one image or all images have. */
export function findCommonTags(creatives: Creative[]): Suggestion[] {
  const counts = new Map<string, Suggestion & { count: number }>()
  for (const creative of creatives) {
    for (const suggestion of listTags(creative)) {
      const counted = counts.get(suggestion.text) ?? { ...suggestion, count: 0 }
      counted.count += 1
      counts.set(suggestion.text, counted)
    }
  }
  return [...counts.values()]
    .filter(({ count }) => count > 1 && count < creatives.length)
    .sort((a, b) => b.count - a.count)
    .slice(0, MAX_SUGGESTIONS)
}

function listTags({ tags, shape }: Creative): Suggestion[] {
  const found: Suggestion[] = [{ text: `${tags.theme === "dark" ? "Dark" : "Light"} theme`, kind: "theme" }]
  for (const topic of tags.topics) if (topic !== "Other") found.push({ text: topic, kind: "topic" })
  for (const company of new Set(tags.instructor_companies)) {
    found.push({ text: `${company} instructor`, kind: "company" })
  }
  if (tags.has_person_photo) found.push({ text: "With a person's photo", kind: "person" })
  if (tags.has_free_guidance) found.push({ text: "Free guidance", kind: "guidance" })
  if (tags.is_testimonial) found.push({ text: "Testimonial", kind: "testimonial" })
  if (SHAPE_NAMES[shape]) found.push({ text: `${SHAPE_NAMES[shape]} shape`, kind: "shape" })
  return found
}
