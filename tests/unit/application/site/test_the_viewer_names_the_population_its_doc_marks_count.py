"""The viewer's doc words name the population the portal counts (BDL-083 S4, ``beadloom-3tnn``).

The owner's ruling of 2026-10-20 on BDL-UX #362 (``beadloom-r9t5``): no surface prints a bare
"stale docs", each names its population, and a verdict read from the index carries
``recorded``. The ruling handed the viewer's two "stale docs" words on, and they are held here.

- The legend names the node mark, which the architecture data sets for a node whose pair is
  recorded stale OR missing (``architecture_view._doc_status``): the population of the overview
  line, ``N recorded pair(s) not fresh (S stale, M missing)``, built by ``UnfreshCount``.
- The impact list names a doc whose worst pair is recorded stale (a missing one is "docs not
  checked"): the population ``StaleCount.of_pairs`` names ``N recorded stale pair(s)``.

Each word is that phrase without its number, so a change to the phrase fails here rather than
leaving the viewer with a third wording. The scaffold ships as text, so its text is read.
"""

from __future__ import annotations

import re

from beadloom.infrastructure.repository import StaleCount, UnfreshCount
from tests.support.repository_root import REPO_ROOT

_NODE_MODEL = (
    REPO_ROOT
    / "src"
    / "beadloom"
    / "site_scaffold"
    / ".vitepress"
    / "theme"
    / "entities"
    / "graph-nodes"
    / "model"
    / "node.js"
)


def _source() -> str:
    return _NODE_MODEL.read_text(encoding="utf-8")


def _stale_legend() -> str:
    match = re.search(r'\bstale: Object\.freeze\(\{[^}]*legend: "([^"]+)"', _source())
    assert match is not None, "node.js declares no legend for the stale status"
    return match.group(1)


def _stale_risk() -> str:
    match = re.search(r'\bstaleDocs: "([^"]+)"', _source())
    assert match is not None, "node.js declares no risk phrase for a stale doc"
    return match.group(1)


def _singular(phrase: str) -> str:
    """``1 recorded pair(s) not fresh`` -> ``recorded pair not fresh``: the words, one of them."""
    return phrase.removeprefix("1 ").replace("(s)", "")


def test_the_legend_is_the_overview_lines_words_for_one_pair() -> None:
    overview = UnfreshCount(stale=1, missing=0, recorded=True).phrase.split(" (")[0]

    assert _stale_legend() == _singular(overview) == "recorded pair not fresh"


def test_the_impact_risk_is_the_stale_pair_counts_words_for_one_pair() -> None:
    count = StaleCount.of_pairs(1, recorded=True).phrase

    assert _stale_risk() == _singular(count) == "recorded stale pair"


def test_no_string_in_the_node_model_says_stale_docs() -> None:
    assert '"stale docs"' not in _source()
