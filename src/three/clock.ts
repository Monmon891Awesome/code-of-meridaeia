// The fight's animation clock. Every rig and timed cue reads now(), so a
// single freeze() holds both fighters and everything queued behind the blow.
let lost = 0;
let from = 0;
let length = 0;

export const realNow = () => performance.now() / 1000;

/** True while a hit stop is holding the fighters still. */
export const frozen = () => length > 0 && realNow() < from + length;

/** Seconds of fight time: stands still during a hit stop, then carries on without a jump. */
export function now() {
  if (frozen()) return from - lost;
  if (length) { lost += length; length = 0; }
  return realNow() - lost;
}

/** Hit stop: hold the fighters for a moment so a blow feels heavy. */
export function freeze(seconds: number) {
  now(); // settle any finished freeze first
  if (length) return;
  from = realNow();
  length = seconds;
}

/** Length of each hit stop, in seconds. Kept short so it reads as weight, not lag. */
export const HIT_STOP = { normal: 0.055, heavy: 0.09 };
