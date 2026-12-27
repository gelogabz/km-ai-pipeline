"""Refresh source.json from an upstream source.

The generated stub validates the local spec and exits cleanly. Replace it with
a source adapter that fetches fresh topics/concepts when one exists.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source.json"


def main():
    if not SOURCE.exists():
        raise SystemExit(f"source spec not found: {SOURCE}")
    spec = json.loads(SOURCE.read_text(encoding="utf-8"))
    topics = spec.get("topics", [])
    concepts = spec.get("concepts", [])
    print(
        f"source.json is local: {len(topics)} topic(s), {len(concepts)} concept(s). "
        "Add an upstream adapter in scripts/refresh.py to pull fresh data."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
