# AsyncAPI (component)

Internal building block of the graph domain.

**Source:** `src/beadloom/graph/asyncapi.py`

---

## Overview

The AsyncAPI payload-schema adapter (BDL-060 S3, G1b). It extracts the message
**payload JSON-Schema** out of an AsyncAPI document into the same internal
minimal-JSON-Schema body the `amqp_body` component reasons over. It does NOT model
AsyncAPI itself — operations, bindings, servers and the like are out of scope.

Both AsyncAPI layouts are handled:

- **2.x** — `channels.<channel>.{publish,subscribe}.message.payload`;
- **3.x** — `channels.<channel>.messages.<message>.payload`, with a one-hop local
  `$ref` into `components.messages` resolved.

## Wiring status

The adapter is an unwired building block. No code path calls it: nothing under
`src/` imports `beadloom.graph.asyncapi`, and its only callers are its two unit test
files. The loader reads no AsyncAPI document. A contract's `body_from:` key is
carried into the export unread, so a contract that points at an AsyncAPI document
exports no `body` and federates on the name-level AMQP verdict. The strict body
diff compares bodies only when both sides declare them inline as `body:`. Wiring
the adapter is the work of `beadloom-g79p`.

## Public surface

- `extract_payload_body(document, channel=None) -> dict | None` — parse the raw
  AsyncAPI text (YAML or JSON) and return the selected channel's message payload
  as a plain JSON-Schema dict (the internal body shape), or `None` when there is
  no extractable payload. When `channel` is `None`, the first declared channel is
  used.

## Optional dependency / honest degradation

AsyncAPI docs are YAML or JSON, both read by the core `yaml.safe_load` (JSON is a
YAML subset), so this needs **no optional extra**. An unparseable/empty/
payload-less doc — or a foreign/remote `$ref` that would require a network fetch —
degrades honestly to `None` and never to a fabricated body (the DATA-STRICTNESS
invariant).
