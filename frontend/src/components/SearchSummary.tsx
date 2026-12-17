import { Badge } from "@/components/watermelon-ui/badge"
import type { SearchResults } from "@/lib/api"

/** Shows what the app understood, and says clearly if no image matches fully. */
export function SearchSummary({ results }: { results: SearchResults }) {
  const { understood_as: understoodAs, exact, close } = results

  if (understoodAs.length === 0) {
    return (
      <Message
        title="Tell me a little more."
        detail="Add a subject, a colour, a date or a name. For example: dark Data Science image with a person."
      />
    )
  }
  return (
    <div className="relative z-20 space-y-6">
      <div className="flex flex-wrap items-center gap-2 text-sm text-muted-foreground">
        <span className="mr-1">Understood as</span>
        {understoodAs.map((label) => (
          <Badge key={label} variant="secondary" className="shrink px-3 py-1 text-sm whitespace-normal">
            {label}
          </Badge>
        ))}
        {exact.length > 0 && (
          <span className="ml-1 font-semibold text-primary">
            {exact.length} {exact.length === 1 ? "match" : "matches"}
          </span>
        )}
      </div>
      {exact.length === 0 && (
        <Message
          title="No exact match."
          detail={
            close.length > 0
              ? "These images are close. Each one shows what does not match."
              : "No image in the library is close to this search."
          }
        />
      )}
    </div>
  )
}

export function Message({ title, detail }: { title: string; detail: string }) {
  return (
    <div role="status" className="animate-appear py-4">
      <h2 className="font-serif text-4xl">{title}</h2>
      <p className="mt-2 text-muted-foreground">{detail}</p>
    </div>
  )
}
