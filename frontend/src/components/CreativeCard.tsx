import { ArrowUpRight } from "lucide-react"
import { memo, useState } from "react"

import { pictureRatio, thumbnailAddress, type Creative } from "@/lib/api"
import { describeDate } from "@/lib/dates"

type Props = {
  creative: Creative
  notMatched: string[]
  /** True while the search animation brings the image to this card. */
  isImageHidden: boolean
  onOpen: (creative: Creative) => void
}

/** Gives the place on the screen of each image that has a card now. */
export function findCardPlaces(): Map<string, DOMRect> {
  const images = document.querySelectorAll<HTMLImageElement>("img[data-file-id]")
  return new Map([...images].map((image) => [image.dataset.fileId!, image.getBoundingClientRect()]))
}

/** Memo: without it, each letter in the search box renders all cards of the library again. */
export const CreativeCard = memo(function CreativeCard({
  creative,
  notMatched,
  isImageHidden,
  onOpen,
}: Props) {
  // A card that starts in the search animation already has its movement. Only its text fades in.
  const [isFromSearch] = useState(isImageHidden)
  return (
    <article className={`group ${isFromSearch ? "" : "animate-appear"}`}>
      <button
        type="button"
        onClick={() => onOpen(creative)}
        aria-label={`Show the tags of ${creative.name}`}
        className={`block w-full overflow-hidden rounded-lg transition-shadow duration-300 outline-none hover:shadow-xl focus-visible:ring-3 focus-visible:ring-ring ${
          isImageHidden ? "opacity-0" : ""
        }`}
      >
        <img
          src={thumbnailAddress(creative)}
          data-file-id={creative.file_id}
          alt={creative.name}
          loading="lazy"
          style={{ aspectRatio: pictureRatio(creative) }}
          className="w-full transition-transform duration-500 group-hover:scale-[1.02]"
        />
      </button>
      <div
        className={`mt-3 text-center text-sm text-muted-foreground ${
          isFromSearch ? "animate-appear [animation-delay:450ms]" : ""
        }`}
      >
        <p className="truncate text-base text-secondary-foreground" title={creative.name}>
          {creative.name}
        </p>
        <p>
          {creative.tags.topics.join(", ")} · {describeDate(creative)}
        </p>
        {notMatched.length > 0 && (
          <p className="mt-1 text-primary">Does not match: {notMatched.join("; ")}</p>
        )}
        <a
          href={creative.link}
          target="_blank"
          rel="noreferrer"
          className="mt-1 inline-flex items-center gap-1 font-semibold hover:text-primary"
        >
          Open in Drive <ArrowUpRight className="size-4" />
        </a>
      </div>
    </article>
  )
})
