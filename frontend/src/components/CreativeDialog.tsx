import { ArrowUpRight } from "lucide-react"

import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogTitle,
} from "@/components/watermelon-ui/dialog"
import { thumbnailAddress, type Creative } from "@/lib/api"
import { describeDate, formatDay } from "@/lib/dates"

type Props = { creative: Creative | null; onClose: () => void }

export function CreativeDialog({ creative, onClose }: Props) {
  return (
    <Dialog open={creative !== null} onOpenChange={(isOpen) => !isOpen && onClose()}>
      {creative && (
        <DialogContent className="max-h-[90dvh] gap-0 overflow-y-auto border-0 bg-card p-0 sm:max-w-5xl md:grid-cols-[3fr_2fr]">
          <div className="flex items-center justify-center bg-background p-6">
            <img
              src={thumbnailAddress(creative)}
              alt={creative.name}
              className="max-h-[80dvh] rounded-md shadow-lg"
            />
          </div>
          <div className="flex min-w-0 flex-col p-8">
            <DialogTitle className="pr-6 font-serif text-3xl leading-tight font-normal">
              {creative.tags.topics.join(" and ")}
            </DialogTitle>
            <DialogDescription className="mt-2 break-all">{creative.name}</DialogDescription>
            <dl className="my-6 space-y-2 text-sm">
              {listDetails(creative).map(([label, value]) => (
                <div key={label} className="flex gap-4 border-b pb-2">
                  <dt className="w-28 shrink-0 text-muted-foreground">{label}</dt>
                  <dd className="min-w-0">{value}</dd>
                </div>
              ))}
            </dl>
            <a
              href={creative.link}
              target="_blank"
              rel="noreferrer"
              className="mt-auto inline-flex items-center justify-center gap-2 rounded-full bg-foreground px-6 py-3 font-semibold text-white transition-colors hover:bg-black"
            >
              Open in Drive <ArrowUpRight className="size-4" />
            </a>
          </div>
        </DialogContent>
      )}
    </Dialog>
  )
}

/** Gives only the tags that the image has. */
function listDetails(creative: Creative): [string, string][] {
  const { tags } = creative
  const date = `${describeDate(creative)}${
    creative.class_date && creative.class_year_is_estimated ? " (year is estimated)" : ""
  }`
  const details: [string, string | null][] = [
    ["Date", date],
    ["Time", tags.class_time],
    ["Shape", creative.shape],
    ["Theme", tags.theme === "dark" ? "Dark" : "Light"],
    ["Colours", tags.colours.join(", ")],
    ["Person's photo", tags.has_person_photo ? "Yes" : "No"],
    ["Free guidance", tags.has_free_guidance ? "Yes" : "No"],
    ["Testimonial", tags.is_testimonial ? "Yes" : "No"],
    ["Instructors", tags.instructor_names.join(", ")],
    ["Companies", tags.instructor_companies.join(", ")],
    ["Tools", tags.tools.join(", ")],
    ["Offer", tags.offer],
    ["Audience", tags.audience],
    ["File date", creative.class_date ? formatDay(creative.file_date) : null],
  ]
  return details.filter((detail): detail is [string, string] => Boolean(detail[1]))
}
