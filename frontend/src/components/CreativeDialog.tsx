import { ArrowUpRight } from "lucide-react"
import { useRef, useState } from "react"

import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogTitle,
} from "@/components/watermelon-ui/dialog"
import { thumbnailAddress, type Creative } from "@/lib/api"
import { describeDate, formatDay } from "@/lib/dates"

type Props = { openCreative: Creative | null; onClose: () => void }

export function CreativeDialog({ openCreative, onClose }: Props) {
  // Keeps the last image, so that it stays on the screen during the closing movement.
  const [creative, setCreative] = useState(openCreative)
  if (openCreative && openCreative !== creative) setCreative(openCreative)
  const openedFrom = useRef<Element>(null)

  return (
    <Dialog open={openCreative !== null} onOpenChange={(isOpen) => !isOpen && onClose()}>
      {creative && (
        <DialogContent
          // Radix gives the focus back only to its own trigger button. Here, a card opens the dialog.
          onOpenAutoFocus={() => {
            openedFrom.current = document.activeElement
          }}
          onCloseAutoFocus={() => {
            if (openedFrom.current instanceof HTMLElement) openedFrom.current.focus()
          }}
          // Short, because the page takes no clicks until the dialog is gone.
          exit={{ opacity: 0, transform: "perspective(500px) scale(0.95)", transition: { duration: 0.2 } }}
          className="max-h-[90dvh] gap-0 overflow-y-auto border-0 bg-card p-0 sm:max-w-5xl md:grid-cols-[3fr_2fr]"
        >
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
