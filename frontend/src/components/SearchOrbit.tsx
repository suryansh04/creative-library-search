import { useLayoutEffect, useRef, useState } from "react"

import { findCardPlaces } from "@/components/CreativeCard"
import { thumbnailAddress, type Creative } from "@/lib/api"
import {
  assignSlots,
  fadeNearSearchBox,
  findAwayPose,
  findCardPose,
  findMostDistant,
  findWheelAngle,
  findWheelPose,
  mixPoses,
  moveSpring,
  SLOTS,
  type Pose,
  type Slot,
  type Spring,
  type Stage,
} from "@/lib/orbit"

// Only these images can move between the cards and the wheel. Copies of them fill the wheel.
export const MAX_MOVING_IMAGES = 24
const GATHER_STIFFNESS = 7
const SETTLE_STIFFNESS = 12
const LEAVE_STIFFNESS = 14
// The target also moves softly. Without this, the images start with a jerk.
const TARGET_STIFFNESS = 17
// The images start one after the other, from the top left of the page.
const STAGGER_SECONDS = 0.15
const ALMOST_ZERO = 0.002
const LONGEST_FRAME_SECONDS = 0.05

const MOVING_IMAGE_WIDTH_PX = 320
const COPY_WIDTH_PX = 180
const CARD_CORNER_PX = 8
const WHEEL_CORNER_PX = 14

type Tile = {
  creative: Creative
  isCopy: boolean
  slot: Slot
  /** 0 = on its card (or gone). 1 = on the wheel. */
  onWheel: Spring
  target: number
}

type Props = {
  /** The images that can move to a card. There is at least one. */
  creatives: Creative[]
  /** Where each card was on the screen when the last search started. */
  startPlaces: Map<string, DOMRect>
  isSearching: boolean
  onSettled: () => void
}

/**
 * During a search, the images shrink and join a turning wheel. After it, each image that has a
 * card grows into the place of that card, and the other images move out and fade.
 */
export function SearchOrbit({ creatives, startPlaces, isSearching, onSettled }: Props) {
  const [tiles] = useState(() => createTiles(creatives, startPlaces))
  const stageElement = useRef<HTMLDivElement>(null)
  const images = useRef<(HTMLImageElement | null)[]>([])
  const phase = useRef({ isSearching, startedAt: 0 })
  const settled = useRef(onSettled)
  const homePlaces = useRef(startPlaces)

  useLayoutEffect(() => {
    settled.current = onSettled
    homePlaces.current = startPlaces
  })

  useLayoutEffect(() => {
    phase.current = { isSearching, startedAt: performance.now() }
  }, [isSearching])

  useLayoutEffect(() => {
    const firstFrameAt = performance.now()
    let lastFrameAt = firstFrameAt
    let frame = 0

    function draw(now: number) {
      const seconds = Math.min(LONGEST_FRAME_SECONDS, Math.max(0, (now - lastFrameAt) / 1000))
      lastFrameAt = now
      const { isSearching, startedAt } = phase.current
      const secondsInPhase = (now - startedAt) / 1000
      // Read all places before the first change, so the browser calculates the layout one time.
      const stage = readStage(stageElement.current!)
      const cards = isSearching ? homePlaces.current : findCardPlaces()
      const wheelAngle = findWheelAngle(Math.max(0, now - firstFrameAt) / 1000)

      let isStill = !isSearching
      tiles.forEach((tile, index) => {
        const wheel = findWheelPose(tile.slot, wheelAngle, stage)
        const card = tile.isCopy ? undefined : cards.get(tile.creative.file_id)
        const home = card ? findCardPose(card) : findAwayPose(wheel, stage)

        const mayStart = secondsInPhase >= findDelay(card, stage)
        const stiffness = isSearching ? GATHER_STIFFNESS : card ? SETTLE_STIFFNESS : LEAVE_STIFFNESS
        const finalTarget = isSearching === mayStart ? 1 : 0
        tile.target += (finalTarget - tile.target) * (1 - Math.exp(-TARGET_STIFFNESS * seconds))
        tile.onWheel = moveSpring(tile.onWheel, tile.target, stiffness, seconds)

        const amount = tile.onWheel.value
        if (Math.abs(amount) > ALMOST_ZERO) isStill = false
        const pose = mixPoses(home, wheel, amount)
        pose.opacity *= fadeNearSearchBox(pose.y, stage)
        showTile(images.current[index]!, tile, pose, Boolean(card))
      })

      if (isStill) settled.current()
      // Do not stop here. A new search can start before React removes this component.
      frame = requestAnimationFrame(draw)
    }

    // The first frame must be ready before the browser shows the page without the cards.
    draw(firstFrameAt)
    return () => cancelAnimationFrame(frame)
  }, [tiles])

  return (
    <div ref={stageElement} aria-hidden data-search-orbit className="absolute inset-x-0 top-0">
      <div className="pointer-events-none fixed inset-0 z-10 overflow-hidden">
        {tiles.map(({ creative, isCopy }, index) => (
          <img
            key={index}
            ref={(image) => {
              images.current[index] = image
            }}
            src={thumbnailAddress(creative)}
            alt=""
            style={{ width: isCopy ? COPY_WIDTH_PX : MOVING_IMAGE_WIDTH_PX }}
            className="absolute top-0 left-0 max-w-none opacity-0 will-change-transform"
          />
        ))}
      </div>
    </div>
  )
}

function readStage(element: HTMLElement): Stage {
  return {
    // The body keeps its width when the scroll bar goes away, so the wheel does not jump.
    width: document.body.clientWidth,
    height: window.innerHeight,
    top: Math.max(0, element.getBoundingClientRect().top),
  }
}

/** The first slots, near the centre, are for the images that can move to a card. */
function createTiles(moving: Creative[], startPlaces: Map<string, DOMRect>): Tile[] {
  const startAngles = moving.map((creative, index) => {
    const place = startPlaces.get(creative.file_id)
    if (!place) return SLOTS[index].angle
    const { x, y } = findCardPose(place)
    const angle = Math.atan2(y - window.innerHeight / 2, x - window.innerWidth / 2)
    return angle < 0 ? angle + 2 * Math.PI : angle
  })
  const slotsOfImages = assignSlots(startAngles).map((slotNumber) => [SLOTS[slotNumber]])
  const tiles = moving.map((creative, index) => createTile(creative, slotsOfImages[index][0], false))

  for (const slot of SLOTS.slice(moving.length)) {
    const imageNumber = findMostDistant(slot, slotsOfImages)
    slotsOfImages[imageNumber].push(slot)
    tiles.push(createTile(moving[imageNumber], slot, true))
  }
  return tiles
}

function createTile(creative: Creative, slot: Slot, isCopy: boolean): Tile {
  return { creative, slot, isCopy, onWheel: { value: 0, speed: 0 }, target: 0 }
}

function findDelay(card: DOMRect | undefined, stage: Stage): number {
  if (!card) return 0
  const distance = (card.left + card.top) / (stage.width + stage.height)
  return Math.min(1, Math.max(0, distance)) * STAGGER_SECONDS
}

function showTile(image: HTMLImageElement, tile: Tile, pose: Pose, hasCard: boolean) {
  const scale = pose.width / (tile.isCopy ? COPY_WIDTH_PX : MOVING_IMAGE_WIDTH_PX)
  const amount = Math.min(1, Math.max(0, tile.onWheel.value))
  const corner = CARD_CORNER_PX + (WHEEL_CORNER_PX - CARD_CORNER_PX) * amount

  image.style.transform = `translate3d(${pose.x}px, ${pose.y}px, 0) translate(-50%, -50%) rotate(${pose.turn}deg) scale(${scale})`
  image.style.opacity = pose.opacity.toFixed(3)
  // The scale also makes the corners smaller. This keeps them round.
  image.style.borderRadius = `${(corner / scale).toFixed(1)}px`
  image.style.zIndex = hasCard ? "1" : "0"
}
