import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { freeze, frozen, now } from '../../src/three/clock';

let ms = 1000;
beforeEach(() => { vi.spyOn(performance, 'now').mockImplementation(() => ms); });
afterEach(() => vi.restoreAllMocks());

it('holds fight time during a hit stop, then resumes without a jump', () => {
  const start = now();
  freeze(0.06);
  ms += 30;
  expect(frozen()).toBe(true);
  expect(now()).toBeCloseTo(start);
  freeze(0.06); // a second blow mid-freeze must not extend it
  ms += 40;
  expect(frozen()).toBe(false);
  expect(now()).toBeCloseTo(start + 0.01);
  ms += 1000;
  expect(now()).toBeCloseTo(start + 1.01);
});
