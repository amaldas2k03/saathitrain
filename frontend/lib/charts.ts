/** Pure geometry for the hand-rolled SVG charts (kept separate so it can be unit-tested). */

export type Point = [number, number];

/** Point on axis `i` of `n` (axis 0 points straight up), at `value / max` of `radius`. */
export function polarPoint(i: number, n: number, value: number, max: number, radius: number): Point {
  const angle = -Math.PI / 2 + (i * 2 * Math.PI) / n;
  const r = (Math.max(0, Math.min(value, max)) / max) * radius;
  return [round(r * Math.cos(angle)), round(r * Math.sin(angle))];
}

export const toSvgPoints = (pts: Point[]) => pts.map(([x, y]) => `${x},${y}`).join(" ");

/** Map values on a [min, max] scale into a width x height box (y grows downward in SVG). */
export function linePoints(
  values: number[],
  width: number,
  height: number,
  min = 1,
  max = 5,
): Point[] {
  const step = values.length > 1 ? width / (values.length - 1) : 0;
  return values.map((v, i) => [
    round(values.length > 1 ? i * step : width / 2),
    round(height - ((v - min) / (max - min)) * height),
  ]);
}

export const mean = (xs: number[]) =>
  xs.length ? round(xs.reduce((a, b) => a + b, 0) / xs.length) : null;

const round = (x: number) => Math.round(x * 100) / 100;
