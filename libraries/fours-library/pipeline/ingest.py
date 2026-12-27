"""Pull the glossary data into one normalized vault.

Sources are read-only. Outputs land in ``data/``:

- ``vault.jsonl`` — one searchable unit per line (term, path, walkthrough step, update, link)
- ``source-map.json`` — provenance and counts
- ``snapshots/glossary.json`` — raw glossary snapshot for future diff runs

Existing LMS course modules are intentionally not ingested. Each update gets
its own generated learning path and quiz.
"""

from __future__ import annotations

import hashlib
import html
import json
import re
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

POC_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = POC_ROOT.parents[2]
GLOSSARY_DIR = WORKSPACE / "marketplaceglossary-prototype-gelobaring"
DATA_DIR = POC_ROOT / "data"

GLOSSARY_SITE = "https://gelogabz.github.io/marketplaceglossary-prototype-gelobaring"
_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")


def plain_html(text):
    if not text:
        return ""
    text = re.sub(r"<(br|/p|/li|/div|/h[1-6])[^>]*>", " ", text, flags=re.I)
    text = _TAG_RE.sub(" ", text)
    text = html.unescape(text)
    return _WS_RE.sub(" ", text).strip()


def slugify(text):
    text = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return text or "section"


def term_slug(name):
    """Same rule as the glossary's app/render.js slug()."""
    return re.sub(r"\s+", "-", name.lower().replace("(", "").replace(")", ""))


def unit(uid, kind, title, text, url, source, meta=None):
    return {
        "id": uid,
        "kind": kind,
        "title": title,
        "text": _WS_RE.sub(" ", text).strip(),
        "url": url,
        "source": source,
        "meta": meta or {},
    }


def export_glossary(glossary_dir=GLOSSARY_DIR):
    script = Path(__file__).with_name("export_js.mjs")
    proc = subprocess.run(
        ["node", str(script), str(glossary_dir)],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(proc.stdout)


def term_units(terms):
    out = []
    for term in terms:
        slug = term_slug(term["name"])
        definition = plain_html(term.get("def", ""))
        parts = [definition]
        uses = [plain_html(item) for item in term.get("useCases", []) if item]
        if uses:
            parts.append("Use cases: " + "; ".join(uses))
        context = [plain_html(item) for item in term.get("context", []) if item]
        if context:
            parts.append("Context: " + "; ".join(context))
        if term.get("alias"):
            parts.append("Related: " + plain_html(term["alias"]))
        out.append(
            unit(
                f"term:{slug}",
                "term",
                term["name"],
                ". ".join(part.rstrip(".") for part in parts) + ".",
                f"{GLOSSARY_SITE}/#term-{slug}",
                "marketplaceglossary/data/terms.js",
                {
                    "slug": slug,
                    "def": definition,
                    "tags": term.get("tags", []),
                    "category": term.get("category", ""),
                    "difficulty": term.get("difficulty", ""),
                    "whoFor": term.get("whoFor", []),
                    "source_url": term.get("source", ""),
                },
            )
        )
    return out


def path_units(paths):
    out = []
    for path in paths:
        slug = path["slug"]
        steps = []
        lines = [path.get("description", "")]
        for index, step in enumerate(path.get("steps", []), start=1):
            steps.append(
                {"name": step.get("name", ""), "slug": step.get("slug", ""), "why": step.get("why", "")}
            )
            lines.append(f"Step {index}: {step.get('name', '')} — {step.get('why', '')}")
        out.append(
            unit(
                f"path:{slug}",
                "path",
                path.get("title", slug),
                " ".join(lines),
                f"{GLOSSARY_SITE}/learning-paths/path.html?p={slug}",
                "marketplaceglossary/data/learning-paths.js",
                {
                    "slug": slug,
                    "category": path.get("category", ""),
                    "level": path.get("level", ""),
                    "description": path.get("description", ""),
                    "steps": steps,
                },
            )
        )
    return out


def walkthrough_units(walkthroughs):
    out = []
    for guide in walkthroughs:
        slug = guide["slug"]
        url = guide.get("sourceUrl") or f"{GLOSSARY_SITE}/walkthroughs/walkthrough.html?w={slug}"
        meta_base = {
            "slug": slug,
            "category": guide.get("category", ""),
            "status": guide.get("status", ""),
            "source_url": guide.get("sourceUrl", ""),
        }
        out.append(
            unit(
                f"walkthrough:{slug}:overview",
                "walkthrough",
                guide.get("title", slug),
                f"{guide.get('description', '')} Estimated: {guide.get('estimated', '')}.",
                url,
                "marketplaceglossary/data/walkthroughs.js",
                {**meta_base, "step": 0},
            )
        )
        for index, step in enumerate(guide.get("steps", []), start=1):
            checks = step.get("checks") or []
            text = f"{step.get('title', '')}. {step.get('body', '')}"
            if checks:
                text += " Before moving on: " + "; ".join(checks)
            out.append(
                unit(
                    f"walkthrough:{slug}:step-{index}",
                    "walkthrough",
                    f"{guide.get('title', slug)} — {step.get('title', 'Step ' + str(index))}",
                    plain_html(text),
                    url,
                    "marketplaceglossary/data/walkthroughs.js",
                    {**meta_base, "step": index},
                )
            )
    return out


def update_units(updates):
    out = []
    for item in updates:
        out.append(
            unit(
                f"update:{item['id']}",
                "update",
                item.get("title", item["id"]),
                f"{item.get('summary', '')} Platform: {item.get('platform', '')}. Date: {item.get('date', '')}. Type: {item.get('type', '')}. Impact: {item.get('impact', '')}.",
                item.get("sourceUrl", ""),
                "marketplaceglossary/data/whats-new.js",
                {
                    "id": item["id"],
                    "platform": item.get("platform", ""),
                    "platformTag": item.get("platformTag", ""),
                    "date": item.get("date", ""),
                    "type": item.get("type", ""),
                    "impact": item.get("impact", ""),
                },
            )
        )
    return out


def link_units(sections):
    out = []
    for section in sections:
        for link in section.get("links", []):
            platform = section.get("platform", "")
            title = link.get("title", "Link")
            out.append(
                unit(
                    f"link:{slugify(platform)}:{slugify(title)}",
                    "link",
                    title,
                    f"{link.get('desc', '')} Type: {link.get('type', '')}. Platform: {platform}.",
                    link.get("url", ""),
                    "marketplaceglossary/data/links.js",
                    {"platform": platform, "platformTag": section.get("platformTag", ""), "type": link.get("type", "")},
                )
            )
    return out


def snapshot_glossary(raw):
    snapshots = DATA_DIR / "snapshots"
    snapshots.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(raw, ensure_ascii=False, sort_keys=True)
    path = snapshots / "glossary.json"
    path.write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    snapshot_file = DATA_DIR / "snapshots" / "glossary.json"
    if snapshot_file.exists():
        raw = json.loads(snapshot_file.read_text(encoding="utf-8"))
    else:
        raw = export_glossary()
    snapshot_hash = snapshot_glossary(raw)

    units = []
    units += term_units(raw["terms"])
    units += path_units(raw["learningPaths"])
    units += walkthrough_units(raw["walkthroughs"])
    units += update_units(raw["updates"])
    units += link_units(raw["linkSections"])

    ids = [item["id"] for item in units]
    if len(ids) != len(set(ids)):
        duplicates = [uid for uid, count in Counter(ids).items() if count > 1]
        raise SystemExit(f"duplicate vault ids: {duplicates[:10]}")

    vault_path = DATA_DIR / "vault.jsonl"
    with vault_path.open("w", encoding="utf-8") as handle:
        for item in units:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")
    legacy_lms = DATA_DIR / "lms-courses.json"
    if legacy_lms.exists():
        legacy_lms.unlink()

    counts = dict(sorted(Counter(item["kind"] for item in units).items()))
    source_map = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "vault_units": len(units),
        "counts_by_kind": counts,
        "sources": [
            {
                "path": str(GLOSSARY_DIR),
                "type": "glossary snapshot (terms, learning paths, walkthroughs, what's new, links)",
                "snapshot_sha256": snapshot_hash,
                "last_updated": raw.get("lastUpdated"),
            },
        ],
        "references": {
            "topic_discovery": "marketplaceglossary-prototype-gelobaring/contexts/topic-discovery.md",
            "whats_new_fetcher": "marketplaceglossary-prototype-gelobaring/scripts/fetch-whats-new.js",
        },
    }
    (DATA_DIR / "source-map.json").write_text(
        json.dumps(source_map, ensure_ascii=False, indent=1), encoding="utf-8"
    )

    print(f"vault  {len(units)} units -> {vault_path.relative_to(POC_ROOT)}")
    print("       " + ", ".join(f"{kind}={count}" for kind, count in counts.items()))
    print(f"snap   glossary snapshot sha256 {snapshot_hash[:12]}")


if __name__ == "__main__":
    main()
