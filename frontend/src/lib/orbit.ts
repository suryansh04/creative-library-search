/** The position maths of the search animation. No React here. */

/** The centre of an image in the window, in pixels. `turn` is in degrees. */
export type Pose = { x: number; y: number; width: number; turn: number; opacity: number }

/** The size of the window, and the top of the part below the search box. */
export type Stage = { width: number; height: number; top: number }

export type Slot = { angle: number; radius: number; size: number }

export type Spring = { value: number; speed: number }

export const SLOT_COUNT = 42

// This angle puts points evenly around a centre, with no lines and no gaps. Sunflowers use it.
const GOLDEN_ANGLE = Math.PI * (3 - Math.sqrt(5))
// Keeps the centre empty for the text.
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

/** Gives the fixed places on the turning wheel, from the centre to the edge. */
export const SLOTS: Slot[] = Array.from({ length: SLOT_COUNT }, (_, index) => ({
  angle: (index * GOLDEN_ANGLE) % (2 * Math.PI),
  radius: Math.sqrt((index + EMPTY_CENTRE_SLOTS) / (SLOT_COUNT + EMPTY_CENTRE_SLOTS)),
  // Small size differences make the wheel look natural.
  size: 0.88 + 0.24 * ((index * 0.618) % 1),
}))

/** How far the wheel has turned. It starts fast and then slows to a constant speed. */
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
    // The images lean like the parts of a fan. They are never upside down, so you can read them.
    turn: LARGEST_LEAN * Math.cos(angle),
    // Pale near the centre, so the wheel looks deep.
    opacity: mix(0.4, 1, smoothStep((slot.radius - 0.15) / 0.35)),
  }
}

/** The place of an image that leaves: farther from the centre, smaller and invisible. */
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

/** The wheel continues to turn during the mix, so each image moves on a soft curve. */
export function mixPoses(from: Pose, to: Pose, amount: number): Pose {
  return {
    x: mix(from.x, to.x, amount),
    y: mix(from.y, to.y, amount),
    // Each step changes the size by the same ratio. The eye sees this as constant growth.
    width: from.width * (to.width / from.width) ** amount,
    turn: mix(from.turn, to.turn, amount),
    opacity: mix(from.opacity, to.opacity, amount),
  }
}

/** Makes an image invisible before it reaches the search box. */
export function fadeNearSearchBox(y: number, stage: Stage): number {
  return smoothStep((y - stage.top) / FADE_DISTANCE)
}

/**
 * Moves a spring to its target with no bounce. The speed never jumps, also if the target changes
 * during the movement. This is the exact solution, so a slow screen shows the same movement.
 */
export function moveSpring(spring: Spring, target: number, stiffness: number, seconds: number): Spring {
  const distance = spring.value - target
  const push = spring.speed + stiffness * distance
  const decay = Math.exp(-stiffness * seconds)
  return {
    value: target + (distance + push * seconds) * decay,
    speed: (spring.speed - stiffness * push * seconds) * decay,
  }
}

/**
 * Gives each start place the slot that is nearest in direction, so the images do not cross.
 * The result has one slot number for each start place.
 */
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

/** Chooses the image for a copy: the one whose nearest equal image is farthest away. */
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
