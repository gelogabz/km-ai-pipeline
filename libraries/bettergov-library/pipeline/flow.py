"""Two-gate flow for the BetterGov library.

    ./run.sh ingest
    ./run.sh discover --query "passport"      # or --guide passport, or --default
    ./run.sh report approve <run-id>          # Gate 1
    ./run.sh products approve <run-id>        # Gate 2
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
GUIDES_FILE = DATA_DIR / "guides.json"
WORKSPACE_FILE = POC_ROOT / "workspace.json"

sys.path.insert(0, str(POC_ROOT / "bot"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(POC_ROOT / "sitegen"))

from retrieval import BM25Index, tokenize  # noqa: E402
from blockmarkdown import extract_title, markdown_to_html_node  # noqa: E402
import build as sitegen_build  # noqa: E402
import ingest  # noqa: E402

GLOSSARY_ROOT = "/glossary"
GENERIC_TOKENS = {
    "guide", "bettergov", "ph", "philippine", "philippines", "service", "services",
    "apply", "application", "get", "getting", "your", "online", "register", "registering",
    "request", "requesting", "pay", "paying", "file", "filing", "renew", "renewing",
    "new", "first", "time", "update", "updates", "check", "help", "about", "more",
}
HYPE_WORDS = ("exciting", "powerful", "seamlessly", "game-changing")
PERSONA_HINTS = (
    (("passport",), "First-time or renewing applicant"),
    (("nbi",), "Clearance applicant"),
    (("tin", "itr", "bir-1701", "vat"), "Taxpayer or business owner"),
    (("psa", "cenomar", "marriage"), "Record requester"),
    (("drivers",), "Licensed driver"),
    (("philhealth",), "PhilHealth member"),
    (("sss-claim", "umid"), "SSS member"),
    (("pagibig",), "Pag-IBIG member"),
    (("dti", "sec", "mayors"), "Business owner"),
    (("title-transfer", "amilyar"), "Property owner"),
)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, payload):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def write_text(path, text):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(text.rstrip() + "\n", encoding="utf-8")


def slugify(text):
    value = "".join(char.lower() if char.isalnum() else "-" for char in str(text))
    while "--" in value:
        value = value.replace("--", "-")
    return value.strip("-") or "item"


def count(n, singular, plural=None):
    noun = singular if n == 1 else (plural or singular + "s")
    return f"{n} {noun}"


def significant_tokens(text):
    return {
        token for token in tokenize(text)
        if len(token) >= 3 and token not in GENERIC_TOKENS
    }


def local_glossary_slug(slug):
    return slugify(slug)


def glossary_url(slug):
    return f"{GLOSSARY_ROOT}/{local_glossary_slug(slug)}/"


def load_vault():
    with DATA_DIR.joinpath("vault.jsonl").open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def load_parsed_guides():
    return load_json(GUIDES_FILE)


def load_workspace():
    return load_json(WORKSPACE_FILE)


def as_doc(item):
    return SimpleNamespace(
        id=item["id"], title=item["title"], text=item["text"],
        url=item.get("url", ""), kind=item.get("kind", ""), meta=item.get("meta", {}),
    )


def _cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def first_sentence(text, limit=240):
    parts = re.split(r"(?<=[.!?])\s+", " ".join(str(text or "").split()))
    sentence = parts[0] if parts and parts[0] else " ".join(str(text or "").split())
    if len(sentence) > limit:
        sentence = sentence[:limit].rsplit(" ", 1)[0] + "…"
    return sentence


def md_to_text(md):
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", md)
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"[*_`>]+", "", text)
    return re.sub(r"\s+", " ", text).strip()


def relevance_dots(score):
    filled = max(1, min(5, round((score / 8) * 5)))
    return "●" * filled + "○" * (5 - filled)


def section_text(guide, heading):
    for section in guide.get("sections", []):
        if section["heading"] == heading:
            return section["text"]
    return ""


def glance_parts(guide):
    text = section_text(guide, "At a glance")
    labels = {
        "who": "Who this is for:",
        "cost": "What it costs:",
        "time": "How long it takes:",
    }
    parts = {}
    for key, label in labels.items():
        start = text.find(label)
        if start < 0:
            continue
        body_start = start + len(label)
        ends = [
            text.find(other, body_start)
            for other in labels.values()
            if text.find(other, body_start) >= 0
        ]
        end = min(ends) if ends else len(text)
        parts[key] = text[body_start:end].strip()
    return parts


def choose_persona(guide):
    haystack = f"{guide['slug']} {guide['title']}".lower()
    for keys, persona in PERSONA_HINTS:
        if any(key in haystack for key in keys):
            return persona
    return "Service user"


def concept_definition(unit):
    meta = unit["meta"]
    if unit["kind"] == "service":
        category = meta.get("category") or "government"
        subcategory = meta.get("subcategory") or ""
        area = f" under {subcategory}" if subcategory else ""
        return (
            f"{unit['title']} is a {category} service{area} listed in the bettergov.ph directory. "
            "Open the official service page to check requirements and apply."
        )
    if unit["kind"] == "agency":
        return unit["text"]
    if unit["kind"] == "office":
        return unit["text"]
    return unit["text"]


def record_from_guide(guide):
    return {
        "id": f"guide:{guide['slug']}",
        "slug": guide["slug"],
        "title": guide["title"],
        "summary": guide["description"],
        "description": guide["description"],
        "platform": guide["category"],
        "category": guide["category"],
        "agency": guide["agency"],
        "date": guide["last_reviewed"],
        "type": "How-to guide",
        "impact": "reference",
        "url": guide["url"],
        "read_minutes": guide["read_minutes"],
        "steps_count": guide["steps_count"],
    }


class Indexes:
    def __init__(self, vault, guides, workspace):
        self.vault = vault
        self.guides = {guide["slug"]: guide for guide in guides}
        self.workspace = workspace
        self.guide_units = {
            item["meta"]["slug"]: item for item in vault if item["kind"] == "guide"
        }
        self.concepts = [
            item for item in vault if item["kind"] in ("service", "office", "agency")
        ]
        self.concept_by_slug = {item["meta"]["slug"]: item for item in self.concepts}
        self.concept_by_id = {item["id"]: item for item in self.concepts}
        self.concept_index = BM25Index([as_doc(item) for item in self.concepts])
        self.guide_index = BM25Index([as_doc(item) for item in self.guide_units.values()])

    def related_concepts(self, guide, limit=4):
        mapped = self.workspace.get("topic_concepts", {}).get(guide["slug"])
        if mapped:
            picked = [self.concept_by_slug[slug] for slug in mapped if slug in self.concept_by_slug]
            if picked:
                return picked[:limit]

        query = " ".join([guide["title"], guide["description"], section_text(guide, "At a glance")[:600]])
        title_tokens = significant_tokens(f"{guide['title']} {guide['description']}")
        hits = self.concept_index.search(query, k=60)
        picked, seen = [], set()
        for doc, _ in hits:
            if doc.id in seen:
                continue
            if title_tokens & significant_tokens(doc.title):
                picked.append(doc)
                seen.add(doc.id)
            if len(picked) >= limit:
                break
        for doc, _ in hits:
            if len(picked) >= limit:
                break
            if doc.id not in seen:
                picked.append(doc)
                seen.add(doc.id)
        return [self.concept_by_id[doc.id] for doc in picked[:limit]]


def score_guide(guide, indexes, latest_date):
    concepts = indexes.related_concepts(guide)
    depth_pts = 3 if guide["read_minutes"] >= 5 else 2 if guide["read_minutes"] == 4 else 1
    step_pts = 2 if guide["steps_count"] >= 10 else 1 if guide["steps_count"] >= 6 else 0
    service_pts = 2 if len(concepts) >= 3 else 1 if concepts else 0
    reviewed = date.fromisoformat(guide["last_reviewed"]) if guide["last_reviewed"] else latest_date
    fresh_pts = 1 if (latest_date - reviewed).days <= 90 else 0
    total = depth_pts + step_pts + service_pts + fresh_pts
    breakdown = [
        {"factor": "Guide depth", "points": depth_pts, "max": 3, "reason": f"Guide is {count(guide['read_minutes'], 'minute')} to read."},
        {"factor": "Step coverage", "points": step_pts, "max": 2, "reason": f"Guide lists {count(guide['steps_count'], 'step')} across its routes."},
        {"factor": "Service coverage", "points": service_pts, "max": 2, "reason": f"{count(len(concepts), 'related service or agency', 'related services or agencies')} support the path."},
        {"factor": "Freshness", "points": fresh_pts, "max": 1, "reason": f"Guide last reviewed {guide['last_reviewed']}."},
    ]
    return {
        "guide": guide,
        "record": record_from_guide(guide),
        "score": total,
        "route": "recommend" if total >= 5 else "hold",
        "breakdown": breakdown,
        "concepts": concepts,
    }


def find_guide(guides, slug=None, query=None):
    if slug:
        for guide in guides:
            if guide["slug"] == slug or f"guide:{guide['slug']}" == slug:
                return guide
        raise SystemExit(f"guide not found: {slug}")
    if query:
        lowered = query.lower()
        for guide in guides:
            if lowered in guide["title"].lower() or lowered in guide["slug"].lower() or lowered in guide["description"].lower():
                return guide
        docs = [
            SimpleNamespace(id=g["slug"], title=g["title"], text=f"{g['description']} {section_text(g, 'At a glance')}", kind="guide", meta={}, url=g["url"])
            for g in guides
        ]
        hits = BM25Index(docs).search(query, k=1)
        if not hits:
            raise SystemExit(f"no guide matched query: {query}")
        slug = hits[0][0].id
        return next(g for g in guides if g["slug"] == slug)
    raise SystemExit("discover needs --query, --guide, or --default")


def _pick_distractors(correct, concepts, indexes, count_n=3):
    query = f"{correct['title']} {correct['text']}"
    hits = indexes.concept_index.search(query, k=80)
    same = []
    rest = []
    seen = {correct["id"]}
    for doc, _ in hits:
        if doc.id in seen:
            continue
        seen.add(doc.id)
        unit = indexes.concept_by_id.get(doc.id)
        if not unit:
            continue
        if unit["kind"] == correct["kind"] and unit["meta"].get("category") == correct["meta"].get("category"):
            same.append(unit)
        else:
            rest.append(unit)
    pool = same if len(same) >= count_n else same + rest
    if len(pool) < count_n:
        pool += [
            unit for unit in concepts
            if unit["id"] != correct["id"] and unit not in pool
        ]
    pool.sort(key=lambda unit: hashlib.sha256(f"{correct['id']}:{unit['id']}".encode("utf-8")).hexdigest())
    return pool[:count_n]


def quiz_items(trigger, guide, concepts, indexes, persona, count_n=5):
    questions = []
    correct_summary = first_sentence(guide["description"], 240)
    other_descriptions = [
        first_sentence(other["description"], 240)
        for other in indexes.guides.values()
        if other["slug"] != guide["slug"] and other["description"] != guide["description"]
    ]
    others = sorted(
        set(other_descriptions),
        key=lambda text: hashlib.sha256(f"{guide['slug']}:{text}".encode("utf-8")).hexdigest(),
    )[:3]
    options = [correct_summary] + others
    options.sort(key=lambda text: hashlib.sha256(f"{guide['slug']}:{text}".encode("utf-8")).hexdigest())
    questions.append(
        {
            "id": "q1",
            "type": "SINGLE_CHOICE",
            "prompt": f"A {persona} asks what the “{guide['title']}” guide covers. Which summary matches the source guide?",
            "options": [{"label": chr(ord("a") + i), "text": text} for i, text in enumerate(options)],
            "answer_index": options.index(correct_summary),
            "answer": correct_summary,
            "explanation": f"The source guide says: “{guide['description']}”",
            "objective_id": "obj1",
            "term_slug": trigger["id"],
            "term_name": "Source guide",
            "source_url": trigger["url"],
        }
    )

    concept_limit = 3 if len(concepts) >= 4 else max(0, count_n - 2)
    for unit in concepts[:concept_limit]:
        if len(questions) >= count_n:
            break
        distractors = _pick_distractors(unit, indexes.concepts, indexes)
        names = [unit["title"]] + [item["title"] for item in distractors]
        names.sort(key=lambda name: hashlib.sha256(f"{unit['id']}:{name}".encode("utf-8")).hexdigest())
        questions.append(
            {
                "id": f"q{len(questions) + 1}",
                "type": "SINGLE_CHOICE",
                "prompt": (
                    f"Your {persona} teammate needs the right service or agency for “{guide['title']}”. "
                    "Which entry matches this description?\n\n"
                    f"“{first_sentence(concept_definition(unit), 280)}”\n\n"
                    "Which service or agency should you point them to?"
                ),
                "options": [{"label": chr(ord("a") + i), "text": name} for i, name in enumerate(names)],
                "answer_index": names.index(unit["title"]),
                "answer": unit["title"],
                "explanation": f"{unit['title']}: {concept_definition(unit)} [Glossary reference]({glossary_url(unit['meta']['slug'])})",
                "objective_id": "obj2",
                "term_slug": unit["meta"]["slug"],
                "term_name": unit["title"],
                "source_url": glossary_url(unit["meta"]["slug"]),
            }
        )

    if len(concepts) >= 2 and len(questions) < count_n:
        ordered_units = concepts[:4]
        ordered_names = [unit["title"] for unit in ordered_units]
        shuffled = sorted(
            ordered_names,
            key=lambda name: hashlib.sha256(f"{guide['slug']}:{name}".encode("utf-8")).hexdigest(),
        )
        questions.append(
            {
                "id": f"q{len(questions) + 1}",
                "type": "ORDERING",
                "prompt": "Put these services or agencies in the order they appear in the learning path.",
                "items": shuffled,
                "answer_order": ordered_names,
                "answer": ordered_names,
                "explanation": "The learning path orders them as: " + " → ".join(ordered_names) + ".",
                "objective_id": "obj2",
                "term_slug": ordered_units[0]["meta"]["slug"],
                "term_name": ordered_units[0]["title"],
            }
        )
    return questions[:count_n]


def _validate_markdown(name, md):
    try:
        markdown_to_html_node(md)
        extract_title(md)
    except Exception as error:
        raise SystemExit(f"draft markdown failed static-site-gen parser ({name}): {error}")


def build_draft(run, report, indexes):
    trigger = report["trigger"]
    guide = indexes.guides[trigger["slug"]]
    stamp = now()
    guides = report["writing_plan"]["guides"]
    content_type = report["writing_plan"]["content_type"]
    persona = report["writing_plan"]["persona"]
    audience = report["writing_plan"]["ux_audience"]
    dots = relevance_dots(report["score"]["total"])
    base_url = f"/updates/{run['run_id']}"
    concepts = indexes.related_concepts(guide)
    essential = concepts[:3]
    mapping = indexes.workspace.get("topic_concepts", {}).get(guide["slug"])
    concepts_grounded = bool(mapping and all(unit["meta"]["slug"] in mapping for unit in concepts))

    objectives = [
        f"Describe what the “{guide['title']}” guide covers, who it is for, and what it costs.",
        "Identify " + count(len(essential), "key service or agency", "key services or agencies")
        + (": " + ", ".join(unit["title"] for unit in essential) + "." if essential else "."),
        f"Apply the guide to a {persona} scenario by naming the right next step.",
    ]
    practice = (
        f"You are helping a {persona} prepare for “{guide['title']}”. Using the guide, "
        "name the first document or appointment they need and the service or agency that handles it. "
        "Compare your answer with the Before you start and Steps sections of the source guide."
    )
    persona_note = (
        f"Check the “Before you start” list and the official {guide['agency']} link before acting. "
        "Fees, requirements, and appointment slots can change; confirm them on the source guide."
    )
    questions = quiz_items(trigger, guide, concepts, indexes, persona)
    l3 = "Optional 7-day follow-up: ask the learner which step they completed or still need to prepare."
    evaluation = {
        "L1": "Informal reaction check after reading; no gate.",
        "L2": f"{count(len(questions), 'question')} knowledge check with explanatory feedback.",
        "L3": l3,
    }
    glance = glance_parts(guide)
    glance_lines = []
    for key, label in (("who", "Who this is for"), ("cost", "What it costs"), ("time", "How long it takes")):
        if glance.get(key):
            glance_lines.append(f"- **{label}:** {first_sentence(glance[key], 240)}")
    if not glance_lines:
        glance_lines = [f"- {first_sentence(guide['description'], 240)}"]

    concept_lines = [
        f"- {unit['title']} — {first_sentence(concept_definition(unit), 200)} [Full reference]({glossary_url(unit['meta']['slug'])})"
        for unit in essential
    ] or ["- No related service or agency matched this guide."]

    material_md = "\n".join(
        [
            f"# {guide['title']}",
            "",
            f"**Category:** {guide['category']} · **Type:** {content_type} · **Audience:** {audience} · **Persona:** {persona}",
            f"**Reviewed:** {guide['last_reviewed']} · **Status:** CURRENT · **Relevancy:** {dots} · **Source:** [bettergov.ph guide]({guide['url']})",
            "",
            "## What you'll be able to do",
            "",
            "By the end, you'll be able to:",
            "",
            *[f"- {objective}" for objective in objectives],
            "",
            "## What this guide covers",
            "",
            guide["description"],
            "",
            "## At a glance",
            "",
            *glance_lines,
            "",
            f"## What this means for {persona}",
            "",
            persona_note,
            "",
            "## Key services and agencies",
            "",
            *concept_lines,
            "",
            "## Try it",
            "",
            practice,
            "",
            "## What to do next",
            "",
            f"1. Open the [source guide]({guide['url']}) and confirm fees, requirements, and appointment details.",
            f"2. Check the services and agencies above, starting with {essential[0]['title'] if essential else 'the source guide'}.",
            f"3. Walk the [aligned learning path]({base_url}/learning-path/) and use the [knowledge check]({base_url}/quiz/) to test your understanding.",
            "",
            "## Sources",
            "",
            f"- [{guide['title']}]({guide['url']}) · bettergov.ph · {guide['last_reviewed']}",
            *[f"- [{unit['title']}]({glossary_url(unit['meta']['slug'])})" for unit in essential],
        ]
    )

    path_step_count = len(concepts) + 3
    estimated_minutes = path_step_count * 3
    before_preview = first_sentence(section_text(guide, "Before you start"), 320) or persona_note
    path_lines = [
        f"# Learning path — {guide['title']}",
        "",
        f"**Audience:** {audience} · **Persona:** {persona} · **Estimated time:** {estimated_minutes} minutes · **Concepts:** {len(concepts)}",
        f"**Starts from:** [{guide['title']}]({guide['url']}) · {guide['category']} · {guide['last_reviewed']}",
        f"**Outcome:** Use the “{guide['title']}” guide to choose the right next step as a {persona}.",
        "",
        "## What you'll be able to do",
        "",
        "By the end, you'll be able to:",
        "",
        *[f"- {objective}" for objective in objectives],
        "",
        "## How this path works",
        "",
        f"Start with what this guide covers, check the services that support it, review what to prepare, then apply the guide to a {persona} task. Each step ends with a short check. Finish with the [knowledge check]({base_url}/quiz/).",
        "",
        "## Steps",
        "",
        "### 1. See what this guide covers",
        "",
        f"**What this guide covers.** {guide['description']}",
        "",
        f"**Why it matters.** {persona_note}",
        "",
        "**Check your understanding.** In one sentence, say who this guide is for and what it covers. Compare with the description above.",
        "",
    ]
    for order, unit in enumerate(concepts, start=2):
        if unit["kind"] == "service":
            why = f"Use this entry when a {persona} needs the official service page or route connected to “{guide['title']}”."
        else:
            why = f"Use this entry to confirm the official contact details and website for “{guide['title']}”."
        path_lines += [
            f"### {order}. {unit['title']}",
            "",
            f"**What you need to know.** {first_sentence(concept_definition(unit), 260)} [Full reference]({glossary_url(unit['meta']['slug'])})",
            "",
            f"**Why it matters here.** {why}",
            "",
            f"**Pause and check.** Explain what {unit['title']} helps you do and when a {persona} would use it. Compare with the description above and revisit the full reference if you need more detail.",
            "",
        ]
    prepare_order = len(concepts) + 2
    apply_order = len(concepts) + 3
    path_lines += [
        f"### {prepare_order}. Check what you need before you start",
        "",
        f"**What to prepare.** {before_preview}",
        "",
        "**Check your understanding.** Name the first two items you need before starting. Compare with the list above and the source guide.",
        "",
        f"### {apply_order}. Apply it to your work",
        "",
        f"**Your task.** {practice}",
        "",
        f"**Next step.** Take the [knowledge check]({base_url}/quiz/) to check what you remember. Revisit any step where you had to look back.",
        "",
        "## Continue",
        "",
        f"- [Instructional material]({base_url}/instructional-material/)",
        f"- [Knowledge check]({base_url}/quiz/)",
    ]
    path_md = "\n".join(path_lines)

    quiz_lines = [
        f"# Knowledge check — {guide['title']}",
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
        f"- Learning path: {path_step_count} steps, about {estimated_minutes} minutes, generated for this topic.",
    ]
    quiz_md = "\n".join(quiz_lines)

    products = {
        "instructional-material": {"title": guide["title"], "markdown": material_md, "url": f"{base_url}/instructional-material/"},
        "learning-path": {"title": f"Learning path — {guide['title']}", "markdown": path_md, "url": f"{base_url}/learning-path/"},
        "quiz": {"title": f"Knowledge check — {guide['title']}", "markdown": quiz_md, "url": f"{base_url}/quiz/"},
    }
    for name, product in products.items():
        _validate_markdown(name, product["markdown"])

    hype_found = sorted({word for word in HYPE_WORDS if word in (material_md + path_md + quiz_md).lower()})
    quiz_types = {q["type"] for q in questions}
    concept_slugs = {unit["meta"]["slug"] for unit in concepts}
    quiz_trace_ok = all(q["term_slug"] in concept_slugs or q["term_slug"] == trigger["id"] for q in questions)
    feedback_ok = all(q.get("explanation") for q in questions) and "## Answers and feedback" in quiz_md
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
    local_glossary_ok = "/glossary/" in material_md and "/glossary/" in path_md and "/glossary/" in quiz_md
    checklist = [
        {"item": "Source URL and reviewed date present", "status": "pass" if guide["url"] and guide["last_reviewed"] else "fail"},
        {"item": "Persona and audience set", "status": "pass" if persona and audience else "fail"},
        {"item": "Metadata present (category, type, status, reviewed date, relevancy)", "status": "pass"},
        {"item": "Learning objectives visible and measurable", "status": "pass" if objectives else "fail"},
        {"item": "Persona-specific action included", "status": "pass" if persona_note else "fail"},
        {"item": "Practice or transfer task included", "status": "pass" if "## Try it" in material_md else "fail"},
        {"item": "Learning path concepts grounded in the guide", "status": "pass" if concepts_grounded else "manual"},
        {"item": "Learning path is generated for this topic, not reused from a fixed course", "status": "pass"},
        {"item": "Learning path includes objectives, practice, and step checks", "status": "pass" if path_design_ok else "fail"},
        {"item": "Glossary links point to local glossary pages", "status": "pass" if local_glossary_ok else "fail"},
        {"item": "Quiz mixes question types", "status": "pass" if len(quiz_types) > 1 else "warn"},
        {"item": "Quiz includes explanatory feedback", "status": "pass" if feedback_ok else "fail"},
        {"item": "Evaluation plan covers L1/L2 and L3 where required", "status": "pass" if evaluation else "fail"},
        {"item": "Headline names the topic", "status": "pass" if len(guide["title"].split()) <= 14 else "manual"},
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
        "status_label": "CURRENT",
        "relevancy": {"score": report["score"]["total"], "max": 8, "dots": dots},
        "objectives": objectives,
        "persona_action": persona_note,
        "deadline": None,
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
            "glossary_path": None,
            "learning_path": {
                "kind": "custom-lesson-sequence",
                "steps": path_step_count,
                "estimated_minutes": estimated_minutes,
            },
            "objectives": objectives,
            "path_terms": [
                {
                    "slug": unit["meta"]["slug"],
                    "name": unit["title"],
                    "is_update": False,
                    "grounded": bool(mapping),
                }
                for unit in concepts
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
        "apply_order": "Writing guide for voice/structure, UX outline for layout and metadata, then sitegen parse check.",
        "guides": guides,
        "trigger": trigger,
        "samples": {
            "objectives": objectives,
            "instructional_material_lead": guide["description"],
            "practice_task": practice,
            "learning_path_steps": [unit["title"] for unit in concepts],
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
        "bot_after_approval": "Published instructional material and learning path sections will be appended to data/published-vault.jsonl for retrieval.",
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
        f"**{guide['title']}** — bettergov.ph · {guide['category']} · {guide['last_reviewed']} · {guide['url']}",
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
        f"- Format: custom lesson sequence for this topic ({path_step_count} steps, about {estimated_minutes} minutes)",
        f"- Concepts: {', '.join(unit['title'] for unit in concepts)}",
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
        f"- Services and agencies: {', '.join(unit['title'] for unit in concepts) or 'none'}",
        f"- Quiz: {count(len(questions), 'question')} traced to objectives and learning-path concepts ({', '.join(sorted(quiz_types))})",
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


def _guide_info(path):
    raw = path.read_text(encoding="utf-8")
    heading = next((line.lstrip("# ").strip() for line in raw.splitlines() if line.startswith("# ")), path.stem)
    return {
        "path": str(path.relative_to(WORKSPACE)),
        "title": heading,
        "sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
    }


def load_guides():
    workspace_guides = POC_ROOT / "style"
    writing = workspace_guides / "writing-guide.md"
    ux = workspace_guides / "ux-outline.md"
    if not writing.exists():
        writing.parent.mkdir(parents=True, exist_ok=True)
        writing.write_text("# Writing guide\n\nPlain-language source-grounded guides.\n", encoding="utf-8")
    if not ux.exists():
        ux.write_text("# UX outline\n\nLead with what the guide covers, then objectives and steps.\n", encoding="utf-8")
    return {"writing_guide": _guide_info(writing), "ux_outline": _guide_info(ux)}


def cmd_discover(args):
    vault = load_vault()
    guides = load_parsed_guides()
    workspace = load_workspace()
    indexes = Indexes(vault, guides, workspace)
    guide_list = list(indexes.guides.values())
    latest = max(date.fromisoformat(g["last_reviewed"]) for g in guide_list if g["last_reviewed"])

    if args.guide or args.query:
        guide = find_guide(guide_list, args.guide, args.query)
        selected = score_guide(guide, indexes, latest)
    else:
        candidates = [score_guide(g, indexes, latest) for g in guide_list]
        selected = max(candidates, key=lambda c: (c["score"], c["guide"]["last_reviewed"], c["guide"]["slug"]))

    trigger = selected["record"]
    alternatives = []
    pool = [
        score_guide(g, indexes, latest)
        for g in guide_list
        if g["slug"] != selected["guide"]["slug"]
    ]
    pool.sort(key=lambda c: (-c["score"], -date.fromisoformat(c["guide"]["last_reviewed"]).toordinal(), c["guide"]["slug"]))
    for candidate in pool[:4]:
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

    persona = choose_persona(selected["guide"])
    content_type = "How-to guide"
    rationale = (
        f"Selected “{guide['title']}” ({guide['category']}, bettergov.ph). "
        f"Its score is {selected['score']}/8, routing it as {selected['route']}. "
        f"{count(len(selected['concepts']), 'related service or agency', 'related services or agencies')} support a custom learning path for this topic. "
        "Gate 1 must approve this report before any draft is generated."
    )
    proposed = {
        "instructional_material": {
            "title": f"{guide['title']}: what the guide covers",
            "format": "Markdown lesson using writing guide + UX outline",
        },
        "learning_path": {
            "title": f"Learning path — {guide['title']}",
            "format": "Custom lesson sequence generated for this topic; no reused LMS lessons",
            "format_note": "Built from the source guide sections and grounded bettergov.ph services or agencies",
            "terms": [unit["title"] for unit in selected["concepts"]],
            "glossary_path": None,
        },
        "quiz": {
            "title": f"Knowledge check — {guide['title']}",
            "questions": 5,
            "traces_to": "aligned learning path concepts",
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
            "Discovery: read the bettergov.ph guides snapshot and selected the trigger guide.",
            "Snap/diff: compared the guide against bettergov.ph services, offices, and agency records.",
            "Mediation: scored guide depth, step coverage, service coverage, and freshness.",
            "Report: prepared rationale, alternatives, and proposed products for Gate 1.",
        ],
        "score": {"total": selected["score"], "max": 8, "route": selected["route"], "breakdown": selected["breakdown"]},
        "rationale": rationale,
        "writing_plan": {
            "content_type": content_type,
            "persona": persona,
            "ux_audience": "Public",
            "guides": load_guides(),
        },
        "related_terms": [
            {
                "slug": unit["meta"]["slug"],
                "id": unit["id"],
                "name": unit["title"],
                "def": concept_definition(unit),
                "url": glossary_url(unit["meta"]["slug"]),
                "match_score": None,
                "title_overlap": True,
            }
            for unit in selected["concepts"]
        ],
        "glossary_path": None,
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
        "## Trigger guide",
        "",
        f"**{guide['title']}**",
        "",
        f"- Category: {guide['category']}",
        f"- Agency: {guide['agency']}",
        f"- Reviewed: {guide['last_reviewed']}",
        f"- Source: {guide['url']}",
        "",
        guide["description"],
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
        f"- UX audience: Public",
        f"- Writing guide: `{report['writing_plan']['guides']['writing_guide']['path']}`",
        f"- UX outline: `{report['writing_plan']['guides']['ux_outline']['path']}`",
        "",
        "## Related services and agencies",
        "",
    ]
    for unit in selected["concepts"]:
        report_md.append(f"- **{unit['title']}** — {concept_definition(unit)} ([source]({unit['url']}))")
    report_md += [
        "",
        "## Proposed draft products (generated only after Gate 1 approval)",
        "",
        f"- **Instructional material:** {proposed['instructional_material']['title']}",
        f"  - {proposed['instructional_material']['format']}",
        f"- **Learning path:** {proposed['learning_path']['title']}",
        f"  - {proposed['learning_path']['format']}",
        f"  - Terms: {', '.join(proposed['learning_path']['terms'])}",
        f"- **Quiz:** {proposed['quiz']['title']} — {proposed['quiz']['questions']} questions",
        "",
        "## Alternatives considered",
        "",
        "| Score | Reviewed | Category | Title | Why not selected |",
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
        f"- Approve: `./run.sh report approve {run_id}`",
        f"- Reject: `./run.sh report reject {run_id} --note \"reason\"`",
        "",
    ]
    run = {
        "run_id": run_id,
        "created_at": now(),
        "updated_at": now(),
        "status": "awaiting_report_review",
        "trigger": trigger,
        "history": [{"at": now(), "stage": "discovery", "action": "report_generated", "note": "Gate 1 report ready."}],
    }
    write_json(run_dir / "report.json", report)
    write_text(run_dir / "report.md", "\n".join(report_md))
    write_json(run_dir / "run.json", run)
    print(f"run_id     {run_id}")
    print("status     awaiting_report_review  (Gate 1 — report review)")
    print(f"report     {(run_dir / 'report.md').relative_to(POC_ROOT)}")
    print(f"trigger    {trigger['title']}  [{trigger['platform']} · {trigger['date']}]")
    print(f"score      {selected['score']}/8 — {selected['route']}")
    print()
    print(f"Next: ./run.sh report approve {run_id}")
    print(f"  or: ./run.sh report reject {run_id} --note \"reason\"")


# Publishing / gates ---------------------------------------------------------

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
    guides = load_parsed_guides()
    workspace = load_workspace()
    indexes = Indexes(vault, guides, workspace)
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


def _load_published():
    if PUBLISHED_MANIFEST.exists():
        return load_json(PUBLISHED_MANIFEST)
    return {"updated_at": None, "runs": []}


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
        label = {"instructional-material": "Instructional material", "learning-path": "Learning path"}[product]
        for index, section in enumerate(_markdown_sections(markdown), start=1):
            units.append(
                {
                    "id": f"published:{entry['run_id']}:{product}:{index}",
                    "kind": f"published-{product}",
                    "title": f"{label} — {section['title']}",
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


def write_glossary_pages(published):
    vault = load_vault()
    concepts = {
        item["meta"]["slug"]: item
        for item in vault
        if item["kind"] in ("service", "office", "agency")
    }
    uses = {}
    for entry in published["runs"]:
        for term in entry.get("alignment", {}).get("path_terms", []):
            slug = term.get("slug")
            if slug in concepts:
                uses.setdefault(slug, [])
                if entry not in uses[slug]:
                    uses[slug].append(entry)

    glossary_root = CONTENT_DIR / "glossary"
    if glossary_root.exists():
        shutil.rmtree(glossary_root)
    glossary_root.mkdir(parents=True)

    slugs = sorted(uses, key=lambda slug: concepts[slug]["title"].lower())
    lines = [
        "# Glossary",
        "",
        f"Short references for the {count(len(slugs), 'service or agency', 'services or agencies')} used by the published guides.",
        "",
        "## Services and agencies",
        "",
    ]
    for slug in slugs:
        lines.append(f"- [{concepts[slug]['title']}]({glossary_url(slug)})")
    lines.append("")
    write_text(glossary_root / "index.md", "\n".join(lines).rstrip())

    for slug in slugs:
        unit = concepts[slug]
        meta = unit["meta"]
        lines = [
            f"# {unit['title']}",
            "",
            f"**Type:** {meta.get('type', unit['kind'].title())} · **Category:** {meta.get('category') or 'Government'} · **Area:** {meta.get('subcategory') or 'Directory'} · **Source:** [Official page]({unit['url']})",
            "",
            "## Definition",
            "",
            concept_definition(unit),
            "",
            "## Used in",
            "",
            "### Guides",
            "",
        ]
        for entry in uses[slug]:
            lines.append(
                f"- [{entry['source_update']['title']}]({entry['products']['learning-path']['url']})"
            )
        lines.append("")
        write_text(glossary_root / local_glossary_slug(slug) / "index.md", "\n".join(lines).rstrip())


def write_library_index(published):
    lines = [
        "# BetterGov.ph — Published Library",
        "",
        "Each approved guide has three Markdown pages: a lesson, a learning path, and a knowledge check. "
        "The site pages are built from those files.",
        "",
    ]
    if not published["runs"]:
        lines.append("No published runs yet.")
    for entry in published["runs"]:
        lines += [
            f"## {entry['source_update']['title']}",
            "",
            f"{entry['source_update']['platform']} · {entry['source_update']['date']} · run `{entry['run_id']}`",
            "",
            f"[Source guide]({entry['source_update']['url']})",
            "",
            f"- [Instructional material]({entry['products']['instructional-material']['url']})",
            f"- [Learning path]({entry['products']['learning-path']['url']})",
            f"- [Knowledge check]({entry['products']['quiz']['url']})",
            "",
        ]
    write_text(CONTENT_DIR / "index.md", "\n".join(lines))


def publish_run(run_dir, run):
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
    published["runs"] = [existing for existing in published["runs"] if existing["run_id"] != run["run_id"]]
    published["runs"].insert(0, entry)
    published["updated_at"] = stamp

    write_glossary_pages(published)
    write_library_index(published)
    workspace = load_workspace()
    next_site = POC_ROOT / ".site-next"
    if next_site.exists():
        shutil.rmtree(next_site)
    try:
        pages = sitegen_build.build_site(
            content_dir=CONTENT_DIR,
            output_dir=next_site,
            base_path="/",
            site_title=workspace.get("site_title", "KM AI Pipeline — BetterGov Library"),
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
    return pages, len(units), len(published["runs"])


def cmd_products(args):
    run_dir, run = _find_run(args.run_id)
    if run["status"] != "awaiting_products_review":
        raise SystemExit(f"run {run['run_id']} is {run['status']}, not awaiting_products_review")
    decision = {"decision": "approved" if args.decision == "approve" else "rejected", "at": now(), "note": args.note or ""}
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
    pages, vault_units, published_runs = publish_run(run_dir, run)
    _append_history(run, "publishing", "published", "Markdown products published; site rebuilt; bot index updated.")
    run["status"] = "published"
    write_json(run_dir / "run.json", run)
    print(f"run_id     {run['run_id']}")
    print("status     published")
    print(f"content    content/updates/{run['run_id']}/{{instructional-material,learning-path,quiz}}/index.md")
    print(f"site       site/ (built {count(pages, 'page')})")
    print(f"bot        data/published-vault.jsonl ({count(vault_units, 'approved unit')}, {count(published_runs, 'published run')})")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Two-gate bettergov.ph topic discovery flow.")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("ingest", help="Refresh vault from the bettergov.ph snapshot.").set_defaults(func=lambda args: ingest.main())

    discover = sub.add_parser("discover", help="Kick off topic discovery and generate the Gate 1 report.")
    discover.add_argument("--guide", help="Guide slug, e.g. passport.")
    discover.add_argument("--query", help="Title text or search query for a guide.")
    discover.add_argument("--default", action="store_true", help="Pick the highest-scoring guide.")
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
    products.set_defaults(func=cmd_products)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
