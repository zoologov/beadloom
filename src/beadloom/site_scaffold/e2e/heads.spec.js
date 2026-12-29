// A line enters its arrowhead correctly, at every zoom at which the line is drawn.
//
// An earlier viewer drew every head at one size on a run that ELK ends ten
// layout units after the line's last bend: from about zoom 0.6 down the head was
// longer than its run, so the line came into the side of it; at zoom 1 the head
// fitted with the corner rounding into its base. A line that left its head to
// another on a shared last run was drawn on to the tip, past the head's sides,
// and in another colour through it. A measure of "a straight run at least as long
// as the head", taken at zoom 1 only, passed all of it.
//
// Now a head stands on a straight line of its own: its length and half a head
// more, behind its tip, over every line that ends there. The viewer moves the
// last bend of a route back where nothing is in the way, and where it cannot, a
// head is drawn smaller, down to a smallest size, as it is where a line runs
// beside it or across its run; a line that leaves its head to another ends at
// that head's base, and a dashed line ends a dash inside its head.
//
// Every head drawn wrong fails the case, whatever is in its way. An earlier case
// only noted a head the drawing left no room for — a line that bends, crosses or
// runs beside it nearer than even the smallest head needs — and what a loop did
// wrong: Cytoscape drew a line from a node to a box that holds it as a curve
// across the box. The levels now draw a line between
// nodes only where they are readable, keep an open box's outward edges at the
// box, and route a loop like any other line; a line that leaves a node beside
// where a head arrives starts behind its base, and of two heads side by side on
// one border, too near for both at the zoom drawn, one gives way. The cases read the states the
// viewer draws: every box open as a reader's zoom opens it, from the lowest zoom
// a box stays open at, and a selection, its node's own edges on top. A followed
// line is drawn over every line that is not, and meets their heads by design.
//
// The cases run on this portal's graph, on the same graph with two edges more
// (`support/perturbedGraph.js`), which ELK lays out another way, and on an
// adopter-sized one: a rule that held on one layout of a graph once failed on
// the next when two edges were added, so each is read on two.
//
// What the cases cannot see. They read the drawn lines through the test handle
// and measure them with their own restatement of how Cytoscape draws a line and
// its head (`support/heads.js`); they compare no pixels. The definition was
// confirmed against rendered pixels when it was made: each head drawn alone, its
// ink read back, showed no ink off the head and its straight line where the
// geometry passed it. The zooms are reached with the zoom buttons, so each is
// held within half a zoom step of the one named.

import { test, expect } from "@playwright/test";
import { ADOPTER_SIZED, adopterSizedGraph } from "./support/adopterGraph.js";
import { headsOf, loopHeads, roomlessHeads, wrongHeads } from "./support/heads.js";
import { CLOSE_SHARE, READABLE_PX } from "./support/levels.js";
import { narrowestRunGap } from "./support/metrics.js";
import { withTwoMoreEdges } from "./support/perturbedGraph.js";
import { requireShape } from "./support/shape.js";
import { openThemeModules } from "./support/themeModules.js";
import { architectureData, openArchitecture, openEveryBox, viewer } from "./support/viewer.js";

/** An arrowhead's full length on screen, in pixels. */
const HEAD_PX = 6;
/** The smallest length the viewer draws an arrowhead at, in pixels, where its run has no room for the full one. */
const SMALLEST_HEAD_PX = 3;
/** The zoom step of the buttons, and the step the viewer restyles its marks at. */
const STEP = 1.25;
/** The viewer's smallest zoom (the navigation's `minZoom`): a fit held at it does not fit the canvas. */
const MIN_ZOOM = 0.02;
/** The zooms every head is read at with every box open, besides the lowest at which a box stays open (`closingZoomOf`). */
const ZOOMS = [0.545, 0.8, 1, 1.5, 2];

/**
 * The lowest zoom at which the viewer draws a node inside an open box: where its
 * smallest node stands at the share of the readable height an open box closes
 * below (`support/levels.js`). Below it every box is closed and no line between
 * nodes is drawn, so no head of one is read there.
 */
function closingZoomOf(boxes, data) {
  const parents = new Set(data.nodes.map((n) => n.parent).filter((parent, i) => parent && parent !== data.nodes[i].id));
  const leaves = data.nodes.filter((n) => !parents.has(n.id) && boxes[n.id]).map((n) => boxes[n.id].y2 - boxes[n.id].y1);
  return (CLOSE_SHARE * READABLE_PX) / Math.min(...leaves);
}
const SIZES = { head: HEAD_PX, smallest: SMALLEST_HEAD_PX, step: STEP };

for (const axis of ["vertical", "horizontal"]) {
  test(`a bend onto an almost aligned ${axis} run leaves room for the arrowhead`, async ({ page }) => {
    await openThemeModules(page);
    const measured = await page.evaluate(async (axis) => {
      const { routeIndexOf } = await import("/shared/geometry/index.js");
      const { SAME_END } = await import("/entities/graph-edges/lib/heads.js");
      const { headLengthAt } = await import("/entities/graph-edges/lib/lineMarks.js");
      const point = (across, back) => axis === "vertical" ? { x: across, y: -back } : { x: back, y: across };
      const tip = point(0, 0);
      const from = point(0, 30);
      // The other line turns ten units behind the tip. It misses the run by
      // more than a hover can reach, yet the two lines still share that run.
      function bend(gap) {
        const points = [point(20, 10), point(gap, 10), point(gap, 60)];
        const lines = routeIndexOf([{ id: "other", points }]);
        const crossing = lines.nearestCrossing(tip, from, SAME_END);
        const hovered = lines.throughPoint(point(0, 10)).length;
        const run = Math.min(30, crossing);
        const beside = lines.nearestBeside(tip, from, 40, SAME_END, 30);
        return { run, hovered, head: headLengthAt(2, { run, ...beside }) };
      }
      return [0.5, 0.6, 1, 1.01, 16].map(bend);
    }, axis);
    expect(measured.map(({ run }) => run)).toEqual([10, 10, 10, 30, 30]);
    expect(measured.map(({ hovered }) => hovered)).toEqual([1, 0, 0, 0, 0]);
    expect(measured[1].head).toBeCloseTo(10 / 1.5);
    expect(measured[4].head).toBe(HEAD_PX * 2);
  });
}

test("crowded arrivals keep the shared head before a single one, with violations still first", async ({ page }) => {
  await openThemeModules(page);
  const kept = await page.evaluate(async () => {
    const { droppedHeadsOf, crowdedHeadsOf } = await import("/entities/graph-edges/lib/heads.js");
    const arrival = (id, x) => ({ id, end: "target", tip: { x, y: 40 }, before: { x, y: 0 } });
    const ends = [arrival("a", 3), arrival("b", 0), arrival("c", 0)];
    const visible = (items) => {
      const dropped = droppedHeadsOf(items);
      const crowded = crowdedHeadsOf(items, dropped, 3, 0.5);
      return items.filter(({ id }) => !dropped.has(id + "\ntarget") && !crowded.has(id + "\ntarget")).map(({ id }) => id);
    };
    return [
      visible(ends),
      visible([...ends].reverse()),
      visible([{ ...ends[0], styleKey: "violation" }, ...ends.slice(1)]),
      visible([arrival("c", 0), arrival("b", 3), arrival("a", 6)]),
    ];
  });
  // The head in the middle gives way. The other two fit together.
  expect(kept).toEqual([["b"], ["b"], ["a"], ["c", "a"]]);
});

/** All boxes and a two-way line between each pair, in plan pixels. */
function connectedBoxes(centres, radius) {
  const boxes = centres.map(([x, y], i) => ({ id: String(i), x1: x - radius, x2: x + radius, y1: y - radius, y2: y + radius }));
  const pairs = boxes.flatMap(({ id: a }, i) =>
    boxes.slice(i + 1).map(({ id: b }) => ({ name: a + b, a, b, forward: 1, backward: 1 }))
  );
  return { boxes, pairs };
}

async function routeBoxes(page, { boxes, pairs }, frame) {
  const { routes, failed } = await page.evaluate(async (input) => {
    const { planOverview } = await import("/shared/grid-routing/overviewRoutes.js");
    const { paths, failed } = planOverview(input);
    return { routes: [...paths].map(([id, points]) => ({ id, points })), failed };
  }, { boxes, pairs, unit: 1, frame });
  expect(failed, "box order " + boxes.map((box) => box.id).join(", ")).toEqual([]);
  expect(routes).toHaveLength(pairs.length);
  return routes;
}

async function plannedRoutes(page, centres, radius, frame) {
  await openThemeModules(page);
  return routeBoxes(page, connectedBoxes(centres, radius), frame);
}

function boxOrders(boxes) {
  if (boxes.length < 2) return [boxes];
  return boxes.flatMap((first) => boxOrders(boxes.filter((box) => box !== first)).map((rest) => [first, ...rest]));
}

function bentEnds(routes) {
  return routes.filter(({ points }) => points.length > 2).flatMap(({ points }) =>
    [points, [...points].reverse()].map(([a, b]) => Math.hypot(a.x - b.x, a.y - b.y))
  );
}

for (const layout of [
  {
    name: "overlapping stems keep both boxes' bends clear of the heads in every box order",
    centres: [[90, 30], [70, 80], [125, 105]],
    frame: { x1: 0, x2: 165, y1: 0, y2: 155 },
    orders: 6,
  },
  {
    name: "a third box's halo leaves a shared final run reachable in every box order",
    centres: [[111, 79], [29, 91], [73, 32], [128, 28]],
    frame: { x1: 0, x2: 160, y1: 0, y2: 150 },
    orders: 24,
  },
]) {
  test(layout.name, async ({ page }) => {
    await openThemeModules(page);
    const { boxes, pairs } = connectedBoxes(layout.centres, 20);
    const orders = boxOrders(boxes);
    expect(orders).toHaveLength(layout.orders);
    for (const order of orders) {
      const routes = await routeBoxes(page, { boxes: order, pairs }, layout.frame);
      const runs = bentEnds(routes);
      expect(runs.length).toBeGreaterThan(0);
      expect(Math.min(...runs), "box order " + order.map((box) => box.id).join(", ")).toBeGreaterThanOrEqual(12);
      const { gap, between } = narrowestRunGap(routes, { zoom: 1, pan: { x: 0, y: 0 } });
      expect(gap, between).toBeGreaterThanOrEqual(8);
    }
  });
}

test("a bend behind a shared arrowhead leaves room for its stem and the full corner", async ({ page }) => {
  const routes = await plannedRoutes(page, [[128, 8], [168, 72], [156, 24]], 11);
  // Two short runs once met halfway across a 26 px gap, each 2 px short.
  const required = HEAD_PX * 1.5 + 6;
  const runs = bentEnds(routes);
  expect(runs.length).toBeGreaterThan(0);
  expect(Math.min(...runs)).toBeGreaterThanOrEqual(required);
});

test("parallel arrivals on tracks forced through small boxes still keep one pitch apart", async ({ page }) => {
  // Two box centres force tracks just 6 px apart. A line must leave one
  // before a parallel line can use the other alongside it.
  const routes = await plannedRoutes(page, [[124, 144], [20, 114], [180, 108]], 6);
  const { gap, between, pairs } = narrowestRunGap(routes, { zoom: 1, pan: { x: 0, y: 0 } });
  expect(pairs).toBeGreaterThan(0);
  expect(gap, between).toBeGreaterThanOrEqual(8);
});

test("inside a tight frame a shorter corner still leaves room for both arrowheads", async ({ page }) => {
  // Each leg of the only possible L is 13 px. A full corner and head need 15.
  const frame = { x1: 0, y1: 0, x2: 25, y2: 25 };
  const [{ points }] = await plannedRoutes(page, [[4, 4], [21, 21]], 4, frame);
  expect(points).toHaveLength(3);
  const [a, bend, b] = points;
  for (const end of [a, b]) expect(Math.hypot(end.x - bend.x, end.y - bend.y)).toBeGreaterThanOrEqual(HEAD_PX * 1.5);
});

const twoFrames = (page) => page.evaluate(() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done))));

/** Press the zoom buttons until the view is within half a step of `target`, or when `atLeast`, within a step above it. */
async function zoomNear(page, target, { atLeast = false } = {}) {
  for (let press = 0; press < 40; press += 1) {
    const zoom = await viewer(page, "zoom");
    const steps = Math.log(target / zoom) / Math.log(STEP);
    if (atLeast ? zoom >= target && steps > -1 : Math.abs(steps) <= 0.5 + 1e-6) break;
    await page.getByRole("button", { name: steps > 0 ? "Zoom in" : "Zoom out", exact: true }).click();
  }
  await twoFrames(page);
  return viewer(page, "zoom");
}

/** Every drawn head now and what is wrong with it. */
async function headsNow(page) {
  const view = { zoom: await viewer(page, "zoom"), pan: await viewer(page, "pan") };
  return headsOf(await viewer(page, "lineLooks"), view, SIZES);
}

/**
 * Every head now that is wrong, whatever is in its way: drawn wrong by the
 * viewer, left no room by the drawing — a line that bends, crosses or runs
 * beside it too near for even the smallest head — or wrong because of a loop.
 * Each is named with what is wrong, and with which of the three it is.
 */
async function wrongNow(page) {
  const heads = await headsNow(page);
  requireShape(heads.length > 0, "no drawn line ends in an arrowhead");
  return [...wrongHeads(heads), ...roomlessHeads(heads).map((text) => `no room: ${text}`), ...loopHeads(heads).map((text) => `loop: ${text}`)];
}

/** The node that depends on the most others. */
function busiestSource(data) {
  const counts = new Map();
  for (const edge of data.edges.filter((e) => e.kind === "depends_on")) counts.set(edge.src, (counts.get(edge.src) || 0) + 1);
  const [busiest] = [...counts].sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1))[0] || [];
  requireShape(Boolean(busiest), "no node depends on another");
  return busiest;
}

/** The served file with two edges more, laid out another way (`support/perturbedGraph.js`); the case is skipped without one. */
function perturbed(data) {
  const more = withTwoMoreEdges(data);
  requireShape(Boolean(more), "no two leaves in two other top-level boxes than a third leaf's");
  return more.data;
}

/** The graphs the heads are read on: the served one, as the browser gets it, and two made from it, served in its place. */
const GRAPHS = [
  { name: "this portal's architecture graph", served: true, tag: [], data: async (request) => architectureData(request) },
  {
    name: "this portal's architecture graph with two edges more",
    served: false,
    tag: [],
    data: async (request) => perturbed(await architectureData(request)),
  },
  {
    name: "an adopter-sized architecture graph",
    served: false,
    tag: [ADOPTER_SIZED],
    data: async (request) => adopterSizedGraph(await architectureData(request)),
  },
];

const OVERVIEW_ZOOMED_INTO = "as the overview is zoomed into, every drawn arrowhead is entered straight, whole and clear";

/**
 * Open the architecture page on `data`, served in place of the portal's file
 * (the portal's own where null), and expect every drawn head whole at each zoom
 * step from the fit up to 2: the lines the overview's router found no route for,
 * drawn along their medoid, included.
 */
async function expectWholeHeadsZoomingIn(page, data) {
  if (data) await page.route("**/architecture.data.json", (route) => route.fulfill({ json: data }));
  await openArchitecture(page);
  const found = [];
  const fit = await viewer(page, "zoom");
  for (let step = 0; step < 24; step += 1) {
    const zoom = await viewer(page, "zoom");
    if (zoom > 2 * Math.sqrt(STEP)) break;
    const wrong = await wrongNow(page);
    if (wrong.length) found.push({ zoom: Number(zoom.toFixed(3)), wrong });
    await page.getByRole("button", { name: "Zoom in", exact: true }).click();
    await twoFrames(page);
  }
  expect(fit).toBeGreaterThan(0);
  expect(found).toEqual([]);
}

for (const graph of GRAPHS) {
  test.describe(graph.name, { tag: graph.tag }, () => {
    test("with every box open, every arrowhead is entered straight, is whole and keeps clear of other lines, at every zoom from the lowest a box stays open at to 2", async ({
      page,
      request,
    }) => {
      const data = await graph.data(request);
      if (!graph.served) await page.route("**/architecture.data.json", (route) => route.fulfill({ json: data }));
      await openArchitecture(page);
      await openEveryBox(page, { edges: false });
      const closing = closingZoomOf((await viewer(page, "elkGeometry")).boxes, data);
      const zooms = [Number(closing.toFixed(3)), ...ZOOMS.filter((zoom) => zoom > closing)];
      const found = {};
      for (const zoom of zooms) {
        const reached = await zoomNear(page, zoom, { atLeast: zoom === zooms[0] });
        found[zoom] = { zoom: Number(reached.toFixed(3)), wrong: await wrongNow(page) };
      }
      expect(found).toEqual(Object.fromEntries(zooms.map((zoom) => [zoom, { zoom: found[zoom].zoom, wrong: [] }])));
    });

    test(OVERVIEW_ZOOMED_INTO, async ({ page, request }) => {
      await expectWholeHeadsZoomingIn(page, graph.served ? null : await graph.data(request));
    });

    test("with a node selected, every drawn arrowhead is entered straight, whole and clear, at the fit and up close", async ({
      page,
      request,
    }) => {
      const data = await graph.data(request);
      if (!graph.served) await page.route("**/architecture.data.json", (route) => route.fulfill({ json: data }));
      await openArchitecture(page, `?focus=${encodeURIComponent(busiestSource(data))}&depth=1`);
      await expect.poll(async () => (await viewer(page, "lineLooks")).some((look) => look.walk)).toBe(true);
      // An overview for a project whose top level does not fit the canvas is deferred (ruling 11):
      // where the fit is held at the smallest zoom, its heads are read up close only.
      const clamped = (await viewer(page, "level")).fitZoom <= MIN_ZOOM + 1e-9;
      const atFit = clamped ? [] : await wrongNow(page);
      await openEveryBox(page, { edges: false });
      const found = { atFit, upClose: {} };
      for (const zoom of [0.545, 1]) {
        await zoomNear(page, zoom);
        found.upClose[zoom] = await wrongNow(page);
      }
      expect(found).toEqual({ atFit: [], upClose: { 0.545: [], 1: [] } });
    });
  });
}

// The adopter-sized graph's shape depends on how many layer ranks the served file
// declares; the cases above draw it in this portal's. In no ranks, its clamped
// overview once left three pairs with no route inside the project's frame, drawn
// along their medoids into heads with no room, while every other count of ranks
// routed them all: so its overview is also read here in no ranks, whatever this
// portal declares.
test.describe("an adopter-sized architecture graph in no layer ranks", { tag: [ADOPTER_SIZED] }, () => {
  test(OVERVIEW_ZOOMED_INTO, async ({ page, request }) => {
    await expectWholeHeadsZoomingIn(page, adopterSizedGraph(await architectureData(request), { layerRanks: 0 }));
  });
});
