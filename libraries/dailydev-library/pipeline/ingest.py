"""Build the normalized vault from the library's source.json spec.

A library source spec is one JSON file with two lists:

- ``topics`` — guide-like pages with slug, title, url, category, agency,
  description, date, read_minutes, steps_count, sections, and concepts.
- ``concepts`` — services, agencies, terms, or other reference entries.

Outputs:

- ``data/vault.jsonl`` — guides, guide sections, and concepts
- ``data/guides.json`` — parsed topic metadata and sections for drafting
- ``data/source-map.json`` — provenance and counts
"""

from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

POC_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = POC_ROOT / "data"
SOURCE_FILE = POC_ROOT / "source.json"


def slugify(text):
    value = re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")
    return value or "item"


def unit(uid, kind, title, text, url, source, meta=None):
    return {
        "id": uid,
        "kind": kind,
        "title": title,
        "text": " ".join(str(text or "").split()),
        "url": url,
        "source": source,
        "meta": meta or {},
    }


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not SOURCE_FILE.exists():
        raise SystemExit(f"source spec not found: {SOURCE_FILE}")
    spec = json.loads(SOURCE_FILE.read_text(encoding="utf-8"))
    topics = spec.get("topics", [])
    concepts = spec.get("concepts", [])
    if not topics:
        raise SystemExit("source.json needs at least one topic")
    if not concepts:
        raise SystemExit("source.json needs at least one concept")
    topic_slugs = [topic["slug"] for topic in topics]
    if len(topic_slugs) != len(set(topic_slugs)):
        raise SystemExit("source.json has duplicate topic slugs")

    guides = []
    units = []
    for topic in topics:
        slug = topic["slug"]
        sections = [
            {"heading": section["heading"], "text": " ".join(str(section.get("text", "")).split())}
            for section in topic.get("sections", [])
        ]
        guide = {
            "slug": slug,
            "title": topic["title"],
            "url": topic.get("url", ""),
            "agency": topic.get("agency", ""),
            "category": topic.get("category", "General"),
            "description": topic.get("description", ""),
            "last_reviewed": topic.get("date", ""),
            "read_minutes": int(topic.get("read_minutes", 0) or 0),
            "steps_count": int(topic.get("steps_count", 0) or 0),
            "persona": topic.get("persona", ""),
            "headings": [section["heading"] for section in sections],
            "sections": sections,
            "concept_slugs": topic.get("concepts", []),
        }
        guides.append(guide)
        units.append(
            unit(
                f"guide:{slug}",
                "guide",
                guide["title"],
                (
                    f"{guide['description']} Agency: {guide['agency']}. Category: {guide['category']}. "
                    f"Reviewed: {guide['last_reviewed']}. Sections: {', '.join(guide['headings'])}."
                ),
                guide["url"],
                "source.json",
                {
                    "slug": slug,
                    "agency": guide["agency"],
                    "category": guide["category"],
                    "description": guide["description"],
                    "date": guide["last_reviewed"],
                    "read_minutes": guide["read_minutes"],
                    "steps_count": guide["steps_count"],
                },
            )
        )
        for section in sections:
            units.append(
                unit(
                    f"guide-section:{slug}:{slugify(section['heading'])}",
                    "guide-section",
                    f"{guide['title']} — {section['heading']}",
                    section["text"],
                    guide["url"],
                    "source.json",
                    {
                        "guide_slug": slug,
                        "guide_title": guide["title"],
                        "heading": section["heading"],
                        "agency": guide["agency"],
                        "category": guide["category"],
                    },
                )
            )

    concept_slugs = set()
    for concept in concepts:
        slug = concept["slug"]
        if slug in concept_slugs:
            raise SystemExit(f"duplicate concept slug: {slug}")
        concept_slugs.add(slug)
        definition = concept.get("definition") or concept.get("summary") or ""
        units.append(
            unit(
                f"concept:{slug}",
                "concept",
                concept["title"],
                definition,
                concept.get("url", ""),
                "source.json",
                {
                    "slug": slug,
                    "type": concept.get("type", "Concept"),
                    "category": concept.get("category", "General"),
                    "subcategory": concept.get("subcategory", ""),
                    "official_url": concept.get("url", ""),
                },
            )
        )

    missing = [
        (topic["slug"], slug)
        for topic in topics
        for slug in topic.get("concepts", [])
        if slug not in concept_slugs
    ]
    if missing:
        raise SystemExit(f"topics reference unknown concepts: {missing[:10]}")

    with (DATA_DIR / "vault.jsonl").open("w", encoding="utf-8") as handle:
        for item in units:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")
    (DATA_DIR / "guides.json").write_text(
        json.dumps(guides, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    counts = dict(sorted(Counter(item["kind"] for item in units).items()))
    source_map = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "vault_units": len(units),
        "counts_by_kind": counts,
        "sources": [
            {
                "path": "source.json",
                "type": "normalized library source spec",
                "topics": len(topics),
                "concepts": len(concepts),
            }
        ],
    }
    (DATA_DIR / "source-map.json").write_text(
        json.dumps(source_map, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(f"vault  {len(units)} units -> data/vault.jsonl")
    print("       " + ", ".join(f"{kind}={count}" for kind, count in counts.items()))
    print(f"topics {len(topics)} parsed -> data/guides.json")


if __name__ == "__main__":
    main()
