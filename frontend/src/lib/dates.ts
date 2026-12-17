import type { Creative } from "@/lib/api"

/** "2026-08-05" becomes "5 Aug 2026". */
export function formatDay(day: string): string {
  return new Date(day).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  })
}

/** Shows the class date. If the image has none, shows the file date that search uses. */
export function describeDate(creative: Creative): string {
  return creative.class_date
    ? `Class ${formatDay(creative.class_date)}`
    : `Added ${formatDay(creative.file_date)}`
}
