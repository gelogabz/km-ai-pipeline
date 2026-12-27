"""Fetch the bettergov.ph directory index into data/snapshots/services.json.

The site search runs on Meilisearch at /api/search/indexes/bettergov/search.
Adapted from bootdev-projs/ai-bot/tools/fetch_index.py.
"""

from __future__ import annotations

import argparse
import json
import time
import urllib.request
from pathlib import Path

SEARCH_URL = "https://bettergov.ph/api/search/indexes/bettergov/search"
PAGE_SIZE = 100
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "snapshots" / "services.json"


def search_page(offset, limit=PAGE_SIZE):
    body = json.dumps(
        {"q": "", "limit": limit, "offset": offset, "attributesToRetrieve": ["*"]}
    ).encode()
    request = urllib.request.Request(
        SEARCH_URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "km-ai-pipeline bettergov-library refresh",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def fetch_all(max_pages=None):
    seen = {}
    offset = 0
    page = 0
    while True:
        payload = search_page(offset)
        hits = payload.get("hits", [])
        for hit in hits:
            seen[hit.get("id") or hit.get("slug")] = hit
        page += 1
        print(f"  page {page}: +{len(hits)} (total {len(seen)})")
        if len(hits) < PAGE_SIZE or (max_pages and page >= max_pages):
            break
        offset += PAGE_SIZE
        time.sleep(0.3)
    return list(seen.values())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=None, help="Maximum number of pages.")
    args = parser.parse_args(argv)
    records = fetch_all(max_pages=args.limit)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    temp = OUT.with_suffix(".json.tmp")
    temp.write_text(json.dumps(records, ensure_ascii=False, indent=1), encoding="utf-8")
    temp.replace(OUT)
    print(f"wrote {len(records)} records to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
