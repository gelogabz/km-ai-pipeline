"""Shared source-grounded content builders for the two-gate library flow.

The flow keeps library-specific knowledge (personas, concept definitions,
how concepts are picked) and passes it in through small hooks. Everything
that turns source sections into a lesson, a learning path, and a quiz lives
here so the boilerplate and every library stay in step.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

CITATION_RE = re.compile(r"\s*\[\d+\](?:\s*\[\d+\])*")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")
ABBREVIATIONS = (
    "e.g.", "i.e.", "etc.", "vs.", "mr.", "mrs.", "ms.", "dr.", "no.",
    "sec.", "st.", "jr.", "sr.", "approx.", "sra.", "gov.",
)
NOISE_CUTS = (
    "Similar posts on daily.dev", "Read more ", "Tags:",
    "View this post on daily.dev", "Paid ", "More from ", "on daily.dev ",
)
NOISE_RE = re.compile(
    r"(https?://|www\.|upvotes|\bcomments\b|Similar posts|View this post|"
    r"Tags:|->|→|```|\bdef \b|\bimport \b|@mcp|__name__|\bif name\b|"
    r"[\{\}]|·|[\u2190-\u2BFF\u2600-\u27BF\uFE0F])"
)

DEFAULT_COPY = {
    "items": "guides",
    "item": "guide",
    "latest_label": "Latest guides",
    "rail_label": "In this guide",
    "source_label": "Source guide",
    "source_desc": "What this guide covers and why it matters.",
    "part_desc": "Open this part of the guide.",
    "filter_aria": "Filter guides by category",
    "categories": "categories",
    "content_type": "How-to guide",
    "source_name": "source",
    "concept_heading": "Key concepts",
    "concept_noun": "concept",
    "concept_noun_plural": "concepts",
    "covers_heading": "What this guide covers",
    "covers_label": "What this guide covers",
    "overview_heading": "See what this guide covers",
    "prepare_heading": "Prepare before you start",
    "prepare_label": "What to prepare",
    "prepare_check": "Name two things you need ready before you start. Compare with the list above and the source guide.",
    "step_check": "Explain in one sentence what steps {first}–{last} ask you to do. Compare with the numbered list above.",
    "step_check_one": "Explain in one sentence what step {first} asks you to do. Compare with the numbered list above.",
    "key_idea_check": "Summarize key idea {number} in your own words. Compare your sentence with the key idea above.",
    "terms_heading": "Terms to know",
    "terms_check": "Pick one {concept_noun} and explain how it connects to “{title}”.",
    "source_check": "confirm the details on the source page",
    "authority_note": "Check the source guide before acting. Details can change; confirm them on the source page.",
    "practice": "You are helping {persona} apply “{title}”. Using the source {item}, name the first concrete thing you need to do and the {concept_noun} that helps. Compare your answer with the Before you start and Steps sections of the source {item}.",
    "objective_cover": "Describe what the “{title}” {item} covers, who it is for, and what it costs.",
    "objective_apply": "Apply the {item} to a task for {persona} by naming the right next step.",
    "quiz_purpose_stem": "Which summary best matches the source {item} “{title}”?",
    "quiz_concept_stem_one": "Which {concept_noun} linked to “{title}” matches this description?",
    "quiz_concept_stem_two": "Imagine you are {persona} working through “{title}”. Which {concept_noun} described below do you need?",
    "quiz_step_prompt": "Put these steps from the “{title}” guide in the order they appear in the source.",
    "glossary_heading": "Concepts",
    "glossary_source_label": "Official page",
    "used_in_label": "Guides",
}


def _sentence_case(text):
    value = str(text or "").strip()
    if not value:
        return value
    first_word = value.split()[0]
    if any(ch.isupper() for ch in first_word[1:]):
        return value
    return value[0].lower() + value[1:]


def a_or_an(noun):
    text = _sentence_case(noun)
    if not text:
        return text
    return ("an " if text[0].lower() in "aeiou" else "a ") + text


def title_case(text):
    value = str(text or "").strip()
    return value[:1].upper() + value[1:] if value else value


def copy_config(workspace):
    config = dict(DEFAULT_COPY)
    config.update(workspace.get("copy") or {})
    if config.get("source_name") in (None, "", "source"):
        config["source_name"] = workspace.get("source_name") or "source"
    return config


def count(n, singular, plural=None):
    noun = singular if n == 1 else (plural or singular + "s")
    return f"{n} {noun}"


def clean_source_text(text):
    value = CITATION_RE.sub("", " ".join(str(text or "").split()))
    return value.strip()


def first_sentence(text, limit=240):
    sentences = split_sentences(text)
    sentence = sentences[0] if sentences else clean_source_text(text)
    if len(sentence) > limit:
        sentence = sentence[:limit].rsplit(" ", 1)[0] + "…"
    return sentence


def split_sentences(text):
    cleaned = clean_source_text(text)
    if not cleaned:
        return []
    parts = SENTENCE_SPLIT_RE.split(cleaned)
    sentences = []
    for part in parts:
        if sentences and sentences[-1].lower().endswith(ABBREVIATIONS):
            sentences[-1] += " " + part
        else:
            sentences.append(part)
    return sentences


def source_items(text, limit=6, max_len=280, split_commas=False):
    items = split_sentences(text)
    if split_commas and len(items) <= 1:
        single = items[0] if items else clean_source_text(text)
        if single.count(",") >= 2:
            items = []
            for part in re.split(r",\s*", single):
                part = re.sub(r"^(?:and|then)\s+", "", part, flags=re.I).strip(" .")
                if part:
                    items.append(part)
    if not items:
        return []
    trimmed = []
    for item in items[:limit]:
        if len(item) > max_len:
            item = item[:max_len].rsplit(" ", 1)[0] + "…"
        trimmed.append(item)
    return trimmed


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
        parts[key] = clean_source_text(text[body_start:end])
    return parts


def overview_text(guide):
    summary = clean_source_text(section_text(guide, "Summary"))
    if summary:
        return summary
    return clean_source_text(guide.get("description") or guide.get("summary") or "")


def step_routes(guide):
    routes = []
    for section in guide.get("sections", []):
        heading = section["heading"]
        if heading == "Steps" or heading.startswith("Steps:") or heading.startswith("Steps ("):
            if heading.startswith("Steps ("):
                label = heading[len("Steps ("):]
                if label.endswith(")"):
                    label = label[:-1]
            else:
                label = heading[len("Steps"):].lstrip(": ").strip()
            routes.append(
                {
                    "heading": heading,
                    "label": label.strip(),
                    "items": source_items(section["text"], limit=12, split_commas=True),
                }
            )
    return routes


def before_items(guide, limit=6):
    return source_items(section_text(guide, "Before you start"), limit=limit)


def _clean_idea_sentences(text):
    value = clean_source_text(text)
    for marker in NOISE_CUTS:
        idx = value.find(marker)
        if idx >= 0:
            value = value[:idx]
    value = value.replace("---", " ")
    clean = []
    for sentence in split_sentences(value):
        sentence = re.sub(r"^(?:TLDR|TL;DR):\s*", "", sentence).strip()
        sentence = re.sub(r":\s+-\s+(?=[\"“'])", ": ", sentence)
        sentence = re.sub(r"\s+-\s+(?=[\"“'])", "; ", sentence)
        sentence = re.sub(r'([\"”])\s+(?=[A-Z])', r"\1. ", sentence)
        if len(sentence.split()) < 6:
            continue
        if not re.match(r"^[A-Z0-9\"“']", sentence):
            continue
        if NOISE_RE.search(sentence):
            continue
        clean.append(sentence)
    return clean


def trim_excerpt(text, max_sentences=2, max_len=300):
    picked = []
    total = 0
    for sentence in _clean_idea_sentences(text):
        if len(picked) >= max_sentences:
            break
        if total + len(sentence) > max_len and picked:
            break
        picked.append(sentence)
        total += len(sentence) + 1
    excerpt = " ".join(picked).strip()
    if len(excerpt) > max_len:
        excerpt = excerpt[:max_len].rsplit(" ", 1)[0] + "…"
    return excerpt


def key_ideas(guide, limit=3, include_summary=True):
    ideas = []
    for section in guide.get("sections", []):
        if not section["heading"].startswith("Key points"):
            continue
        excerpt = trim_excerpt(section["text"], max_sentences=2, max_len=300)
        if excerpt and excerpt not in ideas:
            ideas.append(excerpt)
        if len(ideas) >= limit:
            break
    if include_summary and len(ideas) < limit:
        summary = overview_text(guide)
        for sentence in split_sentences(summary)[1:]:
            if len(sentence) > 40 and sentence not in ideas:
                ideas.append(sentence)
            if len(ideas) >= limit:
                break
    return ideas[:limit]


def lesson_units(guide):
    routes = step_routes(guide)
    if routes:
        units = []
        if len(routes) == 1:
            route = routes[0]
            items = route["items"]
            if len(items) > 2:
                groups = 2 if len(items) <= 4 else 3
                size = max(1, (len(items) + groups - 1) // groups)
                chunks = [items[index:index + size] for index in range(0, len(items), size)]
            else:
                chunks = [items] if items else []
            cursor = 1
            for chunk in chunks[:3]:
                if not chunk:
                    continue
                start, end = cursor, cursor + len(chunk) - 1
                span = f"{start}–{end}" if start != end else f"{start}"
                title = f"Steps: {route['label']} ({span})" if route["label"] else f"Steps {span}"
                units.append(
                    {
                        "kind": "steps",
                        "title": title,
                        "items": [(cursor + offset, item) for offset, item in enumerate(chunk)],
                        "first": start,
                        "last": end,
                    }
                )
                cursor = end + 1
        else:
            for route in routes[:3]:
                items = route["items"][:6]
                if not items:
                    continue
                units.append(
                    {
                        "kind": "steps",
                        "title": f"Steps: {route['label']}" if route["label"] else "Steps",
                        "items": list(enumerate(items, start=1)),
                        "first": 1,
                        "last": len(items),
                    }
                )
        if units:
            return units
    ideas = key_ideas(guide, limit=3)
    if ideas:
        return [
            {"kind": "key_ideas", "title": f"Key idea {index}", "excerpt": excerpt, "number": index}
            for index, excerpt in enumerate(ideas, start=1)
        ]
    overview = overview_text(guide)
    sentences = split_sentences(overview)[:3]
    if sentences:
        return [
            {"kind": "key_ideas", "title": f"Key idea {index}", "excerpt": sentence, "number": index}
            for index, sentence in enumerate(sentences, start=1)
        ]
    return []


def _hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _shuffle(options, key_prefix):
    return sorted(options, key=lambda option: _hash(f"{key_prefix}:{option}"))


def _rotate_if_ordered(items, ordered):
    if items == ordered and len(items) > 1:
        return items[1:] + items[:1]
    return items


def _purpose_question(trigger, guide, indexes, copy):
    correct = first_sentence(guide.get("description") or overview_text(guide), 240)
    others = []
    for other in indexes.guides.values():
        if other["slug"] == guide["slug"]:
            continue
        description = other.get("description") or overview_text(other)
        text = first_sentence(description, 240)
        if text and text != correct and text not in others:
            others.append(text)
    others = _shuffle(others, guide["slug"])[:3]
    options = _shuffle([correct] + others, guide["slug"])
    return {
        "id": "q1",
        "type": "SINGLE_CHOICE",
        "prompt": copy["quiz_purpose_stem"].format(
            title=guide["title"], item=copy["item"]
        ),
        "options": [{"label": chr(ord("a") + i), "text": text} for i, text in enumerate(options)],
        "answer_index": options.index(correct),
        "answer": correct,
        "explanation": f"The source says: “{clean_source_text(guide.get('description') or overview_text(guide))}”",
        "objective_id": "obj1",
        "term_slug": trigger["id"],
        "term_name": copy["source_label"],
        "source_url": trigger["url"],
    }


def _glance_question(trigger, guide, indexes, copy):
    glance = glance_parts(guide)
    templates = {
        "who": "Who is “{title}” for, according to the source {item}?",
        "cost": "What does the source {item} say about the cost of “{title}”?",
        "time": "How long does “{title}” take, according to the source {item}?",
    }
    for field in _shuffle(["who", "cost", "time"], guide["slug"] + ":glance"):
        if not glance.get(field):
            continue
        correct = first_sentence(glance[field], 260)
        others = []
        for other in indexes.guides.values():
            if other["slug"] == guide["slug"]:
                continue
            value = glance_parts(other).get(field)
            if not value:
                continue
            text = first_sentence(value, 260)
            if text and text != correct and text not in others:
                others.append(text)
        if len(others) < 2:
            continue
        options = _shuffle([correct] + _shuffle(others, guide["slug"] + ":" + field)[:3], guide["slug"] + ":" + field)
        stem = templates[field].format(title=guide["title"], item=copy["item"])
        return {
            "id": "q2",
            "type": "SINGLE_CHOICE",
            "prompt": stem,
            "options": [{"label": chr(ord("a") + i), "text": text} for i, text in enumerate(options)],
            "answer_index": options.index(correct),
            "answer": correct,
            "explanation": f"The source says: “{clean_source_text(glance[field])}”",
            "objective_id": "obj1",
            "term_slug": trigger["id"],
            "term_name": copy["source_label"],
            "source_url": trigger["url"],
        }
    categories = []
    for other in indexes.guides.values():
        if other["slug"] != guide["slug"] and other.get("category") not in categories:
            categories.append(other.get("category"))
    others = _shuffle([category for category in categories if category], guide["slug"] + ":category")[:3]
    if guide.get("category") and len(others) >= 2:
        options = _shuffle([guide["category"]] + others, guide["slug"] + ":category")
        prompt = f"Which category does the source {copy['item']} list for “{guide['title']}”?"
        return {
            "id": "q2",
            "type": "SINGLE_CHOICE",
            "prompt": prompt,
            "options": [{"label": chr(ord("a") + i), "text": text} for i, text in enumerate(options)],
            "answer_index": options.index(guide["category"]),
            "answer": guide["category"],
            "explanation": f"The source lists it under {guide['category']}.",
            "objective_id": "obj1",
            "term_slug": trigger["id"],
            "term_name": copy["source_label"],
            "source_url": trigger["url"],
        }
    return None


def _concept_questions(trigger, guide, concepts, indexes, persona, copy, hooks):
    questions = []
    stems = (copy["quiz_concept_stem_one"], copy["quiz_concept_stem_two"])
    for index, unit in enumerate(concepts[:2]):
        distractors = hooks["pick_distractors"](unit)
        names = [unit["title"]] + [item["title"] for item in distractors]
        names.sort(key=lambda name: _hash(f"{unit['id']}:{name}"))
        clue = hooks["concept_clue"](unit)
        stem = stems[index].format(
            title=guide["title"],
            persona=a_or_an(persona),
            concept_noun=copy["concept_noun"],
            item=copy["item"],
        )
        questions.append(
            {
                "id": f"q{len(questions) + 3}",
                "type": "SINGLE_CHOICE",
                "prompt": f"{stem}\n\n“{clue}”",
                "options": [{"label": chr(ord("a") + i), "text": name} for i, name in enumerate(names)],
                "answer_index": names.index(unit["title"]),
                "answer": unit["title"],
                "explanation": f"{unit['title']}: {hooks['concept_definition'](unit)} [Glossary reference]({hooks['glossary_url'](unit['meta']['slug'])})",
                "objective_id": "obj2",
                "term_slug": unit["meta"]["slug"],
                "term_name": unit["title"],
                "source_url": hooks["glossary_url"](unit["meta"]["slug"]),
            }
        )
    return questions


def _ordering_question(trigger, guide, copy, hooks):
    routes = step_routes(guide)
    ordered = []
    prompt = None
    if routes:
        route = routes[0]
        raw_items = route["items"]
        if len(raw_items) < 2 and len(routes) > 1:
            raw_items = routes[1]["items"]
            route = routes[1]
        ordered = [
            item if len(item) <= 140 else item[:140].rsplit(" ", 1)[0] + "…"
            for item in raw_items[:4]
        ]
        prompt = copy["quiz_step_prompt"].format(title=guide["title"], item=copy["item"])
        if route.get("label"):
            prompt += f" Use the “{route['label']}” route."
    if len(ordered) < 2:
        ideas = key_ideas(guide, limit=4, include_summary=False)
        if len(ideas) < 2:
            ideas = key_ideas(guide, limit=4)
        ordered = [
            idea if len(idea) <= 140 else idea[:140].rsplit(" ", 1)[0] + "…"
            for idea in ideas[:4]
        ]
        prompt = copy["quiz_step_prompt"].format(title=guide["title"], item=copy["item"])
    if len(ordered) < 2:
        overview = overview_text(guide)
        ordered = [
            item if len(item) <= 140 else item[:140].rsplit(" ", 1)[0] + "…"
            for item in split_sentences(overview)[:4]
        ]
        prompt = copy["quiz_step_prompt"].format(title=guide["title"], item=copy["item"])
    if len(ordered) < 2:
        return None
    shuffled = _shuffle(ordered, guide["slug"])
    shuffled = _rotate_if_ordered(shuffled, ordered)
    return {
        "id": "q5",
        "type": "ORDERING",
        "prompt": prompt,
        "items": shuffled,
        "answer_order": ordered,
        "answer": ordered,
        "explanation": "The source lists them in this order: " + " → ".join(ordered) + ".",
        "objective_id": "obj2",
        "term_slug": trigger["id"],
        "term_name": copy["source_label"],
    }


def quiz_items(trigger, guide, concepts, indexes, persona, copy, hooks, count_n=5):
    questions = [_purpose_question(trigger, guide, indexes, copy)]
    glance = _glance_question(trigger, guide, indexes, copy)
    if glance:
        questions.append(glance)
    questions.extend(_concept_questions(trigger, guide, concepts, indexes, persona, copy, hooks))
    questions = questions[: count_n - 1]
    while len(questions) < count_n - 1 and concepts:
        # Keep the 4+1 mix even when a source has fewer concepts.
        extra = _concept_questions(trigger, guide, concepts, indexes, persona, copy, hooks)
        for question in extra:
            if len(questions) >= count_n - 1:
                break
            question = dict(question)
            question["id"] = f"q{len(questions) + 1}"
            questions.append(question)
        break
    ordering = _ordering_question(trigger, guide, copy, hooks)
    if ordering:
        ordering["id"] = f"q{len(questions) + 1}"
        questions.append(ordering)
    for number, question in enumerate(questions, start=1):
        question["id"] = f"q{number}"
    return questions[:count_n]


def sort_published_runs(runs):
    """Return published runs newest first by source date, then publish time."""
    return sorted(
        runs,
        key=lambda entry: (
            str((entry.get("source_update") or {}).get("date") or ""),
            str(entry.get("published_at") or ""),
        ),
        reverse=True,
    )


def _md_cell(value):
    return " ".join(str(value or "").split()).replace("|", "\\|")


def append_review_log(log_path, entry, library, reviewer=""):
    """Append one publish row to the internal Markdown review log, if present."""
    path = Path(log_path)
    if not path.is_file():
        return False
    source = entry.get("source_update") or {}
    title = _md_cell(source.get("title") or source.get("slug") or entry.get("run_id"))
    url = str(source.get("url") or "").strip().replace("|", "\\|")
    source_cell = f"[{title}]({url})" if url else title
    products = entry.get("products") or {}
    changed = [
        label
        for key, label in (
            ("instructional-material", "instructional material"),
            ("learning-path", "learning path"),
            ("quiz", "knowledge check"),
        )
        if key in products
    ]
    row = "| " + " | ".join([
        _md_cell(str(entry.get("published_at") or "")[:10]),
        _md_cell(library),
        f"`{_md_cell(entry.get('run_id'))}`",
        source_cell,
        _md_cell(source.get("date") or ""),
        _md_cell(", ".join(changed) or "published products"),
        _md_cell(reviewer or "not recorded"),
    ]) + " |\n"
    text = path.read_text(encoding="utf-8")
    if text and not text.endswith("\n"):
        text += "\n"
    path.write_text(text + row, encoding="utf-8")
    return True


def build_products(trigger, guide, concepts, indexes, persona, audience, copy, run_id, hooks):
    base_url = f"/updates/{run_id}"
    essential = concepts[:3]
    overview = overview_text(guide)
    concept_noun = copy["concept_noun"]
    concept_noun_plural = copy["concept_noun_plural"]
    format_args = {
        "title": guide["title"],
        "item": copy["item"],
        "persona": a_or_an(persona),
        "agency": guide.get("agency", ""),
        "concept_noun": concept_noun,
        "source_name": copy["source_name"],
    }
    objectives = [
        copy["objective_cover"].format(**format_args),
        "Identify " + count(len(essential), f"key {concept_noun}", f"key {concept_noun_plural}")
        + (": " + ", ".join(unit["title"] for unit in essential) + "." if essential else "."),
        copy["objective_apply"].format(**format_args),
    ]
    practice = copy["practice"].format(**format_args)
    persona_note = copy["authority_note"].format(**format_args)
    questions = quiz_items(trigger, guide, concepts, indexes, persona, copy, hooks)
    glance = glance_parts(guide)
    glance_lines = []
    for key, label in (("who", "Who this is for"), ("cost", "What it costs"), ("time", "How long it takes")):
        if glance.get(key):
            glance_lines.append(f"- **{label}:** {first_sentence(glance[key], 240)}")
    if not glance_lines:
        glance_lines = [f"- {first_sentence(overview, 240)}"]

    concept_lines = [
        f"- {unit['title']} — {first_sentence(hooks['concept_definition'](unit), 200)} "
        f"[Full reference]({hooks['glossary_url'](unit['meta']['slug'])})"
        for unit in essential
    ] or [f"- No related {concept_noun} matched this {copy['item']}."]

    material_md = "\n".join(
        [
            f"# {guide['title']}",
            "",
            f"**Category:** {guide['category']} · **Type:** {copy['content_type']} · **Audience:** {audience} · **Persona:** {persona}",
            f"**Reviewed:** {guide['last_reviewed']} · **Status:** CURRENT · **Source:** [{copy['source_label']}]({guide['url']})",
            "",
            "## What you'll be able to do",
            "",
            "By the end, you'll be able to:",
            "",
            *[f"- {objective}" for objective in objectives],
            "",
            f"## {copy['covers_heading']}",
            "",
            overview,
            "",
            "## At a glance",
            "",
            *glance_lines,
            "",
            f"## What this means for {persona}",
            "",
            persona_note,
            "",
            f"## {copy['concept_heading']}",
            "",
            *concept_lines,
            "",
            "## Try it",
            "",
            practice,
            "",
            "## What to do next",
            "",
            f"1. Open the [{copy['source_label']}]({guide['url']}) and {copy['source_check']}.",
            f"2. Check the {concept_noun_plural} above, starting with {essential[0]['title'] if essential else 'the source'}.",
            f"3. Walk the [aligned learning path]({base_url}/learning-path/) and use the [knowledge check]({base_url}/quiz/) to test your understanding.",
            "",
            "## Sources",
            "",
            f"- [{guide['title']}]({guide['url']}) · {copy['source_name']} · {guide['last_reviewed']}",
            *[
                f"- [{unit['title']}]({hooks['glossary_url'](unit['meta']['slug'])})"
                for unit in essential
            ],
        ]
    )

    source_units = lesson_units(guide)
    path_titles = [
        copy["overview_heading"],
        copy["prepare_heading"],
    ] + [unit["title"] for unit in source_units] + [copy["terms_heading"], "Apply it to your work"]
    path_step_count = 2 + len(source_units) + 2
    estimated_minutes = path_step_count * 3
    prep_items = before_items(guide)
    prep_body = [f"- {item}" for item in prep_items] if prep_items else [f"- {persona_note}"]

    path_lines = [
        f"# Learning path — {guide['title']}",
        "",
        f"**Audience:** {audience} · **Persona:** {persona} · **Estimated time:** {estimated_minutes} minutes · **{title_case(concept_noun_plural)}:** {len(concepts)}",
        f"**Starts from:** [{guide['title']}]({guide['url']}) · {guide['category']} · {guide['last_reviewed']}",
        f"**Outcome:** Use the “{guide['title']}” {copy['item']} to choose the right next step as {a_or_an(persona)}.",
        "",
        "## What you'll be able to do",
        "",
        "By the end, you'll be able to:",
        "",
        *[f"- {objective}" for objective in objectives],
        "",
        "## How this path works",
        "",
        f"Start with what this {copy['item']} covers, get ready, work through the source's own steps or key ideas, then check the {concept_noun_plural} and apply it to a task for {a_or_an(persona)}. Each step ends with a short check. Finish with the [knowledge check]({base_url}/quiz/).",
        "",
        "## Steps",
        "",
        f"### 1. {copy['overview_heading']}",
        "",
        f"**{copy['covers_label']}.** {overview}",
        "",
        f"**Why it matters.** {persona_note}",
        "",
        f"**Check your understanding.** In one sentence, say who this {copy['item']} is for and what it covers. Compare with the overview above.",
        "",
        f"### 2. {copy['prepare_heading']}",
        "",
        f"**{copy['prepare_label']}.**",
        "",
        *prep_body,
        "",
        f"**Pause and check.** {copy['prepare_check']}",
        "",
    ]

    order = 3
    for unit in source_units:
        path_lines += [f"### {order}. {unit['title']}", ""]
        if unit["kind"] == "steps":
            path_lines += [f"{number}. {item}" for number, item in unit["items"]]
            path_lines.append("")
            if unit["first"] == unit["last"]:
                check = copy["step_check_one"].format(first=unit["first"])
            else:
                check = copy["step_check"].format(first=unit["first"], last=unit["last"])
            path_lines += [f"**Pause and check.** {check}", ""]
        else:
            path_lines += [
                f"**Key idea.** {unit['excerpt']}",
                "",
                f"**Pause and check.** {copy['key_idea_check'].format(number=unit['number'])}",
                "",
            ]
        order += 1

    terms_order = order
    term_lines = [
        f"- **{unit['title']}** — {first_sentence(hooks['concept_definition'](unit), 220)} "
        f"[Full reference]({hooks['glossary_url'](unit['meta']['slug'])})"
        for unit in concepts
    ] or [f"- No related {concept_noun} matched this {copy['item']}."]
    path_lines += [
        f"### {terms_order}. {copy['terms_heading']}",
        "",
        *term_lines,
        "",
        f"**Pause and check.** {copy['terms_check'].format(concept_noun=concept_noun, title=guide['title'])}",
        "",
        f"### {terms_order + 1}. Apply it to your work",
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
        "instructional-material": {
            "title": guide["title"],
            "markdown": material_md,
            "url": f"{base_url}/instructional-material/",
        },
        "learning-path": {
            "title": f"Learning path — {guide['title']}",
            "markdown": path_md,
            "url": f"{base_url}/learning-path/",
        },
        "quiz": {
            "title": f"Knowledge check — {guide['title']}",
            "markdown": quiz_md,
            "url": f"{base_url}/quiz/",
        },
    }
    return {
        "products": products,
        "objectives": objectives,
        "practice": practice,
        "persona_note": persona_note,
        "questions": questions,
        "glance_lines": glance_lines,
        "path_step_count": path_step_count,
        "estimated_minutes": estimated_minutes,
        "path_titles": path_titles,
    }
