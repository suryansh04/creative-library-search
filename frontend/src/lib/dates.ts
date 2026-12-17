import type { Creative } from "@/lib/api"

export function formatDay(day: string): string {
  return new Date(day).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  })
}

export function describeDate(creative: Creative): string {
  return creative.class_date
    ? `Class ${formatDay(creative.class_date)}`
    : `Added ${formatDay(creative.file_date)}`
}
