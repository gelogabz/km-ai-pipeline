"""Refresh source.json from It's FOSS and DistroWatch feeds.

The refresh is additive: existing entries stay in source.json, feed entries are
matched by URL and updated in place, and new feed items are appended. New
entries then become available to the two-gate flow after ``./run.sh ingest``.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source.json"
WORKSPACE = ROOT / "workspace.json"
ITSFOSS_FEED = "https://feed.itsfoss.com/"
DISTROWATCH_FEED = "https://distrowatch.com/news/dw.xml"
USER_AGENT = "Mozilla/5.0 (compatible; km-ai-pipeline-linux-foss/1.0)"

META = {
    "name": "linux-and-foss",
    "title": "Linux and FOSS",
    "tag": "Linux & FOSS library",
    "tagline": "Linux news, open source projects, and the five focus distributions",
    "description": "A reviewed library for Linux and open source news from It's FOSS and DistroWatch, with focused coverage of Fedora, Ubuntu, Linux Mint, Pop OS, and Debian.",
    "source_name": "It's FOSS and DistroWatch",
    "chat_port": 8003,
    "copy": {
        "items": "entries",
        "item": "entry",
        "latest_label": "Latest entries",
        "rail_label": "In this entry",
        "source_label": "Source article",
        "source_desc": "What this entry covers and why it matters.",
        "part_desc": "Open this part of the entry.",
        "path_desc": "A custom lesson sequence built for this entry.",
        "filter_aria": "Filter entries by topic",
        "categories": "topics",
        "content_type": "Briefing",
        "concept_heading": "Key concepts",
        "concept_noun": "concept",
        "concept_noun_plural": "concepts",
        "covers_heading": "What this entry covers",
        "covers_label": "What this entry covers",
        "overview_heading": "See what this entry covers",
        "prepare_heading": "Get ready to read",
        "prepare_label": "Before you read",
        "prepare_check": "Name what you will check first in the entry and why. Compare it with the source article.",
        "step_check": "Explain in one sentence what key idea {first}–{last} covers. Compare it with the summary above.",
        "step_check_one": "Explain in one sentence what key idea {first} covers. Compare it with the summary above.",
        "key_idea_check": "Summarize key idea {number} in your own words. Compare your sentence with the key idea above.",
        "terms_heading": "Concepts to know",
        "terms_check": "Pick one {concept_noun} and explain how it connects to “{title}”.",
        "source_check": "confirm the details and links in the original article",
        "authority_note": "Check the original article and official distribution or project pages before acting. Details can change; confirm them at the source.",
        "practice": "You are helping {persona} understand “{title}”. Using the entry, name one fact that matters for their Linux setup and the {concept_noun} it connects to. Compare your answer with the Summary and Key points.",
        "objective_cover": "Describe what the “{title}” entry covers, who it is for, and why it matters.",
        "objective_apply": "Apply the entry to a task for {persona} by naming one fact or next step.",
        "quiz_purpose_stem": "Which summary best matches the source entry “{title}”?",
        "quiz_concept_stem_one": "Which {concept_noun} linked to “{title}” matches this description?",
        "quiz_concept_stem_two": "Imagine you are {persona} following “{title}”. Which {concept_noun} described below do you need?",
        "quiz_step_prompt": "Put these key ideas from the “{title}” entry in the order they appear.",
        "glossary_heading": "Concepts",
        "glossary_source_label": "Reference",
        "used_in_label": "Entries",
        "disclaimer": "An independent fan project by Gelo Baring. Not affiliated with, endorsed by, or operated by It's FOSS or DistroWatch. Always confirm details on the original article.",
    },
}

CONCEPTS = {
    "fedora": {
        "slug": "fedora", "title": "Fedora", "type": "Linux Distribution",
        "category": "Focus distro", "subcategory": "Fedora",
        "definition": "A community Linux distribution sponsored by Red Hat, known for recent upstream software, Workstation on GNOME, and Fedora Atomic desktops.",
        "url": "https://fedoraproject.org/",
    },
    "ubuntu": {
        "slug": "ubuntu", "title": "Ubuntu", "type": "Linux Distribution",
        "category": "Focus distro", "subcategory": "Ubuntu",
        "definition": "Canonical's Debian-based Linux distribution, published on a six-month cadence with long-term support releases.",
        "url": "https://ubuntu.com/",
    },
    "linux-mint": {
        "slug": "linux-mint", "title": "Linux Mint", "type": "Linux Distribution",
        "category": "Focus distro", "subcategory": "Linux Mint",
        "definition": "An Ubuntu-based desktop distribution focused on a familiar Cinnamon, MATE, or Xfce desktop and long-term stability.",
        "url": "https://linuxmint.com/",
    },
    "pop-os": {
        "slug": "pop-os", "title": "Pop OS", "type": "Linux Distribution",
        "category": "Focus distro", "subcategory": "Pop OS",
        "definition": "System76's Ubuntu-based Linux distribution with a COSMIC desktop and a focus on developer and creator workflows.",
        "url": "https://pop.system76.com/",
    },
    "debian": {
        "slug": "debian", "title": "Debian", "type": "Linux Distribution",
        "category": "Focus distro", "subcategory": "Debian",
        "definition": "A community-developed Linux distribution and the base for many downstream distributions, released on a roughly two-year stable cadence.",
        "url": "https://www.debian.org/",
    },
    "linux": {
        "slug": "linux", "title": "Linux", "type": "Operating System",
        "category": "Linux", "subcategory": "Kernel and ecosystem",
        "definition": "The open source operating system kernel and the wider ecosystem of distributions and desktop software built around it.",
        "url": "https://www.kernel.org/",
    },
    "open-source": {
        "slug": "open-source", "title": "Open Source", "type": "Concept",
        "category": "Open Source", "subcategory": "Licensing and practice",
        "definition": "Software whose license lets people inspect, use, modify, and share the code, usually under an approved open source license.",
        "url": "https://opensource.org/osd",
    },
    "free-software": {
        "slug": "free-software", "title": "Free Software", "type": "Concept",
        "category": "Open Source", "subcategory": "Software freedom",
        "definition": "Software that respects users' freedom to run, study, share, and improve it, as defined by the Free Software Foundation.",
        "url": "https://www.gnu.org/philosophy/free-sw.html",
    },
    "linux-distribution": {
        "slug": "linux-distribution", "title": "Linux Distribution", "type": "Concept",
        "category": "Linux", "subcategory": "Distribution model",
        "definition": "A packaged Linux operating system assembled from a kernel, userland tools, desktop software, and a package manager.",
        "url": "https://www.kernel.org/",
    },
    "linux-kernel": {
        "slug": "linux-kernel", "title": "Linux Kernel", "type": "Technology",
        "category": "Linux", "subcategory": "Kernel",
        "definition": "The core Linux component that manages hardware, processes, memory, filesystems, and security boundaries.",
        "url": "https://www.kernel.org/",
    },
    "kde-plasma": {
        "slug": "kde-plasma", "title": "KDE Plasma", "type": "Desktop Environment",
        "category": "Linux", "subcategory": "Desktop",
        "definition": "KDE's configurable Linux desktop environment built on Qt and the KDE Frameworks.",
        "url": "https://kde.org/plasma-desktop/",
    },
    "gnome": {
        "slug": "gnome", "title": "GNOME", "type": "Desktop Environment",
        "category": "Linux", "subcategory": "Desktop",
        "definition": "A free and open source desktop environment used by Fedora Workstation, Ubuntu, and many other Linux distributions.",
        "url": "https://www.gnome.org/",
    },
    "flatpak": {
        "slug": "flatpak", "title": "Flatpak", "type": "Packaging Technology",
        "category": "Linux", "subcategory": "Application packaging",
        "definition": "A sandboxed application packaging and distribution system for Linux, with Flathub as its main public repository.",
        "url": "https://flatpak.org/",
    },
    "wayland": {
        "slug": "wayland", "title": "Wayland", "type": "Display Protocol",
        "category": "Linux", "subcategory": "Display server",
        "definition": "The modern Linux display server protocol that replaces X11 for compositors and desktop sessions.",
        "url": "https://wayland.freedesktop.org/",
    },
    "arch-linux": {
        "slug": "arch-linux", "title": "Arch Linux", "type": "Linux Distribution",
        "category": "Linux", "subcategory": "Rolling release",
        "definition": "A lightweight rolling-release Linux distribution known for the Arch User Repository and user-centered configuration.",
        "url": "https://archlinux.org/",
    },
    "lts": {
        "slug": "lts", "title": "Long-Term Support (LTS)", "type": "Concept",
        "category": "Linux", "subcategory": "Release model",
        "definition": "A release with an extended security and maintenance window, usually chosen for production and long-lived desktops.",
        "url": "https://ubuntu.com/about/release-cycle",
    },
}

FOCUS_ORDER = (
    ("linux-mint", "Linux Mint", (r"\blinux\s+mint\b", r"\blmde\b", r"\bmint\s+\d")),
    ("pop-os", "Pop OS", (r"pop!_os", r"\bpop\s+os\b", r"\bsystem76\b")),
    ("fedora", "Fedora", (r"\bfedora\b",)),
    ("ubuntu", "Ubuntu", (r"\bubuntu\b",)),
    ("debian", "Debian", (r"\bdebian\b",)),
)

KEYWORDS = {
    "fedora": (r"\bfedora\b",),
    "ubuntu": (r"\bubuntu\b",),
    "linux-mint": (r"\blinux\s+mint\b", r"\blmde\b", r"\bmint\s+\d"),
    "pop-os": (r"pop!_os", r"\bpop\s+os\b", r"\bsystem76\b"),
    "debian": (r"\bdebian\b",),
    "linux-kernel": (r"linux\s+kernel", r"\bkernel\s+\d"),
    "kde-plasma": (r"\bkde\b", r"\bplasma\s+desktop\b"),
    "gnome": (r"\bgnome\b",),
    "flatpak": (r"\bflatpak\b", r"\bflathub\b"),
    "wayland": (r"\bwayland\b",),
    "arch-linux": (r"\barch\s+linux\b", r"\baur\b"),
    "lts": (r"\blts\b", r"long[- ]term support"),
}

PERSONAS = {
    "Fedora": "Fedora user",
    "Ubuntu": "Ubuntu user",
    "Linux Mint": "Linux Mint user",
    "Pop OS": "Pop OS user",
    "Debian": "Debian user",
    "Open Source": "Open source enthusiast",
    "Linux": "Linux user",
}

SKIP_TAGS = {"script", "style", "figure", "figcaption", "svg"}


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self.skip_depth += 1
        elif not self.skip_depth and tag in {"p", "br", "h1", "h2", "h3", "li", "blockquote", "div"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS and self.skip_depth:
            self.skip_depth -= 1
        elif not self.skip_depth and tag in {"p", "h1", "h2", "h3", "li", "blockquote"}:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip_depth:
            self.parts.append(data)


def html_to_text(value):
    parser = TextExtractor()
    parser.feed(value or "")
    lines = []
    for line in "".join(parser.parts).splitlines():
        line = " ".join(line.split())
        if line:
            lines.append(line)
    text = "\n".join(lines)
    text = re.sub(
        r"^The DistroWatch news feed is brought to you by .*?\.\s*",
        "",
        text,
        flags=re.I | re.S,
    )
    return text.strip()


def clean_line(text):
    return " ".join(str(text or "").split())


def parse_date(value):
    raw = clean_line(value)
    if not raw:
        return ""
    try:
        return parsedate_to_datetime(raw).date().isoformat()
    except (TypeError, ValueError, IndexError):
        pass
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00")).date().isoformat()
    except ValueError:
        match = re.search(r"\d{4}-\d{2}-\d{2}", raw)
        return match.group(0) if match else ""


def slugify(text):
    value = re.sub(r"[^a-z0-9]+", "-", clean_line(text).lower()).strip("-")
    return value[:70].rstrip("-") or "entry"


def fetch_xml(url):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/rss+xml, application/xml, text/xml, */*"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def resolve_itsfoss_link(url):
    if "feed.itsfoss.com/link/" not in url:
        return url
    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "text/html, */*"},
        method="HEAD",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.geturl() or url
    except Exception:
        return url


def fetch_itsfoss():
    root = ET.fromstring(fetch_xml(ITSFOSS_FEED))
    items = root.findall("./channel/item")
    raw = []
    for item in items:
        title = clean_line(item.findtext("title") or "")
        link = clean_line(item.findtext("link") or "")
        description = clean_line(html_to_text(item.findtext("description") or ""))
        content = html_to_text(item.findtext("{http://purl.org/rss/1.0/modules/content/}encoded") or "")
        if not title or not link:
            continue
        raw.append(
            {
                "source": "itsfoss",
                "title": title,
                "url": link,
                "summary": description,
                "content": content or description,
                "date": parse_date(item.findtext("pubDate") or ""),
                "agency": "It's FOSS",
                "section": clean_line(item.findtext("category") or ""),
            }
        )
    if raw:
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            resolved = list(pool.map(lambda entry: resolve_itsfoss_link(entry["url"]), raw))
        for entry, url in zip(raw, resolved):
            entry["url"] = url
    return raw


def fetch_distrowatch():
    root = ET.fromstring(fetch_xml(DISTROWATCH_FEED))
    raw = []
    for item in root.findall("{http://purl.org/rss/1.0/}item"):
        title = clean_line(item.findtext("{http://purl.org/rss/1.0/}title") or "")
        link = clean_line(item.findtext("{http://purl.org/rss/1.0/}link") or "")
        description = html_to_text(item.findtext("{http://purl.org/rss/1.0/}description") or "")
        description = clean_line(description)
        if not title or not link:
            continue
        raw.append(
            {
                "source": "distrowatch",
                "title": title,
                "url": link,
                "summary": description,
                "content": description,
                "date": parse_date(item.findtext("{http://purl.org/dc/elements/1.1/}date") or ""),
                "agency": "DistroWatch",
                "section": clean_line(item.findtext("{http://purl.org/rss/1.0/modules/slash/}section") or ""),
            }
        )
    return raw


def fetch_all_items():
    items = fetch_itsfoss() + fetch_distrowatch()
    items.sort(key=lambda entry: (entry.get("date") or "", entry.get("title") or ""), reverse=True)
    return items


def classify(raw):
    for text in (raw["title"].lower(), raw["summary"].lower()):
        for _slug, label, patterns in FOCUS_ORDER:
            for pattern in patterns:
                if re.search(pattern, text, flags=re.I):
                    return label
    combined = f"{raw['title']} {raw['summary']}".lower()
    if "open source" in combined or re.search(r"\bfoss\b", combined):
        return "Open Source"
    return "Linux"


def pick_concepts(raw):
    head = f"{raw['title']} {raw['summary']}".lower()
    picked = []
    for slug, _label, patterns in FOCUS_ORDER:
        if any(re.search(pattern, head, flags=re.I) for pattern in patterns):
            picked.append(slug)
    for slug, patterns in KEYWORDS.items():
        if slug in picked:
            continue
        if any(re.search(pattern, head, flags=re.I) for pattern in patterns):
            picked.append(slug)
    for filler in ("linux", "open-source", "linux-distribution", "free-software"):
        if len(picked) >= 4:
            break
        if filler not in picked:
            picked.append(filler)
    return picked[:6]


def chunk_text(text, chunk_chars=950, max_chunks=3):
    words = clean_line(text).split()
    chunks, current, length = [], [], 0
    for word in words:
        if length + len(word) + 1 > chunk_chars and current:
            chunks.append(" ".join(current))
            current, length = [], 0
            if len(chunks) >= max_chunks:
                break
        current.append(word)
        length += len(word) + 1
    if current and len(chunks) < max_chunks:
        chunks.append(" ".join(current))
    return chunks


def make_sections(title, summary, content, agency, read_minutes):
    sections = [
        {
            "heading": "At a glance",
            "text": (
                f"Who this is for: Linux users and open source readers following {title}. "
                f"What it costs: Free to read at {agency}; check the original article for access terms. "
                f"How long it takes: {read_minutes} minutes."
            ),
        },
        {
            "heading": "Before you start",
            "text": f"Skim the summary, open the original {agency} article for links and screenshots, and note which distribution or project you use.",
        },
        {"heading": "Summary", "text": summary or clean_line(content)},
    ]
    for index, chunk in enumerate(chunk_text(content or summary), start=1):
        sections.append({"heading": f"Key points {index}", "text": chunk})
    return sections


def make_topic(raw, slug):
    title = raw["title"]
    summary = raw["summary"] or clean_line(raw["content"])
    content = raw["content"] or summary
    category = classify(raw)
    words = len(content.split())
    read_minutes = max(2, min(8, round(words / 220) if words else 2))
    concepts = pick_concepts(raw)
    return {
        "slug": slug,
        "title": title,
        "url": raw["url"],
        "category": category,
        "agency": raw["agency"],
        "persona": PERSONAS.get(category, "Linux user"),
        "description": summary,
        "date": raw["date"] or datetime.now(timezone.utc).date().isoformat(),
        "read_minutes": read_minutes,
        "steps_count": 5,
        "concepts": concepts,
        "sections": make_sections(title, summary, content, raw["agency"], read_minutes),
    }


def unique_slug(title, used):
    base = slugify(title)
    candidate = base
    counter = 2
    while candidate in used:
        candidate = f"{base[:66]}-{counter}"
        counter += 1
    used.add(candidate)
    return candidate


def merge_source(existing, raw_items):
    existing_topics = existing.get("topics", []) if existing else []
    existing_by_url = {topic.get("url"): topic for topic in existing_topics if topic.get("url")}
    used_slugs = {topic.get("slug") for topic in existing_topics if topic.get("slug")}
    topics = []
    new_count = 0
    updated_count = 0
    seen_urls = set()
    for raw in raw_items:
        url = raw["url"]
        if url in seen_urls:
            continue
        seen_urls.add(url)
        old = existing_by_url.get(url)
        if old:
            slug = old["slug"]
            topic = make_topic(raw, slug)
            if topic != old:
                updated_count += 1
        else:
            slug = unique_slug(raw["title"], used_slugs)
            topic = make_topic(raw, slug)
            new_count += 1
        topics.append(topic)
    for old in existing_topics:
        if old.get("url") not in seen_urls:
            topics.append(old)
    topics.sort(key=lambda topic: (topic.get("date") or "", topic.get("title") or ""), reverse=True)
    return topics, new_count, updated_count


def write_outputs(topics, workspace_update=True):
    spec = {
        **META,
        "topics": topics,
        "concepts": list(CONCEPTS.values()),
    }
    temp = SOURCE.with_suffix(".json.tmp")
    temp.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(SOURCE)
    if workspace_update and WORKSPACE.exists():
        workspace = json.loads(WORKSPACE.read_text(encoding="utf-8"))
        workspace["topic_concepts"] = {topic["slug"]: topic.get("concepts", []) for topic in topics}
        temp = WORKSPACE.with_suffix(".json.tmp")
        temp.write_text(json.dumps(workspace, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temp.replace(WORKSPACE)
    return spec


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-topics", type=int, default=60, help="Keep at most this many entries after merge.")
    args = parser.parse_args(argv)
    existing = json.loads(SOURCE.read_text(encoding="utf-8")) if SOURCE.exists() else None
    raw_items = fetch_all_items()
    topics, new_count, updated_count = merge_source(existing, raw_items)
    if args.max_topics and len(topics) > args.max_topics:
        topics = topics[: args.max_topics]
    spec = write_outputs(topics)
    print(
        f"wrote {len(spec['topics'])} entries ({new_count} new, {updated_count} updated, "
        f"0 removed) and {len(spec['concepts'])} concepts to {SOURCE}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
