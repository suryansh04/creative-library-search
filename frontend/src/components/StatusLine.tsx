import type { LibraryStatus } from "@/lib/api"

type Props = { status: LibraryStatus | null; isOffline: boolean }

export function StatusLine({ status, isOffline }: Props) {
  if (isOffline) return <p className="text-sm text-primary">The app does not answer. Start it again.</p>
  if (!status) return <p className="text-sm">&nbsp;</p>

  const failedNames = status.failures.map((failure) => `${failure.name}: ${failure.error}`)
  return (
    <p className="flex flex-wrap items-center justify-end gap-x-4 text-sm text-muted-foreground">
      <span className="font-semibold text-foreground">
        {status.tagged} {status.tagged === 1 ? "creative" : "creatives"}
      </span>
      {failedNames.length > 0 && (
        <span className="text-primary" title={failedNames.join("\n")}>
          {failedNames.length} not tagged
        </span>
      )}
      {status.last_error ? (
        <span className="text-primary" title={status.last_error}>
          The last Drive check failed. Trying again.
        </span>
      ) : (
        <span>{describeCheck(status)}</span>
      )}
    </p>
  )
}

function describeCheck({ is_checking: isChecking, last_check: lastCheck }: LibraryStatus): string {
  if (isChecking || !lastCheck) return "Checking Drive..."
  const time = new Date(lastCheck).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })
  return `Drive checked at ${time}`
}
