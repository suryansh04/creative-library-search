import type { ReactNode } from "react"

import { Skeleton } from "@/components/watermelon-ui/skeleton"
import { useColumnCount } from "@/hooks/useColumnCount"

const SKELETON_HEIGHTS = ["h-72", "h-96", "h-64", "h-80", "h-80", "h-64", "h-96", "h-72"]

/** Puts cards in columns from left to right, so the best match is always first. */
export function CreativeGrid({ cards }: { cards: ReactNode[] }) {
  const columnCount = useColumnCount()
  const columns = Array.from({ length: columnCount }, (_, column) =>
    cards.filter((_, index) => index % columnCount === column),
  )
  return (
    <div className="flex gap-4 sm:gap-8">
      {columns.map((column, index) => (
        <div key={index} className="flex min-w-0 flex-1 flex-col gap-6">
          {column}
        </div>
      ))}
    </div>
  )
}

export function LoadingGrid() {
  return (
    <div role="status" aria-label="Loading">
      <CreativeGrid
        cards={SKELETON_HEIGHTS.map((height, index) => (
          <Skeleton key={index} className={height} />
        ))}
      />
    </div>
  )
}
