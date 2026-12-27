"""Pull fresh bettergov.ph services and guides into data/snapshots/.

    python3 scripts/refresh.py
    python3 scripts/refresh.py --skip-guides --limit 1   # quick services test
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

import fetch_services  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, help="Limit service index pages (for testing).")
    parser.add_argument("--skip-services", action="store_true")
    parser.add_argument("--skip-guides", action="store_true")
    args = parser.parse_args(argv)

    if not args.skip_services:
        print("Fetching bettergov.ph services index...")
        fetch_services.main(["--limit", str(args.limit)] if args.limit else [])

    if not args.skip_guides:
        print("Rendering bettergov.ph guides...")
        proc = subprocess.run(["node", str(SCRIPTS / "render_guides.cjs")], cwd=SCRIPTS.parent)
        if proc.returncode != 0:
            raise SystemExit(proc.returncode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
