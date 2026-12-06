import { describe, expect, it } from "vitest";
import { linePoints, polarPoint, toSvgPoints } from "./charts";

describe("polarPoint", () => {
  it("puts axis 0 straight up at full radius for the max value", () => {
    expect(polarPoint(0, 5, 5, 5, 100)).toEqual([0, -100]);
  });

  it("scales by value and clamps out-of-range values", () => {
    expect(polarPoint(0, 4, 2.5, 5, 100)).toEqual([0, -50]);
    expect(polarPoint(0, 4, 9, 5, 100)).toEqual([0, -100]);
    expect(polarPoint(0, 4, -1, 5, 100)).toEqual([0, 0]);
  });

  it("rotates clockwise through the axes", () => {
    const [x, y] = polarPoint(1, 4, 5, 5, 100); // quarter turn -> pointing right
    expect(x).toBeCloseTo(100);
    expect(y).toBeCloseTo(0);
  });
});

describe("linePoints", () => {
  it("maps 1..5 onto the box with y growing downward", () => {
    expect(linePoints([1, 5], 100, 40)).toEqual([
      [0, 40],
      [100, 0],
    ]);
  });

  it("centres a single point", () => {
    expect(linePoints([3], 100, 40)).toEqual([[50, 20]]);
  });
});

describe("helpers", () => {
  it("formats SVG points", () => {
    expect(
      toSvgPoints([
        [1, 2],
        [3.5, -4],
      ]),
    ).toBe("1,2 3.5,-4");
  });
});
