// x and y are the centre of the image in pixels, turn is in degrees.
export type Pose = { x: number; y: number; width: number; turn: number; opacity: number }

// top is where the space below the search box starts.
export type Stage = { width: number; height: number; top: number }

export type Slot = { angle: number; radius: number; size: number }

export type Spring = { value: number; speed: number }

export const SLOT_COUNT = 42

// The angle sunflowers use for their seeds. It spreads points evenly, with no visible lines.
const GOLDEN_ANGLE = Math.PI * (3 - Math.sqrt(5))
// Leaves room in the middle for the text.
const EMPTY_CENTRE_SLOTS = 2.5

const SPIN_SPEED = 0.3
const START_BOOST = 1.1
const BOOST_SECONDS = 0.6

const SMALLEST_WIDTH = 66
const LARGEST_WIDTH = 150
const FULL_SIZE_RADIUS = 950
const LARGEST_LEAN = 20
const AWAY_DISTANCE = 1.3
const FADE_DISTANCE = 100

export const SLOTS: Slot[] = Array.from({ length: SLOT_COUNT }, (_, index) => ({
  angle: (index * GOLDEN_ANGLE) % (2 * Math.PI),
  radius: Math.sqrt((index + EMPTY_CENTRE_SLOTS) / (SLOT_COUNT + EMPTY_CENTRE_SLOTS)),
  // Slightly different sizes look more natural.
  size: 0.88 + 0.24 * ((index * 0.618) % 1),
}))

// Starts fast, then settles into a steady spin.
export function findWheelAngle(seconds: number): number {
  return SPIN_SPEED * seconds + START_BOOST * BOOST_SECONDS * (1 - Math.exp(-seconds / BOOST_SECONDS))
}

export function findWheelPose(slot: Slot, wheelAngle: number, stage: Stage): Pose {
  const wheelRadius = 0.47 * Math.hypot(stage.width, stage.height - stage.top)
  const angle = slot.angle + wheelAngle
  return {
    x: stage.width / 2 + slot.radius * wheelRadius * Math.cos(angle),
    y: (stage.top + stage.height) / 2 + slot.radius * wheelRadius * Math.sin(angle),
    width:
      mix(SMALLEST_WIDTH, LARGEST_WIDTH, slot.radius) *
      slot.size *
      limit(wheelRadius / FULL_SIZE_RADIUS, 0.5, 1),
    // Lean like a fan, but never upside down.
    turn: LARGEST_LEAN * Math.cos(angle),
    // Paler near the centre, for some depth.
    opacity: mix(0.4, 1, smoothStep((slot.radius - 0.15) / 0.35)),
  }
}

export function findAwayPose(pose: Pose, stage: Stage): Pose {
  return {
    ...pose,
    x: mix(stage.width / 2, pose.x, AWAY_DISTANCE),
    y: mix((stage.top + stage.height) / 2, pose.y, AWAY_DISTANCE),
    width: pose.width * 0.7,
    opacity: 0,
  }
}

export function findCardPose(card: DOMRect): Pose {
  return {
    x: card.left + card.width / 2,
    y: card.top + card.height / 2,
    width: card.width,
    turn: 0,
    opacity: 1,
  }
}

export function mixPoses(from: Pose, to: Pose, amount: number): Pose {
  return {
    x: mix(from.x, to.x, amount),
    y: mix(from.y, to.y, amount),
    // Growing by the same ratio each step looks smoother than growing by the same amount.
    width: from.width * (to.width / from.width) ** amount,
    turn: mix(from.turn, to.turn, amount),
    opacity: mix(from.opacity, to.opacity, amount),
  }
}

export function fadeNearSearchBox(y: number, stage: Stage): number {
  return smoothStep((y - stage.top) / FADE_DISTANCE)
}

// A spring with no bounce. Solved exactly, so it looks the same at any frame rate.
export function moveSpring(spring: Spring, target: number, stiffness: number, seconds: number): Spring {
  const distance = spring.value - target
  const push = spring.speed + stiffness * distance
  const decay = Math.exp(-stiffness * seconds)
  return {
    value: target + (distance + push * seconds) * decay,
    speed: (spring.speed - stiffness * push * seconds) * decay,
  }
}

// Pairs images and slots in order of angle, so the images don't cross on the way.
export function assignSlots(startAngles: number[]): number[] {
  const sortByAngle = (angles: number[]) =>
    angles.map((_, index) => index).sort((a, b) => angles[a] - angles[b])
  const slots = sortByAngle(SLOTS.slice(0, startAngles.length).map((slot) => slot.angle))
  const assigned: number[] = []
  sortByAngle(startAngles).forEach((place, order) => {
    assigned[place] = slots[order]
  })
  return assigned
}

// Picks the image whose copies are furthest away, so equal images never sit together.
export function findMostDistant(slot: Slot, slotsOfImages: Slot[][]): number {
  const distances = slotsOfImages.map((slots) =>
    Math.min(...slots.map((other) => findDistance(slot, other))),
  )
  return distances.indexOf(Math.max(...distances))
}

function findDistance(a: Slot, b: Slot): number {
  return Math.hypot(
    a.radius * Math.cos(a.angle) - b.radius * Math.cos(b.angle),
    a.radius * Math.sin(a.angle) - b.radius * Math.sin(b.angle),
  )
}

const mix = (start: number, end: number, amount: number) => start + (end - start) * amount

const limit = (value: number, lowest: number, highest: number) =>
  Math.min(highest, Math.max(lowest, value))

function smoothStep(value: number): number {
  const amount = limit(value, 0, 1)
  return amount * amount * (3 - 2 * amount)
}
