// node --test prototype/web-ui/tests/adaptiveBudget.test.mjs   (Node 22.6+ strips the types of the .ts file itself)
import test from "node:test";
import assert from "node:assert/strict";
import { BudgetController, DEFAULT_BUDGET } from "../src/components/Viewer3D/adaptiveBudget.ts";

// feeds `n` windows of moving frames with a constant interval; returns the budgets seen after each window
function windows(c, dt, n, moving = true) {
  const out = [];
  for (let w = 0; w < n; w++) {
    let changed = null;
    for (let i = 0; i < DEFAULT_BUDGET.window; i++) changed = c.frame(dt, moving) ?? changed;
    out.push(c.count);
  }
  return out;
}

test("slow moving frames cut the budget down to the minimum, no further", () => {
  const c = new BudgetController(1_500_000);
  const seen = windows(c, 40, 12);
  assert.ok(seen[0] < 1_500_000);
  assert.equal(seen[seen.length - 1], DEFAULT_BUDGET.min);
});

test("frames at rest or from a stalled tab never change the budget", () => {
  const c = new BudgetController(1_000_000);
  windows(c, 80, 5, false);
  for (let i = 0; i < 300; i++) c.frame(900, true);
  assert.equal(c.count, 1_000_000);
});

test("fast frames grow the budget only after a streak, up to the maximum", () => {
  const c = new BudgetController(500_000);
  const seen = windows(c, 16.7, DEFAULT_BUDGET.streak - 1);
  assert.deepEqual(seen, [500_000, 500_000]);
  const more = windows(c, 16.7, 60);
  assert.equal(more[more.length - 1], DEFAULT_BUDGET.max);
});

test("it does not climb back above the level that was too slow (no swinging)", () => {
  const c = new BudgetController(2_000_000);
  windows(c, 40, 1);                       // 2.0 M too slow at 40 ms -> times 20 / 40 = 1.0 M
  assert.equal(c.count, 1_000_000);
  const seen = windows(c, 16.7, 40);       // plenty of headroom afterwards
  assert.ok(Math.max(...seen) <= 2_000_000 * DEFAULT_BUDGET.ceilingFraction + 1);
});

test("in between (neither slow nor fast) leaves the budget alone and resets the streak", () => {
  const c = new BudgetController(800_000);
  windows(c, 16.7, DEFAULT_BUDGET.streak - 1);
  windows(c, 22, 1);
  windows(c, 16.7, DEFAULT_BUDGET.streak - 1);
  assert.equal(c.count, 800_000);
});

test("a very slow frame cuts harder than a slightly slow one, within the limits", () => {
  const slow = new BudgetController(2_000_000);
  windows(slow, 60, 1);                    // 20 / 60 is below minCut: halve
  assert.equal(slow.count, 1_000_000);
  const slight = new BudgetController(2_000_000);
  windows(slight, 28, 1);                  // 20 / 28 = 0.71
  assert.ok(Math.abs(slight.count - 2_000_000 * (20 / 28)) < 1e-6);
});

test("a cut happens within one window of frames (about 0.6 s of dragging at 50 ms)", () => {
  const c = new BudgetController(1_500_000);
  let changedAt = -1;
  for (let i = 1; i <= 40 && changedAt < 0; i++) if (c.frame(50, true) !== null) changedAt = i;
  assert.equal(changedAt, DEFAULT_BUDGET.window);
});

// R-201: at 150 ms per frame 12 frames would be 1.8 s per decision; the window also closes after about 600 ms of moving frames
test("very slow frames are acted on after about 600 ms, not after 12 frames", () => {
  const c = new BudgetController(1_500_000);
  let changedAt = -1;
  for (let i = 1; i <= 40 && changedAt < 0; i++) if (c.frame(150, true) !== null) changedAt = i;
  assert.equal(changedAt, 4);              // 4 x 150 ms = 600 ms
  assert.ok(c.count < 1_500_000);
});

test("a decision never rests on fewer than minSamples frames", () => {
  const c = new BudgetController(1_500_000);
  assert.equal(c.frame(250, true), null);  // 250 ms
  assert.equal(c.frame(250, true), null);  // 500 ms, only 2 frames
  assert.notEqual(c.frame(250, true), null);   // third frame: 750 ms and 3 samples
});

test("windowMs 0 counts frames only, as before R-201", () => {
  const c = new BudgetController(1_500_000, { windowMs: 0 });
  let changedAt = -1;
  for (let i = 1; i <= 40 && changedAt < 0; i++) if (c.frame(150, true) !== null) changedAt = i;
  assert.equal(changedAt, DEFAULT_BUDGET.window);
});

test("the time bound does not change fast or slightly slow frames (a window is still 12 frames up to 50 ms)", () => {
  const c = new BudgetController(800_000);
  for (let i = 0; i < DEFAULT_BUDGET.window - 1; i++) assert.equal(c.frame(30, true), null);   // 11 x 30 ms = 330 ms
  assert.notEqual(c.frame(30, true), null);                                                    // 12th: 360 ms, cut (30 > slowMs)
});

test("atMin / atMax tell when the level is at a limit", () => {
  const c = new BudgetController(1_000_000, { min: 500_000, max: 2_000_000 });
  assert.equal(c.atMin, false);
  windows(c, 40, 3);
  assert.equal(c.atMin, true);
  const d = new BudgetController(1_000_000, { min: 500_000, max: 2_000_000 });
  windows(d, 16.7, 40);
  assert.equal(d.atMax, true);
});

test("the start value is kept inside [min, max]", () => {
  assert.equal(new BudgetController(1).count, DEFAULT_BUDGET.min);
  assert.equal(new BudgetController(1e9).count, DEFAULT_BUDGET.max);
});
