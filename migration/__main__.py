"""Print a redacted offline preview. Applying requires an operator, never a CLI flag."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from beadloom.application.work.project_model import Outcome

from .assignments import Hold
from .inventory import Recipe, Rule, preview
from .storage import MigrationError, unique_fields


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["preview"])
    parser.add_argument(
        "--source", type=Path, required=True, help="Complete isolated repository copy"
    )
    parser.add_argument(
        "--recipe", type=Path, required=True, help="External JSON conversion decisions"
    )
    args = parser.parse_args()
    try:
        doc = json.loads(args.recipe.read_bytes(), object_pairs_hook=unique_fields)
        if set(doc) - {
            "project",
            "old_epoch",
            "home",
            "old_home",
            "rules",
            "outcomes",
            "rewrite",
            "supplements",
            "issue_pairs",
            "replacements",
            "active_preimages",
            "backlog",
            "holds",
            "tracker_project_id",
            "retain",
        }:
            raise MigrationError("unknown_recipe_field")
        doc["outcomes"] = tuple(Outcome(**v) for v in doc["outcomes"])
        doc["rules"] = tuple(Rule(**v) for v in doc.get("rules", []))
        doc["holds"] = tuple(Hold(**v) for v in doc.get("holds", []))
        for name in (
            "supplements",
            "issue_pairs",
            "replacements",
            "active_preimages",
            "backlog",
            "retain",
        ):
            doc[name] = tuple(tuple(v) for v in doc.get(name, []))
        doc["rewrite"] = tuple(doc.get("rewrite", []))
        result = preview(args.source.absolute(), Recipe(**doc))
        sys.stdout.write(json.dumps(result.report(), indent=2, ensure_ascii=False) + "\n")
        return 1 if result.blockers else 0
    except (OSError, ValueError, TypeError, KeyError, MigrationError) as exc:
        sys.stdout.write(
            json.dumps(
                {"error": str(exc) if isinstance(exc, MigrationError) else type(exc).__name__}
            )
            + "\n"
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
