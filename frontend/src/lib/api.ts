/** The only module that talks to the backend. The shapes match backend/app/models.py. */

export type Creative = {
  file_id: string
  name: string
  link: string
  file_date: string
  shape: string
  tags: {
    topics: string[]
    has_person_photo: boolean
    is_testimonial: boolean
    has_free_guidance: boolean
    theme: "light" | "dark"
    class_weekday: string | null
    class_time: string | null
    instructor_names: string[]
    instructor_companies: string[]
    tools: string[]
    offer: string | null
    colours: string[]
    audience: string | null
  }
  class_date: string | null
  class_year_is_estimated: boolean
  tagged_at: string
}

export type CloseResult = { creative: Creative; not_matched: string[] }

export type SearchResults = {
  understood_as: string[]
  exact: Creative[]
  close: CloseResult[]
}

export type LibraryStatus = {
  is_checking: boolean
  last_check: string | null
  last_error: string | null
  tagged: number
  failures: { name: string; error: string }[]
}

async function getJson<T>(address: string, signal?: AbortSignal): Promise<T> {
  const response = await fetch(address, { signal })
  if (!response.ok) throw new Error(`${address} answered with status ${response.status}`)
  return response.json()
}

export const fetchCreatives = () => getJson<Creative[]>("/api/creatives")

export const fetchStatus = () => getJson<LibraryStatus>("/api/status")

export const searchCreatives = (sentence: string, signal: AbortSignal) =>
  getJson<SearchResults>(`/api/search?q=${encodeURIComponent(sentence)}`, signal)

/** The tag time makes the browser load a new picture when the image changes in Drive. */
export const thumbnailAddress = (creative: Creative) =>
  `/thumbnails/${creative.file_id}.jpg?v=${encodeURIComponent(creative.tagged_at)}`

/** Keeps the space of a picture free until it loads. Then the browser uses its real size. */
export const pictureRatio = ({ shape }: Creative) =>
  shape === "Other" ? undefined : `auto ${shape.replace(":", " / ")}`
