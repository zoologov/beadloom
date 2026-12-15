// beadloom:component=site-graph-edges
// The edge kinds the viewer draws, how each one looks, and the legend they make.
//
// `part_of` is not drawn as a line: it is the nesting of a node inside its
// container's box. Every other kind has one line style, so a reader tells them
// apart without colour, and one tone, a theme token the stylesheet resolves.
// Every line has one weight: kinds differ by colour and dash, never by width. A
// line at rest takes a share of its tone over the background (`strength`): an
// import is a light neutral, other kinds most of their tone, and a `depends_on`
// edge the layer rule judged against the declared direction is a violation,
// drawn dashed in the full danger colour, whatever else it is. A dash pattern is
// in pixels on screen, so it reads the same at every zoom.
//
// The legend is derived from the lines drawn at the level on the canvas now
// (`legendKeysOf`), the map's aggregated lines among them by the style they are
// drawn in, so it names every style the canvas shows there and no other. A line
// of the map's that carries edges of one style is drawn in that style's dash; one
// that carries several is drawn solid, in the style it carries most, and the
// legend names such a line with an entry of its own while one is drawn (the
// owner's ruling, 2026-10-10): one entry per colour such lines are drawn in, its
// sample solid in that colour, "several kinds, mostly …" (`severalKindsOf`), so
// every colour on the canvas has a sample (the owner's ruling, 2026-10-11).
//
// A contract edge of the landscape is drawn by its look — healthy, drifting,
// broken or neutral — rather than by its kind, because on that map the health
// of a contract is what the reader looks for.
//
// A `depends_on` edge only test files import through (`from_tests: true` in the
// data file, BDL-UX #338) is a test edge: drawn in a style of its own, a short
// dash in a light cyan, with a legend entry and a card title of its own, so a
// test's import is never read as the code's. A test edge the layer rule judged
// against the declared direction is still drawn as a violation: the finding is
// the rule's, and tests are judged unless a rule excludes them.

/** The containment kind: drawn as nesting, never as a line. */
export const CONTAINMENT_KIND = "part_of";

/** The key of the violation style in the legend and on the canvas. */
export const VIOLATION_KEY = "violation";

/** The key of the test-edge style: a `depends_on` edge only tests import through. */
export const TEST_EDGE_KEY = "from_tests";

/** The kinds drawn as a line, in the order a card lists them. */
export const DRAWN_KINDS = Object.freeze(["depends_on", "uses", "consumes", "produces"]);

/** The style key of a contract edge's look (`healthy`, `drift`, `broken` or `neutral`). */
export function contractStyleKey(look) {
  return `contract-${look}`;
}

/** How much of its tone a line of an import takes at rest: a light neutral the other kinds stand out from. */
const IMPORT_STRENGTH = 0.4;
/** How much of its tone a line of any other kind takes at rest. */
const KIND_STRENGTH = 0.82;
/** A line that reports a problem is drawn in its full tone. */
const PROBLEM_STRENGTH = 1;

/** The dash pattern a dotted line is drawn with, in pixels on screen: a dot and a gap. */
export const DOT_PATTERN = Object.freeze([1.5, 2.5]);

/**
 * Each drawn kind: its label, legend text, line style, dash pattern (pixels on
 * screen), arrow, tone and the share of the tone it takes at rest, and how the
 * card titles its edges out of a node and into it.
 */
export const EDGE_STYLES = {
  depends_on: {
    label: "depends on",
    legend: "depends on (an import)",
    outgoing: "Depends on",
    incoming: "Depended on by",
    line: "solid",
    arrow: "triangle",
    tone: "text1",
    strength: IMPORT_STRENGTH,
  },
  uses: {
    label: "uses",
    legend: "uses at runtime (declared)",
    outgoing: "Uses at runtime (declared)",
    incoming: "Used at runtime by (declared)",
    line: "dotted",
    arrow: "vee",
    tone: "indigo",
    strength: KIND_STRENGTH,
  },
  consumes: {
    label: "consumes",
    legend: "consumes a contract",
    outgoing: "Consumes",
    incoming: "Consumed by",
    line: "dashed",
    dash: [6, 3],
    arrow: "triangle",
    tone: "green",
    strength: KIND_STRENGTH,
  },
  produces: {
    label: "produces",
    legend: "produces a contract",
    outgoing: "Produces",
    incoming: "Produced by",
    line: "dashed",
    dash: [2, 3],
    arrow: "triangle",
    tone: "purple",
    strength: KIND_STRENGTH,
  },
  [TEST_EDGE_KEY]: {
    label: "depends on, from tests",
    legend: "depends on, from tests only (an import in a test)",
    outgoing: "Depends on, in its tests",
    incoming: "Depended on by the tests of",
    line: "dashed",
    dash: [3, 4],
    arrow: "triangle",
    tone: "cyan",
    strength: IMPORT_STRENGTH,
  },
  [VIOLATION_KEY]: {
    label: "depends on, against the layers",
    legend: "violation: depends on against the declared layers",
    line: "dashed",
    dash: [8, 4],
    arrow: "triangle",
    tone: "danger",
    strength: PROBLEM_STRENGTH,
  },
  [contractStyleKey("healthy")]: {
    label: "contract, healthy",
    legend: "contract, healthy",
    line: "solid",
    arrow: "triangle",
    tone: "green",
    strength: KIND_STRENGTH,
  },
  [contractStyleKey("drift")]: {
    label: "contract, drifting",
    legend: "contract, drifting",
    line: "dashed",
    dash: [6, 3],
    arrow: "triangle",
    tone: "warning",
    strength: KIND_STRENGTH,
  },
  [contractStyleKey("broken")]: {
    label: "contract, broken",
    legend: "contract, broken",
    line: "dashed",
    dash: [8, 4],
    arrow: "triangle",
    tone: "danger",
    strength: PROBLEM_STRENGTH,
  },
  [contractStyleKey("neutral")]: {
    label: "contract, neutral",
    legend: "contract, neutral (external, expected, dead or unmapped)",
    line: "dotted",
    arrow: "triangle",
    tone: "gray",
    strength: KIND_STRENGTH,
  },
};

/**
 * The look of a line of the map's that carries edges of several styles, the
 * style `key` most: drawn solid, in that style's colour and arrowhead, and named
 * in the legend by what it carries most.
 */
export function severalKindsOf(key) {
  const look = EDGE_STYLES[key];
  // A line that carries a violation is drawn in the violation's look whatever else it carries most (`aggregateElements.js`).
  const says = key === VIOLATION_KEY ? "several kinds, one of them a violation" : `several kinds, mostly ${look.legend.replace(/ \(.*\)$/, "")}`;
  return Object.freeze({ ...look, legend: says, line: "solid" });
}

/** The dash pattern of a look, in pixels on screen: none for a solid line. */
export function dashOf(look) {
  if (look.line === "dotted") return DOT_PATTERN;
  return look.line === "dashed" ? look.dash : [];
}

/** Whether an edge of this kind is drawn as a line. */
export function isDrawnKind(kind) {
  return DRAWN_KINDS.includes(kind);
}

/** Whether a data-file edge is a violation of the layer rule. */
export function isViolation(edge) {
  return edge.kind === "depends_on" && edge.violation === true;
}

/** Whether a data-file edge is a test edge: a `depends_on` only tests import through. */
export function isTestEdge(edge) {
  return edge.kind === "depends_on" && edge.from_tests === true;
}

/** The style key an edge is drawn with: a contract's look, else the violation style, else the test edge's, else its kind. */
export function styleKeyOf(edge) {
  if (edge.look && Object.hasOwn(EDGE_STYLES, contractStyleKey(edge.look))) {
    return contractStyleKey(edge.look);
  }
  if (isViolation(edge)) return VIOLATION_KEY;
  return isTestEdge(edge) ? TEST_EDGE_KEY : edge.kind;
}

/** The group a node's card lists an edge under: the test edge's, else its kind's. */
export function cardGroupOf(edge) {
  return isTestEdge(edge) ? TEST_EDGE_KEY : edge.kind;
}

/** The groups a card lists, in order: each drawn kind, the test edges after the imports. */
export const CARD_GROUPS = Object.freeze(["depends_on", TEST_EDGE_KEY, "uses", "consumes", "produces"]);

/** The legend keys of the lines drawn now, from the style key each is drawn in: each style once, sorted. */
export function legendKeysOf(styleKeys) {
  return [...new Set([...styleKeys].filter((key) => Object.hasOwn(EDGE_STYLES, key)))].sort();
}
