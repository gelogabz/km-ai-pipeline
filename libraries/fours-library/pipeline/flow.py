"""Two-gate topic discovery flow for the Fours library.

    ./run.sh discover --query "seller tax management"   # stop at Gate 1 report
    ./run.sh report approve <run-id>                    # draft + Gate 2 report
    ./run.sh products approve <run-id>                  # publish MD + site + bot index

Gate 1 reviews the topic-discovery report. Gate 2 reviews the draft report
(which includes samples, the writing/UX checklist, and alignment). Only after
Gate 2 are final Markdown products written to ``content/`` and built by sitegen.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from types import SimpleNamespace

POC_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = POC_ROOT.parents[2]
DATA_DIR = POC_ROOT / "data"
RUNS_DIR = POC_ROOT / "runs"
CONTENT_DIR = POC_ROOT / "content"
SITE_DIR = POC_ROOT / "site"
PUBLISHED_MANIFEST = DATA_DIR / "published.json"
PUBLISHED_VAULT = DATA_DIR / "published-vault.jsonl"
REVIEW_LOG = POC_ROOT.parents[1] / "contexts" / "review-log.md"
WRITING_GUIDE = POC_ROOT / "style" / "writing-guide.md"
UX_OUTLINE = POC_ROOT / "style" / "ux-outline.md"

sys.path.insert(0, str(POC_ROOT / "bot"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(POC_ROOT / "sitegen"))

from retrieval import BM25Index, tokenize  # noqa: E402
from blockmarkdown import extract_title, markdown_to_html_node  # noqa: E402
import build as sitegen_build  # noqa: E402
import ingest  # noqa: E402
import sourcegen  # noqa: E402

GENERIC_TITLE_TOKENS = {
    "aws", "azure", "gcp", "snowflake", "oracle", "alibaba", "fours", "suger",
    "general", "cross", "platform", "customer", "customers", "partner", "partners",
    "trial", "free", "help", "new", "now", "available", "announcement",
    "microsoft", "google", "amazon", "365", "data", "update", "updates",
    "service", "services", "management", "marketplace", "cloud", "app", "apps",
    "application", "applications", "program", "programs", "offer", "offers",
    "listing", "listings", "pricing", "central", "guide", "guides", "review",
    "reviews", "change", "changes", "feature", "features", "plan", "plans",
    "auto", "native", "share",
}
PLATFORM_WORDS = {
    "aws": "aws",
    "azure": "azure",
    "gcp": "gcp",
    "snowflake": "snowflake",
    "oracle": "oracle",
    "alibaba": "alibaba",
    "fours": "suger",
    "suger": "suger",
    "microsoft": "azure",
    "google": "gcp",
}
ESSENTIALS_PATHS = {
    "aws": "aws-marketplace-essentials",
    "azure": "azure-marketplace-essentials",
    "gcp": "gcp-marketplace-essentials",
    "suger": "suger-platform-quickstart",
}
IMPACT_POINTS = {"high": 3, "medium": 2, "low": 1}
HYPE_WORDS = ("exciting", "powerful", "seamlessly", "game-changing")
MONTH_NAMES = (
    "January|February|March|April|May|June|July|August|September|October|November|December"
)
DEADLINE_RE = re.compile(
    rf"\b(?:{MONTH_NAMES})\s+\d{{1,2}},\s+\d{{4}}\b"
    rf"|\b(?:by|before|effective|takes effect|take effect|starting|until|through)\s+"
    rf"(?:{MONTH_NAMES})\s+\d{{1,2}}(?:,\s*\d{{4}})?\b",
    re.IGNORECASE,
)
PLATFORM_TAGS = {
    "AWS": "aws",
    "Azure": "azure",
    "GCP": "gcp",
    "Snowflake": "snowflake",
    "Oracle": "oracle",
    "Alibaba": "alibaba",
    "Fours": "suger",
    "Suger": "suger",
}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def slugify(text):
    value = "".join(char.lower() if char.isalnum() else "-" for char in text)
    while "--" in value:
        value = value.replace("--", "-")
    return value.strip("-") or "item"


GLOSSARY_ROOT = "/glossary"
PLATFORM_LABELS = {
    "aws": "AWS",
    "azure": "Azure",
    "gcp": "GCP",
    "snowflake": "Snowflake",
    "oracle": "Oracle",
    "alibaba": "Alibaba",
    "suger": "Fours",
}


def local_glossary_slug(slug):
    return slugify(slug)


def glossary_term_url(slug):
    return f"{GLOSSARY_ROOT}/{local_glossary_slug(slug)}/"


def glossary_path_url(slug):
    return f"{GLOSSARY_ROOT}/paths/{local_glossary_slug(slug)}/"


def term_platform_label(meta):
    for tag in meta.get("tags", []):
        if tag in PLATFORM_LABELS:
            return PLATFORM_LABELS[tag]
    return "General"


def count(n, singular, plural=None):
    noun = singular if n == 1 else (plural or singular + "s")
    return f"{n} {noun}"


def significant_tokens(text):
    return {
        token
        for token in tokenize(text)
        if len(token) >= 3 and token not in GENERIC_TITLE_TOKENS
    }


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, payload):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def write_text(path, text):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(text.rstrip() + "\n", encoding="utf-8")


def md_to_text(md):
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", md)
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"[*_`>]+", "", text)
    return re.sub(r"\s+", " ", text).strip()


def load_vault():
    with (DATA_DIR / "vault.jsonl").open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def as_doc(item):
    return SimpleNamespace(
        id=item["id"], title=item["title"], text=item["text"],
        url=item.get("url", ""), kind=item.get("kind", ""), meta=item.get("meta", {}),
    )


def _cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


TITLE_LIMIT = 100


def clean_title(title):
    cleaned = re.sub(r"^(Feature|Change|Announcement)\s+", "", title.strip(), flags=re.IGNORECASE)
    return cleaned.strip()


def display_title(title, summary=""):
    """Return a clean headline, repairing clipped source titles from the summary."""
    cleaned = clean_title(title)
    clean_summary = clean_title(summary)
    if len(cleaned) >= 110 and clean_summary.startswith(cleaned):
        first = re.split(r"(?<=[.!?])\s+", clean_summary, maxsplit=1)[0].strip().rstrip(".")
        if first:
            cleaned = first
    if len(cleaned) <= TITLE_LIMIT:
        return cleaned

    words = cleaned.split()
    lowered = [re.sub(r"[^a-z0-9]+", "", word.lower()) for word in words]
    seen = {}
    for index in range(len(words) - 1):
        pair = (lowered[index], lowered[index + 1])
        if not all(pair):
            continue
        if index >= 4 and pair in seen:
            prefix = " ".join(words[:index]).rstrip(" :,;—-")
            if 25 <= len(prefix) <= TITLE_LIMIT:
                return prefix
        seen.setdefault(pair, index)

    for separator in (" — ", ": ", " to ", " for ", " with ", " from ", " and ", ", "):
        cut_point = cleaned.find(separator)
        if 25 <= cut_point <= TITLE_LIMIT:
            return cleaned[:cut_point].rstrip(" :,;—-")
    return cleaned[:TITLE_LIMIT].rsplit(" ", 1)[0].rstrip(" :,;—-") + "…"


def first_sentence(text, limit=220):
    parts = re.split(r"(?<=[.!?])\s+", " ".join(str(text or "").split()))
    sentence = parts[0] if parts and parts[0] else " ".join(str(text or "").split())
    if len(sentence) > limit:
        sentence = sentence[:limit].rsplit(" ", 1)[0] + "…"
    return sentence


def extract_deadline(text):
    match = DEADLINE_RE.search(text or "")
    return match.group(0) if match else ""


def path_platform_ok(title, platform):
    tag = PLATFORM_TAGS.get(platform, platform.lower())
    words = set(tokenize(title))
    return not any(word in words and word_tag != tag for word, word_tag in PLATFORM_WORDS.items())


def _update_record(item):
    raw_summary = item["text"].split(" Platform:", 1)[0]
    return {
        "vault_id": item["id"],
        "id": item["meta"].get("id", item["id"]),
        "title": display_title(item["title"], raw_summary),
        "source_title": item["title"],
        "platform": item["meta"].get("platform", ""),
        "date": item["meta"].get("date", ""),
        "type": item["meta"].get("type", ""),
        "impact": item["meta"].get("impact", ""),
        "summary": raw_summary,
        "deadline": extract_deadline(f"{item['title']} {raw_summary}"),
        "url": item["url"],
    }


def _guide_info(path):
    raw = path.read_text(encoding="utf-8")
    heading = next((line.lstrip("# ").strip() for line in raw.splitlines() if line.startswith("# ")), path.stem)
    try:
        display_path = str(path.relative_to(WORKSPACE))
    except ValueError:
        display_path = path.name
    return {
        "path": display_path,
        "title": heading,
        "sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
    }


def load_guides():
    return {
        "writing_guide": _guide_info(WRITING_GUIDE),
        "ux_outline": _guide_info(UX_OUTLINE),
    }


def choose_persona(trigger, terms=None):
    text = f"{trigger['title']} {trigger['summary']}".lower()
    if any(word in text for word in ("tax", "invoice", "billing", "fee", "revenue", "payment", "disbursement", "finance")):
        return "Finance & Deal Desk"
    if any(word in text for word in ("csp", "cloud solution provider", "co-sell", "cosell", "partner", " ace ", "prm", "referral", "tier")):
        return "Partnerships & Alliances"
    if any(word in text for word in ("data", "iceberg", "residency", "integration", " api ", "crm", "sync", "webhook", "mcp", "pricing", "sku", "license", "listing")):
        return "Sales Operations & Biz Tech"
    return "Sales AEs"


def choose_content_type(trigger):
    text = f"{trigger['title']} {trigger['summary']}".lower()
    action_signal = any(
        word in text
        for word in (
            "takes effect", "take effect", "effective", "deadline", "required",
            "must ", "enforced", "prepare for the changes", "review the updated guide",
            "sunset", "migrate",
        )
    )
    if trigger.get("deadline") and action_signal:
        return "Action Required"
    if trigger.get("type") in ("policy", "pricing") or any(
        word in text for word in ("policy", "fee", "eligibility", "terms")
    ):
        return "Policy Update"
    return "What's New"


def persona_action(persona, trigger):
    platform = trigger["platform"]
    topic = trigger["title"]
    if persona == "Finance & Deal Desk":
        return (
            f"Check the finance steps, bookmarks, or month-end tasks that still point to the old {platform} workflow "
            f"for “{topic}”. Confirm the change against the source before the next close."
        )
    if persona == "Partnerships & Alliances":
        return (
            f"Review the partner programs, tiers, or enablement material that mention “{topic}”. "
            "Tell partner managers what changed and where to find the source."
        )
    if persona == "Sales Operations & Biz Tech":
        return (
            f"Check whether a CRM, listing, or integration workflow owned by your team is affected by “{topic}”. "
            "Update the runbook or checklist that points to the old behavior."
        )
    return (
        f"Review active deals or customer conversations that mention “{topic}”. "
        "Route mechanics questions to the owning team and point readers to the source update."
    )


class Indexes:
    def __init__(self, vault):
        self.vault = vault
        self.terms = [item for item in vault if item["kind"] == "term"]
        self.term_by_slug = {item["meta"].get("slug"): item for item in self.terms}
        self.paths = [item for item in vault if item["kind"] == "path"]
        self.path_by_slug = {item["meta"].get("slug"): item for item in self.paths}
        self.term_index = BM25Index([as_doc(item) for item in self.terms])
        self.path_index = BM25Index([as_doc(item) for item in self.paths])


def score_update(item, indexes, latest_date):
    summary = item["text"].split(" Platform:", 1)[0]
    title_tokens = significant_tokens(item["title"])
    query_tokens = significant_tokens(f"{item['title']} {summary}")
    query = f"{item['title']} {item['text']}"
    all_hits = indexes.term_index.search(query, k=20)
    filtered = [
        (doc, score)
        for doc, score in all_hits
        if query_tokens & significant_tokens(f"{doc.title} {doc.meta.get('def', doc.text)}")
    ]
    filtered.sort(
        key=lambda pair: (bool(title_tokens & significant_tokens(pair[0].title)), pair[1]),
        reverse=True,
    )
    filtered = filtered[:5]
    related_source = filtered
    related = []
    for doc, score in related_source:
        related.append(
            {
                "slug": doc.meta.get("slug", ""),
                "id": doc.id,
                "name": doc.title,
                "def": doc.meta.get("def", doc.text),
                "url": glossary_term_url(doc.meta.get("slug", "")),
                "match_score": round(score, 2),
                "title_overlap": bool(title_tokens & significant_tokens(doc.title)),
            }
        )

    item_date = date.fromisoformat(item["meta"]["date"])
    age_days = (latest_date - item_date).days
    impact = item["meta"].get("impact", "")
    impact_pts = IMPACT_POINTS.get(impact, 1)
    recency_pts = 2 if age_days <= 7 else 1 if age_days <= 30 else 0
    concept_pts = 2 if len(filtered) >= 2 else 1 if filtered else 0

    glossary_path = None
    path_query = " ".join([item["title"], summary] + [t["name"] for t in related])
    path_hits = indexes.path_index.search(path_query, k=3)
    for doc, _ in path_hits:
        if (title_tokens & significant_tokens(doc.title)) and path_platform_ok(doc.title, item["meta"].get("platform", "")):
            glossary_path = {
                "slug": doc.meta.get("slug", ""),
                "title": doc.title,
                "url": glossary_path_url(doc.meta.get("slug", "")),
                "category": doc.meta.get("category", ""),
                "description": doc.meta.get("description", ""),
            }
            break
    path_pts = 1 if glossary_path else 0
    total = impact_pts + recency_pts + concept_pts + path_pts

    breakdown = [
        {"factor": "Impact", "points": impact_pts, "max": 3, "reason": f"Source impact is {impact or 'unknown'}."},
        {"factor": "Recency", "points": recency_pts, "max": 2, "reason": f"The update is {count(age_days, 'day')} before the snapshot's latest update."},
        {"factor": "Concept coverage", "points": concept_pts, "max": 2, "reason": f"Glossary concepts sharing a meaningful title word: {len(filtered)}."},
        {"factor": "Path support", "points": path_pts, "max": 1, "reason": "A same-platform glossary path supports the custom learning path." if path_pts else "No same-platform glossary path matched."},
    ]
    return {
        "item": item,
        "record": _update_record(item),
        "score": total,
        "route": "recommend" if total >= 5 else "hold",
        "breakdown": breakdown,
        "related_terms": related,
        "glossary_path": glossary_path,
    }


def feed_updates(vault):
    return [
        item for item in vault
        if item["kind"] == "update" and item["meta"].get("platformTag") != "suger-docs"
    ]


def find_update(feed, update_id=None, query=None):
    if update_id:
        for item in feed:
            if item["meta"].get("id") == update_id or item["id"] == update_id:
                return item
        raise SystemExit(f"update not found: {update_id}")
    if query:
        lowered = query.lower()
        for item in feed:
            if lowered in item["title"].lower() or lowered in item["meta"].get("id", "").lower():
                return item
        index = BM25Index([as_doc(item) for item in feed])
        hits = index.search(query, k=1)
        if not hits:
            raise SystemExit(f"no update matched query: {query}")
        return hits[0][0]
    raise SystemExit("discover needs --query, --update-id, or --default")


def cmd_discover(args):
    vault = load_vault()
    indexes = Indexes(vault)
    feed = feed_updates(vault)
    latest = max(date.fromisoformat(item["meta"]["date"]) for item in feed)

    if args.query or args.update_id:
        trigger_item = find_update(feed, args.update_id, args.query)
        selected = score_update(trigger_item, indexes, latest)
    else:
        candidates = [
            score_update(item, indexes, latest)
            for item in feed
            if (latest - date.fromisoformat(item["meta"]["date"])).days <= 30
        ]
        selected = max(candidates, key=lambda c: (c["score"], c["item"]["meta"]["date"], c["item"]["id"]))

    trigger = selected["record"]
    candidate_pool = []
    for item in feed:
        age_days = (latest - date.fromisoformat(item["meta"]["date"])).days
        if age_days > 30 or item["id"] == trigger["vault_id"]:
            continue
        candidate_pool.append(score_update(item, indexes, latest))
    candidate_pool.sort(key=lambda c: (-c["score"], -date.fromisoformat(c["item"]["meta"]["date"]).toordinal(), c["item"]["id"]))
    alternatives = []
    for candidate in candidate_pool[:4]:
        if candidate["score"] < selected["score"]:
            reason = f"Lower score ({candidate['score']} vs {selected['score']})."
        elif candidate["score"] > selected["score"]:
            reason = f"Higher score ({candidate['score']}), but the human supplied this trigger."
        else:
            reason = "Tied on score; lost the date/id tie-break."
        alternatives.append({**candidate["record"], "score": candidate["score"], "reason": reason})

    stamp = date.today().isoformat()
    base_id = f"{stamp}-{slugify(trigger['title'])[:48]}"
    run_id = base_id
    counter = 2
    while (RUNS_DIR / run_id).exists():
        run_id = f"{base_id}-{counter}"
        counter += 1
    run_dir = RUNS_DIR / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    persona = choose_persona(trigger)
    content_type = choose_content_type(trigger)
    rationale = (
        f"Selected “{trigger['title']}” ({trigger['platform']}, {trigger['date']}). "
        f"Its score is {selected['score']}/8, routing it as {selected['route']}. "
        f"{count(len(selected['related_terms']), 'glossary concept')} support it, and the learning path "
        "will be generated for this update rather than reused from existing LMS courses. "
        "Gate 1 must approve this report before any draft is generated."
    )
    proposed = {
        "instructional_material": {
            "title": f"{trigger['title']}: what changed and what to know",
            "format": "Markdown lesson using writing guide + UX outline",
        },
        "learning_path": {
            "title": f"Learning path — {trigger['title']}",
            "format": "Custom lesson sequence generated for this update; no existing LMS lessons reused",
            "terms": [term["name"] for term in selected["related_terms"]],
            "glossary_path": selected["glossary_path"]["title"] if selected["glossary_path"] else None,
        },
        "quiz": {
            "title": f"Knowledge check — {trigger['title']}",
            "questions": 5,
            "traces_to": "aligned learning path terms",
        },
    }
    report = {
        "id": f"report-{run_id}",
        "run_id": run_id,
        "type": "topic-discovery-report",
        "status": "awaiting_report_review",
        "generated_at": now(),
        "trigger": trigger,
        "pipeline": [
            "Discovery: read the What's New snapshot and selected the trigger update.",
            "Snap/diff: compared the update against vault glossary concepts and learning paths.",
            "Mediation: scored impact, recency, concept coverage, and glossary path support.",
            "Report: prepared rationale, alternatives, and proposed products for Gate 1.",
        ],
        "score": {"total": selected["score"], "max": 8, "route": selected["route"], "breakdown": selected["breakdown"]},
        "rationale": rationale,
        "writing_plan": {
            "content_type": content_type,
            "persona": persona,
            "ux_audience": "Tracker",
            "guides": load_guides(),
        },
        "related_terms": selected["related_terms"],
        "glossary_path": selected["glossary_path"],
        "proposed_products": proposed,
        "alternatives": alternatives,
        "decision": None,
    }

    report_md = [
        f"# Topic discovery report — {run_id}",
        "",
        f"- Generated: {report['generated_at']}",
        "- Status: awaiting Gate 1 (report review)",
        "",
        "## Trigger update",
        "",
        f"**{trigger['title']}**",
        "",
        f"- Platform: {trigger['platform']}",
        f"- Date: {trigger['date']}",
        f"- Type: {trigger['type']} · Impact: {trigger['impact']}",
        f"- Source: {trigger['url']}",
        "",
        trigger["summary"],
        "",
        "## AI pipeline trace",
        "",
    ]
    report_md += [f"{index}. {step}" for index, step in enumerate(report["pipeline"], start=1)]
    report_md += ["", "## Score and routing", "", "| Factor | Points | Why |", "|---|---|---|"]
    for row in selected["breakdown"]:
        report_md.append(f"| {row['factor']} | {row['points']}/{row['max']} | {_cell(row['reason'])} |")
    report_md += [
        "",
        f"**Total: {selected['score']}/8 — {selected['route']}**",
        "",
        rationale,
        "",
        "## Writing plan (applied after Gate 1 approval)",
        "",
        f"- Content type: {content_type}",
        f"- Persona: {persona}",
        f"- UX audience: Tracker",
        f"- Writing guide: `{report['writing_plan']['guides']['writing_guide']['path']}`",
        f"- UX outline: `{report['writing_plan']['guides']['ux_outline']['path']}`",
        "",
        "## Related concepts",
        "",
    ]
    for term in selected["related_terms"]:
        report_md.append(f"- **{term['name']}** — {term['def']} ([source]({term['url']}))")
    report_md += [
        "",
        "## Proposed draft products (generated only after Gate 1 approval)",
        "",
        f"- **Instructional material:** {proposed['instructional_material']['title']}",
        f"  - {proposed['instructional_material']['format']}",
        f"- **Learning path:** {proposed['learning_path']['title']}",
        f"  - {proposed['learning_path']['format']}",
        f"  - Terms: {', '.join(proposed['learning_path']['terms'])}",
        f"  - Glossary sequence: {proposed['learning_path']['glossary_path'] or '—'}",
        f"- **Quiz:** {proposed['quiz']['title']} — {proposed['quiz']['questions']} questions",
        "",
        "## Alternatives considered",
        "",
        "| Score | Date | Platform | Title | Why not selected |",
        "|---|---|---|---|---|",
    ]
    for alt in alternatives:
        report_md.append(
            f"| {alt['score']} | {alt['date']} | {_cell(alt['platform'])} | "
            f"{_cell(alt['title'])} | {_cell(alt['reason'])} |"
        )
    report_md += [
        "",
        "## Human gate 1 — report review",
        "",
        "Nothing has been drafted yet. Choose one:",
        "",
        f"- Approve: `./run.sh report approve {run_id}`",
        f"- Reject: `./run.sh report reject {run_id} --note \"reason\"`",
        "",
    ]

    write_json(run_dir / "report.json", report)
    write_text(run_dir / "report.md", "\n".join(report_md))
    run = {
        "run_id": run_id,
        "created_at": report["generated_at"],
        "updated_at": report["generated_at"],
        "status": "awaiting_report_review",
        "trigger_update_id": trigger["id"],
        "source": trigger,
        "history": [
            {"at": report["generated_at"], "stage": "discovery", "action": "report_generated", "note": "AI pipeline report ready for Gate 1."}
        ],
        "gate_1_report": None,
        "gate_2_products": None,
    }
    write_json(run_dir / "run.json", run)

    print(f"run_id     {run_id}")
    print("status     awaiting_report_review  (Gate 1 — report review)")
    print(f"trigger    {trigger['title']}  [{trigger['platform']} · {trigger['date']}]")
    print(f"score      {selected['score']}/8 · {selected['route']}")
    print(f"report     {(run_dir / 'report.md').relative_to(POC_ROOT)}")
    print()
    print(f"Next: ./run.sh report approve {run_id}")
    print(f"  or: ./run.sh report reject {run_id} --note \"reason\"")


# ---------------------------------------------------------------------------
# Drafting (runs only after Gate 1 approval)
# ---------------------------------------------------------------------------

def _path_terms(trigger, report, indexes):
    terms_by_slug = indexes.term_by_slug
    title_tokens = significant_tokens(trigger["title"])
    query_tokens = significant_tokens(f"{trigger['title']} {trigger['summary']}")
    path_ref = report.get("glossary_path")
    path_doc = indexes.path_by_slug.get(path_ref["slug"]) if path_ref else None
    path_why = {}
    if path_doc:
        for ref in path_doc["meta"].get("steps", []):
            path_why[ref.get("slug", "")] = ref.get("why", "")

    steps = [
        {
            "slug": f"update:{trigger['id']}",
            "name": trigger["title"],
            "def": trigger["summary"],
            "url": trigger["url"],
            "why": "Start with the source update: what changed and who is affected.",
            "is_update": True,
        }
    ]
    used = {steps[0]["slug"]}
    glossary_terms = []

    def add_term(slug, grounded, why=None):
        if slug in used or slug not in terms_by_slug or len(glossary_terms) >= 4:
            return False
        item = terms_by_slug[slug]
        used.add(slug)
        glossary_terms.append(
            (
                {
                    "slug": slug,
                    "name": item["title"],
                    "def": item["meta"].get("def", item["text"]),
                    "url": glossary_term_url(slug),
                },
                grounded,
                why or path_why.get(slug) or (
                    "Directly matches the source update."
                    if grounded
                    else "Supporting concept from the glossary; not named directly in the source update."
                ),
            )
        )
        return True

    # Strong matches: the term title shares a meaningful word with the update title.
    for term in report["related_terms"]:
        if len(glossary_terms) >= 5:
            break
        slug = term["slug"]
        item = terms_by_slug.get(slug)
        if not item:
            continue
        strong = bool(title_tokens & significant_tokens(item["title"]))
        if strong:
            add_term(slug, True)

    # Fallback: the platform's glossary essentials path, never another cloud's terms.
    platform_tag = PLATFORM_TAGS.get(trigger["platform"], trigger["platform"].lower())
    essentials = indexes.path_by_slug.get(ESSENTIALS_PATHS.get(platform_tag, ""))
    if len(glossary_terms) < 4 and essentials:
        for ref in essentials["meta"].get("steps", []):
            if len(glossary_terms) >= 4:
                break
            slug = ref.get("slug", "")
            item = terms_by_slug.get(slug)
            if not item:
                continue
            add_term(
                slug,
                bool(title_tokens & significant_tokens(item["title"])),
                why=f"Supporting {trigger['platform']} foundation from the glossary; not specific to this update.",
            )

    # Platforms without an essentials path fall back to same-platform BM25 terms.
    if len(glossary_terms) < 4 and not essentials:
        fallback_query = " ".join(
            [trigger["title"], trigger["summary"]] + [t["name"] for t in report["related_terms"]]
        )
        for doc, _ in indexes.term_index.search(fallback_query, k=60):
            if len(glossary_terms) >= 4:
                break
            item = terms_by_slug.get(doc.meta.get("slug", ""))
            if not item or platform_tag not in set(item["meta"].get("tags", [])):
                continue
            add_term(
                item["meta"].get("slug", ""),
                bool(title_tokens & significant_tokens(item["title"])),
            )

    # Last fill from report related terms only if the same-platform pool was too small.
    for term in report["related_terms"]:
        if len(glossary_terms) >= 4:
            break
        item = terms_by_slug.get(term["slug"])
        if not item:
            continue
        overlap = query_tokens & significant_tokens(f"{item['title']} {item['meta'].get('def', '')}")
        add_term(term["slug"], bool(overlap))

    for term, grounded, why in glossary_terms[:4]:
        steps.append(
            {
                **term,
                "why": why,
                "is_update": False,
                "grounded": grounded,
            }
        )
    return steps, path_ref

def _pick_distractors(correct, all_terms, term_index, count=3):
    correct_tags = set(correct["meta"].get("tags", []))
    pool = [
        item for item in all_terms
        if item["id"] != correct["id"] and correct_tags & set(item["meta"].get("tags", []))
    ]
    if len(pool) < count:
        pool = [item for item in all_terms if item["id"] != correct["id"]]
    pool_ids = {item["id"] for item in pool}
    by_id = {item["id"]: item for item in all_terms}
    ranked = []
    for doc, _ in term_index.search(f"{correct['title']} {correct['meta'].get('def', '')}", k=80):
        if doc.id == correct["id"] or doc.id not in pool_ids:
            continue
        ranked.append(doc.id)

    picks, chosen = [], set()
    for uid in ranked:
        if len(picks) >= count:
            break
        candidate = by_id.get(uid)
        if not candidate or candidate["id"] in chosen:
            continue
        if candidate["title"] in {item["title"] for item in picks}:
            continue
        picks.append(candidate)
        chosen.add(candidate["id"])

    if len(picks) < count:
        pool_sorted = sorted(pool, key=lambda item: item["meta"].get("slug", item["id"]))
        start = int(hashlib.sha256(correct["id"].encode("utf-8")).hexdigest()[:8], 16) % len(pool_sorted)
        offset = 0
        while len(picks) < count and offset < len(pool_sorted):
            candidate = pool_sorted[(start + offset) % len(pool_sorted)]
            if candidate["id"] not in chosen and candidate["title"] not in {item["title"] for item in picks}:
                picks.append(candidate)
                chosen.add(candidate["id"])
            offset += 1
    return picks


def _other_update_summaries(trigger, indexes, count=3):
    trigger_tokens = significant_tokens(f"{trigger['title']} {trigger['summary']}")
    rows = []
    for item in indexes.vault:
        if item["kind"] != "update" or item["meta"].get("platformTag") == "suger-docs":
            continue
        if item["meta"].get("id") == trigger["id"] or item["url"] == trigger["url"]:
            continue
        summary = item["text"].split(" Platform:", 1)[0].strip()
        if not summary or summary == trigger["summary"]:
            continue
        overlap = len(trigger_tokens & significant_tokens(f"{item['title']} {summary}"))
        other_platform = 0 if item["meta"].get("platform") == trigger["platform"] else 1
        rows.append((-overlap, other_platform, item["id"], first_sentence(summary, 240)))
    rows.sort(key=lambda row: (row[0], row[1], row[2]))
    picks, seen = [], {first_sentence(trigger["summary"], 240)}
    for _, _, _, summary in rows:
        if summary in seen:
            continue
        seen.add(summary)
        picks.append(summary)
        if len(picks) == count:
            break
    return picks


def _quiz_items(trigger, steps, indexes, persona, count=5):
    all_terms = indexes.terms
    term_index = indexes.term_index
    questions = []

    correct_summary = first_sentence(trigger["summary"], 240)
    summary_options = [correct_summary] + _other_update_summaries(trigger, indexes, 3)
    summary_options.sort(key=lambda text: hashlib.sha256(f"{trigger['id']}:{text}".encode("utf-8")).hexdigest())
    questions.append(
        {
            "id": "q1",
            "type": "SINGLE_CHOICE",
            "prompt": f"A {persona} teammate asks what changed in the {trigger['platform']} update from {trigger['date']}. Which summary matches the source update?",
            "options": [
                {"label": chr(ord("a") + i), "text": text} for i, text in enumerate(summary_options)
            ],
            "answer_index": summary_options.index(correct_summary),
            "answer": correct_summary,
            "explanation": f"The source update says: “{trigger['summary']}”",
            "objective_id": "obj1",
            "term_slug": f"update:{trigger['id']}",
            "term_name": "Source update",
            "source_url": trigger["url"],
        }
    )

    glossary_steps = [
        step for step in steps
        if not step.get("is_update") and step["slug"] in indexes.term_by_slug
    ]
    will_order = len(glossary_steps) >= 4
    concept_limit = 3 if will_order else count - 1
    for step in glossary_steps[:concept_limit]:
        if len(questions) >= count:
            break
        term = indexes.term_by_slug[step["slug"]]
        distractors = _pick_distractors(term, all_terms, term_index)
        names = [term["title"]] + [item["title"] for item in distractors]
        names.sort(key=lambda name: hashlib.sha256(f"{term['id']}:{name}".encode("utf-8")).hexdigest())
        questions.append(
            {
                "id": f"q{len(questions) + 1}",
                "type": "SINGLE_CHOICE",
                "prompt": (
                    f"Your {persona} teammate needs a term for this description:\n\n"
                    f"“{first_sentence(term['meta'].get('def', term['text']), 280)}”\n\n"
                    "Which concept should you point them to?"
                ),
                "options": [
                    {"label": chr(ord("a") + i), "text": name} for i, name in enumerate(names)
                ],
                "answer_index": names.index(term["title"]),
                "answer": term["title"],
                "explanation": (
                    f"{term['title']}: {term['meta'].get('def', term['text'])} "
                    f"[Glossary reference]({step['url']})"
                ),
                "objective_id": "obj2",
                "term_slug": step["slug"],
                "term_name": term["title"],
                "source_url": step["url"],
            }
        )

    if will_order and len(questions) < count:
        order_steps = glossary_steps[:4]
        ordered_names = [step["name"] for step in order_steps]
        shuffled = sorted(
            ordered_names,
            key=lambda name: hashlib.sha256(f"{trigger['id']}:{name}".encode("utf-8")).hexdigest(),
        )
        questions.append(
            {
                "id": f"q{len(questions) + 1}",
                "type": "ORDERING",
                "prompt": "Put these concepts in the order they appear in the learning path.",
                "items": shuffled,
                "answer_order": ordered_names,
                "answer": ordered_names,
                "explanation": "The learning path orders concepts as: " + " → ".join(ordered_names) + ".",
                "objective_id": "obj2",
                "term_slug": order_steps[0]["slug"],
                "term_name": order_steps[0]["name"],
            }
        )
    return questions[:count]


def _validate_markdown(name, md):
    try:
        markdown_to_html_node(md)
        extract_title(md)
    except Exception as error:
        raise SystemExit(f"draft markdown failed static-site-gen parser ({name}): {error}")


def build_draft(run, report, indexes):
    trigger = report["trigger"]
    stamp = now()
    guides = report["writing_plan"]["guides"]
    content_type = report["writing_plan"]["content_type"]
    persona = report["writing_plan"]["persona"]
    audience = report["writing_plan"]["ux_audience"]
    status_label = "NEW" if trigger.get("type") == "feature" else "UPDATED"
    base_url = f"/updates/{run['run_id']}"
    deadline = trigger.get("deadline") or extract_deadline(f"{trigger['title']} {trigger['summary']}")

    steps, path_ref = _path_terms(trigger, report, indexes)
    glossary_steps = [step for step in steps if not step.get("is_update")]
    essential_terms = glossary_steps[:3]
    path_step_count = len(steps) + 1
    estimated_minutes = path_step_count * 3
    objectives = [
        f"Describe what changed in the {trigger['platform']} update from {trigger['date']} in one or two sentences.",
        "Identify " + count(len(essential_terms), "key concept") + " connected to the update"
        + (": " + ", ".join(step["name"] for step in essential_terms) + "." if essential_terms else "."),
        f"Apply the update to a {persona} scenario by choosing the right concept and next step.",
    ]
    practice = (
        f"You are supporting a {persona} teammate on {trigger['platform']}. They forward the {trigger['date']} update "
        "and ask what changed and what your team should check first. Answer in your own words, then compare with "
        "“What changed for you” and confirm details in the source update."
    )
    persona_note = persona_action(persona, trigger)
    questions = _quiz_items(trigger, steps, indexes, persona)
    if content_type == "Action Required" and deadline:
        l3 = f"30-day follow-up: did the team update the {trigger['platform']} workflow before the {deadline} deadline?"
    else:
        l3 = "Optional 30-day follow-up: ask the learner what changed in their workflow."
    evaluation = {
        "L1": "Informal reaction check after reading; no gate.",
        "L2": f"{count(len(questions), 'question')} knowledge check with explanatory feedback.",
        "L3": l3,
    }

    # -- instructional material -------------------------------------------------
    term_lines = [
        f"- {term['name']} — {first_sentence(term['def'], 200)} [Full reference]({term['url']})"
        for term in essential_terms
    ] or ["- No grounded glossary concept matched this update."]
    deadline_metadata = [f"**Deadline:** {deadline}"] if content_type == "Action Required" and deadline else []
    deadline_section = []
    if content_type == "Action Required":
        deadline_section = ["## Deadline and action", ""]
        if deadline:
            deadline_section += [
                f"The source notice sets **{deadline}**. Review the source update before that date. "
                "The source summary does not spell out what breaks if the deadline is missed, so confirm the consequence with the program owner.",
                "",
            ]
        else:
            deadline_section += [
                "The source notice points to a required change but does not state a clear date. Confirm the deadline in the source before acting.",
                "",
            ]

    material_md = "\n".join(
        [
            f"# {trigger['title']}",
            "",
            f"**Domain:** {trigger['platform']} · **Type:** {content_type} · **Audience:** {audience} · **Persona:** {persona}",
            f"**Published:** {trigger['date']} · **Status:** {status_label} · **Source:** [{trigger['platform']} What's New]({trigger['url']})",
            *deadline_metadata,
            "",
            "## What you'll be able to do",
            "",
            "By the end, you'll be able to:",
            "",
            *[f"- {objective}" for objective in objectives],
            "",
            "## What changed for you",
            "",
            f"This update matters to {persona} teams working in {trigger['platform']}. {trigger['summary']}",
            "",
            f"This is a {trigger['impact']}-impact {trigger['type']} update from {trigger['platform']}. "
            f"It connects to {count(len(report['related_terms']), 'glossary concept')} and comes with its own learning path and knowledge check.",
            "",
            *deadline_section,
            f"## What this means for {persona}",
            "",
            persona_note,
            "",
            "## Key concepts",
            "",
            *term_lines,
            "",
            "## Try it",
            "",
            practice,
            "",
            "## What to do next",
            "",
            f"1. Open the source update and confirm the change for your own {trigger['platform']} account.",
            f"2. Check the key concepts above, starting with {essential_terms[0]['name'] if essential_terms else 'the source update'}.",
            f"3. Walk the [aligned learning path]({base_url}/learning-path/) and use the [knowledge check]({base_url}/quiz/) to test your understanding.",
            "",
            "## Sources",
            "",
            f"- [{trigger['title']}]({trigger['url']}) · {trigger['platform']} · {trigger['date']}",
            *[f"- [{term['name']}]({term['url']})" for term in essential_terms],
        ]
    )

    # -- learning path ----------------------------------------------------------
    path_lines = [
        f"# Learning path — {trigger['title']}",
        "",
        f"**Audience:** {audience} · **Persona:** {persona} · **Estimated time:** {estimated_minutes} minutes · **Concepts:** {len(glossary_steps)}",
        f"**Starts from:** [{trigger['title']}]({trigger['url']}) · {trigger['platform']} · {trigger['date']}",
        f"**Outcome:** Apply this {trigger['platform']} update to a {persona} workflow.",
        "",
        "## What you'll be able to do",
        "",
        "By the end, you'll be able to:",
        "",
        *[f"- {objective}" for objective in objectives],
        "",
        "## How this path works",
        "",
        f"Start with the change itself, learn {count(len(glossary_steps), 'concept')} in sequence, then apply them to a {persona} task. Each step ends with a short check. Finish with the [knowledge check]({base_url}/quiz/).",
        "",
        "## Steps",
        "",
    ]
    for order, step in enumerate(steps, start=1):
        if step.get("is_update"):
            path_lines += [
                f"### {order}. See what changed",
                "",
                f"**What changed.** {step['def']}",
                "",
                f"**Why it matters.** This {trigger['impact']}-impact {trigger['type']} update affects {persona} teams working in {trigger['platform']}. {persona_note}",
                "",
                "**Check your understanding.** In one sentence, say what changed and who is affected. Then compare your answer with the summary above.",
                "",
            ]
        else:
            path_lines += [
                f"### {order}. {step['name']}",
                "",
                f"**What you need to know.** {first_sentence(step['def'], 260)} [Full reference]({step['url']})",
                "",
                f"**Why it matters here.** {step['why']}",
                "",
                f"**Pause and check.** Explain {step['name']} to a {persona} teammate in one sentence. Compare it with the definition above and revisit the full reference if you need more detail.",
                "",
            ]
    apply_order = len(steps) + 1
    path_lines += [
        f"### {apply_order}. Apply it to your work",
        "",
        f"**Your task.** {practice}",
        "",
        f"**Next step.** Take the [knowledge check]({base_url}/quiz/) to check what you remember. Revisit any step where you had to look back.",
        "",
    ]
    if path_ref:
        path_lines += [
            "## Optional glossary reading sequence",
            "",
            f"[{path_ref['title']}]({glossary_path_url(path_ref['slug'])}) — {path_ref.get('description', '')}",
            "",
        ]
    path_lines += [
        "## Continue",
        "",
        f"- [Instructional material]({base_url}/instructional-material/)",
        f"- [Knowledge check]({base_url}/quiz/)",
    ]
    path_md = "\n".join(path_lines)

    # -- quiz -------------------------------------------------------------------
    quiz_lines = [
        f"# Knowledge check — {trigger['title']}",
        "",
        f"**Tier:** Quick Check · **Questions:** {len(questions)} · **Pass bar:** Informal, no gate",
        f"**Traces to:** [Learning path]({base_url}/learning-path/) · [Instructional material]({base_url}/instructional-material/)",
        "",
        "## Questions",
        "",
    ]
    for number, question in enumerate(questions, start=1):
        if question["type"] == "ORDERING":
            quiz_lines += [f"### Question {number} — ordering", "", question["prompt"], ""]
            quiz_lines += [f"- {item}" for item in question["items"]]
        else:
            quiz_lines += [f"### Question {number}", ""]
            for part in question["prompt"].split("\n\n"):
                quiz_lines += [part, ""]
            quiz_lines += [f"- {option['label']}) {option['text']}" for option in question["options"]]
        quiz_lines.append("")
    quiz_lines += ["## Answers and feedback", ""]
    for number, question in enumerate(questions, start=1):
        quiz_lines += [f"### Question {number}", ""]
        if question["type"] == "ORDERING":
            quiz_lines += ["Correct order:", ""]
            quiz_lines += [f"{index}. {name}" for index, name in enumerate(question["answer_order"], start=1)]
            quiz_lines.append("")
        else:
            correct = question["options"][question["answer_index"]]
            quiz_lines += [f"**Correct answer:** {correct['label']}) {correct['text']}", ""]
        quiz_lines += [f"**Feedback:** {question['explanation']}", ""]
    quiz_lines += [
        "## Alignment",
        "",
        "- Each question maps to an objective and the aligned learning path.",
        f"- Objectives: {'; '.join(objectives)}",
        f"- Learning path: {path_step_count} steps, about {estimated_minutes} minutes, generated for this update.",
    ]
    quiz_md = "\n".join(quiz_lines)

    products = {
        "instructional-material": {
            "title": trigger["title"],
            "markdown": material_md,
            "url": f"{base_url}/instructional-material/",
        },
        "learning-path": {
            "title": f"Learning path — {trigger['title']}",
            "markdown": path_md,
            "url": f"{base_url}/learning-path/",
        },
        "quiz": {
            "title": f"Knowledge check — {trigger['title']}",
            "markdown": quiz_md,
            "url": f"{base_url}/quiz/",
        },
    }
    for name, product in products.items():
        _validate_markdown(name, product["markdown"])

    # -- checklist --------------------------------------------------------------
    hype_found = sorted({word for word in HYPE_WORDS if word in (material_md + path_md + quiz_md).lower()})
    quiz_types = {q["type"] for q in questions}
    quiz_trace_ok = all(q["term_slug"] in {step["slug"] for step in steps} for q in questions)
    grounded_ok = all(step.get("is_update") or step.get("grounded") for step in steps)
    feedback_ok = all(q.get("explanation") for q in questions) and "## Answers and feedback" in quiz_md
    learner_text = (material_md + "\n" + path_md).lower()
    path_custom_ok = "existing lms" not in learner_text and "connect to existing lessons" not in learner_text
    path_design_ok = all(
        marker in path_md
        for marker in (
            "## What you'll be able to do",
            "## Steps",
            "**Pause and check.**",
            "Apply it to your work",
            "**Your task.**",
        )
    )
    local_glossary_ok = (
        "gelogabz.github.io/marketplaceglossary" not in (material_md + "\n" + path_md + "\n" + quiz_md)
        and "/glossary/" in path_md
    )
    checklist = [
        {"item": "Source URL and date present", "status": "pass" if trigger["url"] and trigger["date"] else "fail"},
        {"item": "Persona and audience set", "status": "pass" if persona and audience else "fail"},
        {"item": "UX card metadata present (domain, type, status, timestamp, source)", "status": "pass"},
        {"item": "Learning objectives visible and measurable", "status": "pass" if objectives else "fail"},
        {"item": "Persona-specific action included", "status": "pass" if persona_note else "fail"},
        {"item": "Practice or transfer task included", "status": "pass" if "## Try it" in material_md else "fail"},
        {"item": "Learning path terms grounded in the update", "status": "pass" if grounded_ok else "manual"},
        {"item": "Learning path is generated per update, not reused from existing LMS lessons", "status": "pass" if path_custom_ok else "fail"},
        {"item": "Learning path includes objectives, practice, and step checks", "status": "pass" if path_design_ok else "fail"},
        {"item": "Glossary links point to local glossary pages", "status": "pass" if local_glossary_ok else "fail"},
        {"item": "Quiz mixes question types", "status": "pass" if len(quiz_types) > 1 else "warn"},
        {"item": "Quiz includes explanatory feedback", "status": "pass" if feedback_ok else "fail"},
        {"item": "Evaluation plan covers L1/L2 and L3 where required", "status": "pass" if evaluation else "fail"},
        {"item": "Headline names the topic", "status": "pass" if len(trigger["title"].split()) <= 14 else "manual"},
        {"item": "Reader-first lead verified by editor", "status": "manual"},
        {"item": "Every acronym/term explained on first use", "status": "manual"},
        {"item": "No hype words", "status": "pass" if not hype_found else "warn"},
        {"item": "Quiz questions trace to objectives and learning path", "status": "pass" if quiz_trace_ok else "fail"},
        {"item": "Markdown renders through static-site-gen parser", "status": "pass"},
    ]

    manifest = {
        "run_id": run["run_id"],
        "generated_at": stamp,
        "status": "draft",
        "source_update": trigger,
        "guides": guides,
        "writing_plan": report["writing_plan"],
        "status_label": status_label,
        "objectives": objectives,
        "persona_action": persona_note,
        "deadline": deadline or None,
        "practice_task": practice,
        "evaluation": evaluation,
        "products": {
            name: {
                "title": product["title"],
                "url": product["url"],
                "draft_file": f"draft/{name}/index.md",
                "content_file": f"updates/{run['run_id']}/{name}/index.md",
            }
            for name, product in products.items()
        },
        "alignment": {
            "glossary_path": path_ref,
            "learning_path": {
                "kind": "custom-lesson-sequence",
                "steps": path_step_count,
                "estimated_minutes": estimated_minutes,
            },
            "objectives": objectives,
            "path_terms": [
                {
                    "slug": step["slug"],
                    "name": step["name"],
                    "is_update": bool(step.get("is_update")),
                    "grounded": bool(step.get("grounded", step.get("is_update"))),
                }
                for step in steps
            ],
            "quiz_traces": [
                {
                    "question": q["id"],
                    "type": q["type"],
                    "objective_id": q["objective_id"],
                    "term_slug": q["term_slug"],
                    "term_name": q["term_name"],
                }
                for q in questions
            ],
        },
        "quiz_answers": [
            {
                "question": q["id"],
                "type": q["type"],
                "answer": q["answer"],
                "answer_index": q.get("answer_index"),
                "explanation": q["explanation"],
                "objective_id": q["objective_id"],
            }
            for q in questions
        ],
        "checklist": checklist,
    }

    draft_report = {
        "id": f"draft-report-{run['run_id']}",
        "run_id": run["run_id"],
        "type": "draft-review-report",
        "status": "awaiting_products_review",
        "generated_at": stamp,
        "apply_order": "Writing guide for voice/structure, UX outline for layout/card metadata, then sitegen parse check.",
        "guides": guides,
        "trigger": trigger,
        "samples": {
            "objectives": objectives,
            "instructional_material_lead": material_md.split("## What changed for you", 1)[1].strip().split("\n", 1)[0][:420] if "## What changed for you" in material_md else "",
            "practice_task": practice,
            "learning_path_steps": [step["name"] for step in steps],
            "quiz_questions": len(questions),
            "quiz_types": sorted(quiz_types),
            "quiz_sample": {
                "type": questions[0]["type"],
                "prompt": questions[0]["prompt"],
                "options": [option["text"] for option in questions[0].get("options", [])],
                "answer": questions[0]["answer"],
                "explanation": questions[0]["explanation"],
            } if questions else None,
        },
        "evaluation": evaluation,
        "alignment": manifest["alignment"],
        "checklist": checklist,
        "files_after_approval": [
            f"content/updates/{run['run_id']}/{name}/index.md" for name in products
        ],
        "bot_after_approval": "Published instructional material, learning path, and quiz sections will be appended to data/published-vault.jsonl for retrieval.",
        "decision": None,
    }

    draft_md = [
        f"# Draft review report — {run['run_id']}",
        "",
        f"- Generated: {stamp}",
        "- Status: awaiting Gate 2 (final products review)",
        "- Apply order: writing guide → UX outline → sitegen Markdown parser check",
        "",
        "## Guides applied",
        "",
        f"- Writing guide: `{guides['writing_guide']['path']}` (`{guides['writing_guide']['sha256'][:12]}`)",
        f"- UX outline: `{guides['ux_outline']['path']}` (`{guides['ux_outline']['sha256'][:12]}`)",
        f"- Content type: {content_type} · Persona: {persona} · Audience: {audience}",
        "",
        "## Trigger",
        "",
        f"**{trigger['title']}** — {trigger['platform']} · {trigger['date']} · {trigger['url']}",
        "",
        "## Draft samples",
        "",
        "### Instructional material",
        "",
        f"- Title: {products['instructional-material']['title']}",
        f"- Lead: {draft_report['samples']['instructional_material_lead']}",
        "- Objectives:",
        *[f"  - {objective}" for objective in objectives],
        f"- Practice task: {practice}",
        "- Markdown: `draft/instructional-material/index.md`",
        "",
        "### Learning path",
        "",
        f"- Title: {products['learning-path']['title']}",
        f"- Format: custom lesson sequence for this update ({path_step_count} steps, about {estimated_minutes} minutes; no reused LMS lessons)",
        f"- Terms: {', '.join(step['name'] for step in steps)}",
        f"- Glossary sequence: {path_ref['title'] if path_ref else '—'}",
        "- Markdown: `draft/learning-path/index.md`",
        "",
        "### Quiz",
        "",
        f"- Title: {products['quiz']['title']} · {len(questions)} questions · types: {', '.join(sorted(quiz_types))}",
    ]
    if questions:
        draft_md += [
            f"- Sample question ({questions[0]['type']}): {questions[0]['prompt'].split(chr(10) + chr(10), 1)[0]}",
            f"- Options: {', '.join(option['text'] for option in questions[0].get('options', []))}",
            f"- Answer: {questions[0]['answer']}",
            f"- Feedback: {questions[0]['explanation']}",
        ]
    draft_md += [
        "",
        "## Alignment",
        "",
        f"- Learning objectives: {len(objectives)}",
        f"- Learning path: custom lesson sequence, {path_step_count} steps, about {estimated_minutes} minutes",
        f"- Learning path inputs: {len(steps)} terms · glossary path: {path_ref['title'] if path_ref else 'none'}",
        f"- Quiz: {count(len(questions), 'question')} traced to objectives and learning-path terms ({', '.join(sorted(quiz_types))})",
        f"- Evaluation: L1={evaluation['L1']} L2={evaluation['L2']} L3={evaluation['L3']}",
        f"- AI bot: {draft_report['bot_after_approval']}",
        "",
        "## Review checklist",
        "",
        "| Check | Result |",
        "|---|---|",
        *[f"| {_cell(row['item'])} | {row['status']} |" for row in checklist],
        "",
        "## Final Markdown files after Gate 2 approval",
        "",
        *[f"- `{path}`" for path in draft_report["files_after_approval"]],
        "",
        "## Human gate 2 — draft review",
        "",
        f"- Approve: `./run.sh products approve {run['run_id']}`",
        f"- Reject: `./run.sh products reject {run['run_id']} --note \"reason\"`",
        "",
    ]

    return {
        "products": {name: product["markdown"] for name, product in products.items()},
        "manifest": manifest,
        "draft_report": draft_report,
        "draft_report_md": "\n".join(draft_md),
    }

def _append_history(run, stage, action, note):
    stamp = now()
    run["history"].append({"at": stamp, "stage": stage, "action": action, "note": note})
    run["updated_at"] = stamp
    return stamp


def _find_run(run_id):
    run_dir = RUNS_DIR / run_id
    run_path = run_dir / "run.json"
    if not run_path.exists():
        raise SystemExit(f"run not found: {run_id}")
    return run_dir, load_json(run_path)


def _gate_report(run_dir, run, report, approved, note):
    if run["status"] != "awaiting_report_review":
        raise SystemExit(f"run {run['run_id']} is {run['status']}, not awaiting_report_review")
    decision = {"decision": "approved" if approved else "rejected", "at": now(), "note": note or ""}
    run["gate_1_report"] = decision
    report["decision"] = decision
    write_json(run_dir / "report.json", report)


def cmd_report(args):
    run_dir, run = _find_run(args.run_id)
    report = load_json(run_dir / "report.json")
    if args.decision == "reject":
        _gate_report(run_dir, run, report, False, args.note)
        _append_history(run, "gate_1_report", "rejected", args.note or "Report rejected by reviewer.")
        run["status"] = "report_rejected"
        write_json(run_dir / "run.json", run)
        print(f"run_id     {run['run_id']}")
        print("status     report_rejected  (Gate 1)")
        print("drafts     not generated — report was rejected")
        return

    _gate_report(run_dir, run, report, True, args.note)
    _append_history(run, "gate_1_report", "approved", args.note or "Report approved by reviewer.")
    vault = load_vault()
    indexes = Indexes(vault)
    plan = build_draft(run, report, indexes)
    draft_root = run_dir / "draft"
    for name, markdown in plan["products"].items():
        write_text(draft_root / name / "index.md", markdown)
    write_json(draft_root / "manifest.json", plan["manifest"])
    write_json(run_dir / "draft-report.json", plan["draft_report"])
    write_text(run_dir / "draft-report.md", plan["draft_report_md"])
    _append_history(run, "drafting", "drafts_generated", "Instructional material, learning path, and quiz drafted; Gate 2 report ready.")
    run["status"] = "awaiting_products_review"
    write_json(run_dir / "run.json", run)
    print(f"run_id     {run['run_id']}")
    print("status     awaiting_products_review  (Gate 2 — draft report review)")
    print(f"report     {(run_dir / 'draft-report.md').relative_to(POC_ROOT)}")
    print("drafts     " + ", ".join(sorted(plan["products"])))
    print()
    print(f"Next: ./run.sh products approve {run['run_id']}")
    print(f"  or: ./run.sh products reject {run['run_id']} --note \"reason\"")


# ---------------------------------------------------------------------------
# Publishing (runs only after Gate 2 approval)
# ---------------------------------------------------------------------------

def _load_published():
    if PUBLISHED_MANIFEST.exists():
        return load_json(PUBLISHED_MANIFEST)
    return {"updated_at": None, "runs": []}


def _review_log_path():
    if not REVIEW_LOG.is_file():
        return None
    gitignore = POC_ROOT.parents[1] / ".gitignore"
    if gitignore.is_file():
        marker = f"libraries/{POC_ROOT.name}/"
        if any(line.strip() == marker for line in gitignore.read_text(encoding="utf-8").splitlines()):
            return None
    return REVIEW_LOG


def _markdown_sections(md):
    lines = md.splitlines()
    sections = []
    parent = ""
    title = "Overview"
    body = []

    def flush():
        text = "\n".join(body).strip()
        if text:
            heading = f"{parent} — {title}" if parent and title != parent else (title or parent or "Overview")
            sections.append({"title": heading, "text": md_to_text(text)})

    for line in lines:
        if line.startswith("# "):
            continue
        if line.startswith("## "):
            flush()
            parent = line[3:].strip()
            title = parent
            body = []
        elif line.startswith("### "):
            flush()
            title = line[4:].strip()
            body = []
        else:
            body.append(line)
    flush()
    return sections


def _published_units(entry):
    units = []
    for product in ("instructional-material", "learning-path"):
        product_meta = entry["products"][product]
        path = CONTENT_DIR / product_meta["content_file"]
        markdown = path.read_text(encoding="utf-8")
        label = {
            "instructional-material": "Instructional material",
            "learning-path": "Learning path",
        }[product]
        for index, section in enumerate(_markdown_sections(markdown), start=1):
            title = f"{label} — {section['title']}"
            units.append(
                {
                    "id": f"published:{entry['run_id']}:{product}:{index}",
                    "kind": f"published-{product}",
                    "title": title,
                    "text": section["text"],
                    "url": product_meta["url"],
                    "source": product_meta["content_file"],
                    "meta": {
                        "run_id": entry["run_id"],
                        "product": product,
                        "source_update": entry["source_update"]["url"],
                    },
                }
            )
    return units


def rebuild_published_vault():
    published = _load_published()
    units = []
    for entry in published["runs"]:
        units.extend(_published_units(entry))
    with PUBLISHED_VAULT.open("w", encoding="utf-8") as handle:
        for item in units:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")
    return units


def _glossary_term_page(term, updates, paths):
    meta = term["meta"]
    definition = meta.get("def") or term["text"]
    lines = [
        f"# {term['title']}",
        "",
        f"**Platform:** {term_platform_label(meta)} · **Category:** {meta.get('category') or 'Glossary'} · **Level:** {meta.get('difficulty') or 'All levels'} · **Type:** Glossary term",
        "",
        "## Definition",
        "",
        definition,
        "",
        "## Used in",
        "",
    ]
    if updates:
        lines += ["### Updates", ""]
        lines += [
            f"- [{entry['source_update']['title']}]({entry['products']['learning-path']['url']})"
            for entry in updates
        ]
        lines.append("")
    if paths:
        lines += ["### Reading sequences", ""]
        lines += [
            f"- [{path_doc['title']}]({glossary_path_url(path_doc['meta'].get('slug', ''))})"
            for path_doc in paths
        ]
        lines.append("")
    if not updates and not paths:
        lines += ["- No published update uses this term yet.", ""]
    return "\n".join(lines).rstrip() + "\n"


def _glossary_path_page(path_doc, generated_terms):
    meta = path_doc["meta"]
    steps = meta.get("steps", [])
    lines = [
        f"# {path_doc['title']}",
        "",
        f"**Category:** {meta.get('category') or 'Glossary'} · **Level:** {meta.get('level') or 'All levels'} · **Steps:** {len(steps)} · **Type:** Glossary sequence",
        "",
        "## Overview",
        "",
        meta.get("description") or "A short sequence of related glossary concepts.",
        "",
        "## Steps",
        "",
    ]
    for index, step in enumerate(steps, start=1):
        slug = step.get("slug", "")
        name = step.get("name", "")
        why = step.get("why", "")
        label = f"[{name}]({glossary_term_url(slug)})" if slug in generated_terms else name
        lines.append(f"{index}. {label}" + (f" — {why}" if why else ""))
    return "\n".join(lines).rstrip() + "\n"


def write_glossary_pages(published):
    vault = load_vault()
    terms = {item["meta"].get("slug"): item for item in vault if item["kind"] == "term"}
    paths = {item["meta"].get("slug"): item for item in vault if item["kind"] == "path"}
    term_updates = {}
    term_paths = {}
    needed_paths = {}

    for entry in published["runs"]:
        alignment = entry.get("alignment", {})
        for term in alignment.get("path_terms", []):
            if term.get("is_update"):
                continue
            slug = term.get("slug")
            if slug not in terms:
                continue
            bucket = term_updates.setdefault(slug, [])
            if entry not in bucket:
                bucket.append(entry)
            term_paths.setdefault(slug, [])
        glossary_path = alignment.get("glossary_path")
        if glossary_path and glossary_path.get("slug") in paths:
            path_slug = glossary_path["slug"]
            path_doc = paths[path_slug]
            needed_paths[path_slug] = path_doc
            for step in path_doc["meta"].get("steps", []):
                slug = step.get("slug")
                if slug in terms:
                    term_updates.setdefault(slug, [])
                    bucket = term_paths.setdefault(slug, [])
                    if path_doc not in bucket:
                        bucket.append(path_doc)

    glossary_root = CONTENT_DIR / "glossary"
    if glossary_root.exists():
        shutil.rmtree(glossary_root)
    glossary_root.mkdir(parents=True)

    term_slugs = sorted(term_updates, key=lambda slug: terms[slug]["title"].lower())
    generated_terms = set(term_slugs)
    lines = [
        "# Glossary",
        "",
        f"Short references for the {count(len(term_slugs), 'concept')} used by the published updates and their optional reading sequences.",
        "",
        "## Terms",
        "",
    ]
    for slug in term_slugs:
        lines.append(f"- [{terms[slug]['title']}]({glossary_term_url(slug)})")
    lines.append("")
    if needed_paths:
        lines += ["## Reading sequences", ""]
        for path_slug in sorted(needed_paths):
            path_doc = needed_paths[path_slug]
            description = path_doc["meta"].get("description", "")
            lines.append(
                f"- [{path_doc['title']}]({glossary_path_url(path_slug)})"
                + (f" — {description}" if description else "")
            )
        lines.append("")
    write_text(glossary_root / "index.md", "\n".join(lines).rstrip())

    for slug in term_slugs:
        page = _glossary_term_page(terms[slug], term_updates.get(slug, []), term_paths.get(slug, []))
        write_text(glossary_root / local_glossary_slug(slug) / "index.md", page)
    for path_slug in sorted(needed_paths):
        page = _glossary_path_page(needed_paths[path_slug], generated_terms)
        write_text(glossary_root / "paths" / local_glossary_slug(path_slug) / "index.md", page)
    return len(term_slugs), len(needed_paths)


def write_library_index(published):
    lines = [
        "# KM AI Pipeline — Published Library",
        "",
        "Each approved update has three Markdown pages: a lesson, a learning path, and a knowledge check. "
        "The site pages are built from those files.",
        "",
    ]
    if not published["runs"]:
        lines.append("No published runs yet.")
    for entry in sourcegen.sort_published_runs(published["runs"]):
        lines += [
            f"## {entry['source_update']['title']}",
            "",
            f"{entry['source_update']['platform']} · {entry['source_update']['date']} · run `{entry['run_id']}`",
            "",
            f"[Source update]({entry['source_update']['url']})",
            "",
            f"- [Instructional material]({entry['products']['instructional-material']['url']})",
            f"- [Learning path]({entry['products']['learning-path']['url']})",
            f"- [Knowledge check]({entry['products']['quiz']['url']})",
            "",
        ]
    write_text(CONTENT_DIR / "index.md", "\n".join(lines))


def publish_run(run_dir, run, reviewer=""):
    draft_root = run_dir / "draft"
    manifest = load_json(draft_root / "manifest.json")
    stamp = now()
    for product, meta in manifest["products"].items():
        source = draft_root / product / "index.md"
        destination = CONTENT_DIR / meta["content_file"]
        write_text(destination, source.read_text(encoding="utf-8"))
    published = _load_published()
    entry = {
        "run_id": run["run_id"],
        "published_at": stamp,
        "source_update": manifest["source_update"],
        "guides": manifest["guides"],
        "writing_plan": manifest["writing_plan"],
        "products": manifest["products"],
        "alignment": manifest["alignment"],
        "content_dir": f"updates/{run['run_id']}",
    }
    runs = [existing for existing in published["runs"] if existing["run_id"] != run["run_id"]]
    runs.append(entry)
    published["runs"] = sourcegen.sort_published_runs(runs)
    published["updated_at"] = stamp

    write_glossary_pages(published)
    write_library_index(published)
    next_site = POC_ROOT / ".site-next"
    if next_site.exists():
        shutil.rmtree(next_site)
    try:
        pages = sitegen_build.build_site(
            content_dir=CONTENT_DIR,
            output_dir=next_site,
            base_path="/",
            site_title="KM AI Pipeline — Fours Library",
        )
        if SITE_DIR.exists():
            shutil.rmtree(SITE_DIR)
        next_site.rename(SITE_DIR)
    except Exception:
        shutil.rmtree(next_site, ignore_errors=True)
        raise

    manifest["status"] = "published"
    manifest["published_at"] = stamp
    write_json(draft_root / "manifest.json", manifest)
    write_json(PUBLISHED_MANIFEST, published)
    units = rebuild_published_vault()
    log_path = _review_log_path()
    if log_path:
        sourcegen.append_review_log(log_path, entry, POC_ROOT.name, reviewer)
    return pages, len(units), len(published["runs"])


def cmd_products(args):
    run_dir, run = _find_run(args.run_id)
    if run["status"] != "awaiting_products_review":
        raise SystemExit(f"run {run['run_id']} is {run['status']}, not awaiting_products_review")
    decision = {"decision": "approved" if args.decision == "approve" else "rejected", "at": now(), "note": args.note or "", "reviewer": args.reviewer or ""}
    run["gate_2_products"] = decision
    draft_report = load_json(run_dir / "draft-report.json")
    draft_report["decision"] = decision
    write_json(run_dir / "draft-report.json", draft_report)
    if args.decision == "reject":
        _append_history(run, "gate_2_products", "rejected", args.note or "Final products rejected by reviewer.")
        run["status"] = "products_rejected"
        write_json(run_dir / "run.json", run)
        print(f"run_id     {run['run_id']}")
        print("status     products_rejected  (Gate 2)")
        print("site/bot   unchanged — nothing published")
        return

    _append_history(run, "gate_2_products", "approved", args.note or "Draft report approved by reviewer.")
    pages, vault_units, published_runs = publish_run(run_dir, run, decision.get("reviewer", ""))
    _append_history(run, "publishing", "published", "Markdown products published; site rebuilt; bot index updated.")
    run["status"] = "published"
    write_json(run_dir / "run.json", run)
    print(f"run_id     {run['run_id']}")
    print("status     published")
    print(f"content    content/updates/{run['run_id']}/{{instructional-material,learning-path,quiz}}/index.md")
    print(f"site       site/ (built {count(pages, 'page')})")
    print(f"bot        data/published-vault.jsonl ({count(vault_units, 'approved unit')}, {count(published_runs, 'published run')})")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Two-gate topic discovery flow.")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("ingest", help="Refresh vault from glossary sources.").set_defaults(func=lambda args: ingest.main())

    discover = sub.add_parser("discover", help="Kick off topic discovery and generate the Gate 1 report.")
    discover.add_argument("--update-id", help="Specific What's New update id.")
    discover.add_argument("--query", help="Title text or search query for the trigger update.")
    discover.add_argument("--default", action="store_true", help="Pick the highest-scoring recent update.")
    discover.set_defaults(func=cmd_discover)

    report = sub.add_parser("report", help="Gate 1: approve or reject the discovery report.")
    report.add_argument("decision", choices=["approve", "reject"])
    report.add_argument("run_id")
    report.add_argument("--note", default="")
    report.set_defaults(func=cmd_report)

    products = sub.add_parser("products", help="Gate 2: approve or reject the draft products report.")
    products.add_argument("decision", choices=["approve", "reject"])
    products.add_argument("run_id")
    products.add_argument("--note", default="")
    products.add_argument("--reviewer", default="", help="Name of the human reviewer recorded in decisions and the admin review log.")
    products.set_defaults(func=cmd_products)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
