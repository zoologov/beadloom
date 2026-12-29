// Six leaves in two rows of three. Every source connects to every target, so
// ELK must route crossings. The pointer still needs a clear place on one line.

import { expect } from "@playwright/test";
import { twoFrames } from "./levels.js";
import { lineEnters } from "./metrics.js";
import { architectureData, openArchitecture, openEveryBox, viewer } from "./viewer.js";

/** Only the file version comes from the portal. The viewer lays out the graph as usual. */
export async function openHoverGraph(page, request) {
  const { schema_version } = await architectureData(request);
  const sources = ["left0", "left1", "left2"];
  const targets = ["right0", "right1", "right2"];
  const nodes = ["root", ...sources, ...targets].map((id) => ({
    id, label: id, kind: id === "root" ? "service" : "component", parent: "root",
    findings: [], doc_status: "fresh", lint_clean: true,
  }));
  const edges = [
    ...nodes.map(({ id }) => ({ src: id, dst: "root", kind: "part_of" })),
    ...sources.flatMap((src) => targets.map((dst) => ({ src, dst, kind: "depends_on" }))),
  ];
  const json = { schema_version, nodes, edges, layers: [] };
  await page.route("**/architecture.data.json", (route) => route.fulfill({ json }));
  await openArchitecture(page);
  await openEveryBox(page);
}

/** Keep other lines as far from the pointer as edgeMidpoint keeps the nodes. */
const CLEAR_PX = 12;

/** Aim at a single drawn edge and verify that the viewer follows that very edge. */
export async function hoverClearEdge(page) {
  const canvas = page.getByTestId("graph-canvas");
  await canvas.scrollIntoViewIfNeeded();
  await twoFrames(page);
  expect(await viewer(page, "hoveredEdges")).toEqual([]);
  expect((await viewer(page, "followed")).edges).toEqual([]);
  expect(await viewer(page, "shownEdgeLabels")).toEqual([]);
  const found = await viewer(page, "edgeMidpoint");
  expect(found, "the fixture needs a midpoint in the canvas clear of nodes").not.toBeNull();
  const [id, point] = found;
  const { x, y } = await canvas.boundingBox();
  const [cx, cy] = [point.x - x, point.y - y];
  const area = { x1: cx - CLEAR_PX, x2: cx + CLEAR_PX, y1: cy - CLEAR_PX, y2: cy + CLEAR_PX };
  const view = { zoom: await viewer(page, "zoom"), pan: await viewer(page, "pan") };
  const before = await viewer(page, "lineLooks");
  const near = before.filter((line) => lineEnters(line, area, view));
  expect(near.map((line) => line.id), "an isolated edge midpoint").toEqual([id]);

  await page.mouse.move(point.x, point.y);
  await expect.poll(() => viewer(page, "hoveredEdges")).toEqual([id]);
  await expect.poll(async () => (await viewer(page, "followed")).edges.map((line) => line.id)).toEqual([id]);
  return { id, before };
}

/** Leave the graph. The line and label should both leave the overlay. */
export async function leaveHoverGraph(page) {
  await page.mouse.move(2, 2);
  await expect.poll(async () => (await viewer(page, "followed")).edges).toEqual([]);
  expect(await viewer(page, "hoveredEdges")).toEqual([]);
  expect(await viewer(page, "shownEdgeLabels")).toEqual([]);
}
