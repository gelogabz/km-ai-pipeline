"""Pull the bettergov.ph snapshot used by ai-bot into a normalized vault.

Reads the committed ai-bot snapshot (read-only) and writes library data:

- ``vault.jsonl`` — guides, guide sections, services, offices, agencies
- ``guides.json`` — parsed guide metadata and sections for draft generation
- ``source-map.json`` — provenance and counts
- ``snapshots/`` — local copies + hashes of the raw source files
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

POC_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = POC_ROOT.parents[2]
SOURCE_DIR = WORKSPACE / "bootdev-projs" / "ai-bot" / "data"
DATA_DIR = POC_ROOT / "data"


def slugify(text):
    value = re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")
    return value or "item"


def title_case_category(value):
    return value.title().replace("& Id", "& ID")


def title_case_name(value):
    small = {"of", "and", "for", "the", "in", "on", "to", "as", "by", "at", "or", "nor", "from"}
    acronyms = {"PAG-IBIG", "SSS", "GSIS", "NBI", "BIR", "DFA", "LTO", "PSA", "DTI", "SEC", "LGU", "NHA", "HDMF", "OWWA"}
    words = []
    for index, word in enumerate(str(value or "").strip().split()):
        core = word.strip("(),.")
        upper = core.upper()
        if word.lower() in small and index > 0:
            words.append(word.lower())
        elif upper in acronyms:
            words.append(word.replace(core, "Pag-IBIG" if upper == "PAG-IBIG" else upper))
        elif len(core) >= 2 and core.isupper() and len(core) <= 5:
            words.append(word)
        else:
            words.append(word.capitalize())
    return " ".join(words)


def parse_date(text):
    raw = " ".join(text.replace("LAST REVIEWED", "").strip().split())
    try:
        return datetime.strptime(raw.title(), "%b %d, %Y").date().isoformat()
    except ValueError:
        return ""


def parse_guide(guide, raw_text):
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    start = lines.index("ALL GUIDES") + 1
    agency = lines[start]
    category_raw = lines[start + 1]
    title = lines[start + 2]
    description = lines[start + 3]

    last_reviewed = ""
    read_minutes = 0
    steps_count = 0
    toc_start = None
    for index, line in enumerate(lines[start + 4 :], start=start + 4):
        if line.startswith("LAST REVIEWED"):
            last_reviewed = parse_date(line)
        elif "MIN READ" in line:
            match = re.search(r"(\d+)\s+MIN READ", line)
            if match:
                read_minutes = int(match.group(1))
        elif "STEPS" in line:
            match = re.search(r"(\d+)\s+STEPS", line)
            if match:
                steps_count = int(match.group(1))
        elif line == "ON THIS PAGE":
            toc_start = index
            break

    headings = []
    body_start = len(lines)
    if toc_start is not None:
        cursor = toc_start + 1
        while cursor < len(lines):
            if lines[cursor] in headings:
                body_start = cursor
                break
            headings.append(lines[cursor])
            cursor += 1

    raw_sections = {heading: [] for heading in headings}
    current = None
    for line in lines[body_start:]:
        if line in raw_sections:
            current = line
        elif current:
            raw_sections[current].append(line)

    sections = []
    for heading in headings:
        content_lines = [line for line in raw_sections[heading] if line != "-"]
        sections.append(
            {
                "heading": heading,
                "text": " ".join(content_lines).strip(),
            }
        )

    return {
        "slug": guide["slug"],
        "title": guide.get("title") or title,
        "url": guide["url"],
        "agency": agency,
        "category_raw": category_raw,
        "category": title_case_category(category_raw),
        "description": description,
        "last_reviewed": last_reviewed,
        "read_minutes": read_minutes,
        "steps_count": steps_count,
        "headings": headings,
        "sections": sections,
    }


def guide_units(guides):
    guide_rows, section_rows = [], []
    for guide in guides:
        headings = ", ".join(guide["headings"])
        guide_rows.append(
            {
                "id": f"guide:{guide['slug']}",
                "kind": "guide",
                "title": guide["title"],
                "text": (
                    f"{guide['description']} Agency: {guide['agency']}. Category: {guide['category']}. "
                    f"Reviewed: {guide['last_reviewed']}. Sections: {headings}."
                ),
                "url": guide["url"],
                "source": "ai-bot/data/guides.json",
                "meta": {
                    "slug": guide["slug"],
                    "agency": guide["agency"],
                    "category": guide["category"],
                    "description": guide["description"],
                    "date": guide["last_reviewed"],
                    "read_minutes": guide["read_minutes"],
                    "steps_count": guide["steps_count"],
                },
            }
        )
        for section in guide["sections"]:
            section_rows.append(
                {
                    "id": f"guide-section:{guide['slug']}:{slugify(section['heading'])}",
                    "kind": "guide-section",
                    "title": f"{guide['title']} — {section['heading']}",
                    "text": section["text"],
                    "url": guide["url"],
                    "source": "ai-bot/data/guides.json",
                    "meta": {
                        "guide_slug": guide["slug"],
                        "guide_title": guide["title"],
                        "heading": section["heading"],
                        "agency": guide["agency"],
                        "category": guide["category"],
                    },
                }
            )
    return guide_rows + section_rows


def concept_units(records):
    out = []
    for record in records:
        kind = record.get("type")
        slug = record.get("slug") or record.get("id")
        if not slug:
            continue
        if kind == "service":
            category = (record.get("category") or {}).get("name", "")
            subcategory = (record.get("subcategory") or {}).get("name", "")
            name = title_case_name(record.get("service") or slug)
            url = record.get("url") or "https://bettergov.ph/services"
            text = f"{name}. Category: {category}. Subcategory: {subcategory}. Official link: {url}."
            out.append(
                {
                    "id": f"service:{slug}",
                    "kind": "service",
                    "title": name,
                    "text": text,
                    "url": url,
                    "source": "ai-bot/data/services.json",
                    "meta": {
                        "slug": slug,
                        "type": "Service",
                        "category": category,
                        "subcategory": subcategory,
                        "official_url": url,
                    },
                }
            )
        elif kind == "directory_item":
            name = title_case_name(record.get("name") or slug)
            officials = "; ".join(
                f"{person.get('role', '')}: {person.get('name', '')}".strip(": ")
                for person in record.get("officials", [])
            )
            parts = [f"Government office: {name}."]
            if record.get("office_type"):
                parts.append(f"Type: {record['office_type']}.")
            if officials:
                parts.append(f"Officials: {officials}.")
            for field, label in (
                ("address", "Address"),
                ("website", "Website"),
                ("email", "Email"),
                ("contact", "Contact"),
            ):
                if record.get(field):
                    parts.append(f"{label}: {record[field]}.")
            out.append(
                {
                    "id": f"office:{slug}",
                    "kind": "office",
                    "title": name,
                    "text": " ".join(parts),
                    "url": f"https://bettergov.ph/directory/{slug}",
                    "source": "ai-bot/data/services.json",
                    "meta": {
                        "slug": slug,
                        "type": "Government office",
                        "category": "Government directory",
                        "subcategory": record.get("office_type") or "Office",
                        "official_url": f"https://bettergov.ph/directory/{slug}",
                    },
                }
            )
        elif kind == "website":
            name = title_case_name(record.get("name") or slug)
            parts = [f"Government agency: {name}."]
            for field, label in (
                ("address", "Address"),
                ("website", "Website"),
                ("email", "Email"),
                ("contact", "Contact"),
                ("parent_department", "Parent department"),
            ):
                if record.get(field):
                    parts.append(f"{label}: {record[field]}.")
            website = record.get("website")
            url = f"https://{website}" if website else f"https://bettergov.ph/directory/{slug}"
            out.append(
                {
                    "id": f"agency:{slug}",
                    "kind": "agency",
                    "title": name,
                    "text": " ".join(parts),
                    "url": url,
                    "source": "ai-bot/data/services.json",
                    "meta": {
                        "slug": slug,
                        "type": "Agency",
                        "category": "Government agency",
                        "subcategory": record.get("parent_department") or "National agency",
                        "official_url": url,
                    },
                }
            )
    return out


def resolve_snapshot(source, name):
    snapshots = DATA_DIR / "snapshots"
    snapshots.mkdir(parents=True, exist_ok=True)
    target = snapshots / name
    if not target.exists():
        if not source.exists():
            raise SystemExit(
                f"bettergov snapshot not found at {target} or {source}. "
                "Run the ai-bot data tools first or restore data/snapshots/."
            )
        target.write_bytes(source.read_bytes())
    return target, hashlib.sha256(target.read_bytes()).hexdigest()


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    services_path, services_hash = resolve_snapshot(SOURCE_DIR / "services.json", "services.json")
    guides_path, guides_hash = resolve_snapshot(SOURCE_DIR / "guides.json", "guides.json")
    records = json.loads(services_path.read_text(encoding="utf-8"))
    raw_guides = json.loads(guides_path.read_text(encoding="utf-8"))
    guides = [parse_guide(guide, guide.get("text", "")) for guide in raw_guides]

    units = []
    units += guide_units(guides)
    units += concept_units(records)

    concept_slugs = [item["meta"]["slug"] for item in units if item["kind"] in ("service", "office", "agency")]
    duplicate_concepts = [slug for slug, count in Counter(concept_slugs).items() if count > 1]
    if duplicate_concepts:
        raise SystemExit(f"duplicate concept slugs: {duplicate_concepts[:10]}")

    vault_path = DATA_DIR / "vault.jsonl"
    with vault_path.open("w", encoding="utf-8") as handle:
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
                "path": str(services_path),
                "type": "bettergov.ph search index snapshot (services, offices, agencies)",
                "sha256": services_hash,
                "records": len(records),
            },
            {
                "path": str(guides_path),
                "type": "bettergov.ph rendered guides snapshot",
                "sha256": guides_hash,
                "guides": len(guides),
            },
        ],
    }
    (DATA_DIR / "source-map.json").write_text(
        json.dumps(source_map, ensure_ascii=False, indent=1), encoding="utf-8"
    )

    print(f"vault  {len(units)} units -> {vault_path.relative_to(POC_ROOT)}")
    print("       " + ", ".join(f"{kind}={count}" for kind, count in counts.items()))
    print(f"guides {len(guides)} parsed -> data/guides.json")
    print(f"snap   services {services_hash[:12]} · guides {guides_hash[:12]}")


if __name__ == "__main__":
    main()
