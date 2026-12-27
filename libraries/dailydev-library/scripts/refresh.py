"""Pull fresh daily.dev posts for web development and AI agents into source.json.

Uses daily.dev's public sitemap and markdown post pages, so no API token is
required. Only posts tagged in web development or AI agent topics are kept.

    python3 scripts/refresh.py
    python3 scripts/refresh.py --limit 4 --scan 120 --output /tmp/source.json
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "source.json"
SITEMAP_URL = "https://daily.dev/api/sitemaps/posts-1.xml"
MAX_SCAN = 500

AI_TAGS = {
    "ai", "ai-agents", "agentic-ai", "ai-coding", "ai-engineering", "ai-governance",
    "ai-safety", "agentic", "agents", "llm", "mcp", "prompt-engineering", "rag",
    "claude", "claude-code", "openai", "langchain", "ai-sdk", "anthropic", "genai",
}
WEB_TAGS = {
    "webdev", "web", "react", "nextjs", "javascript", "typescript", "css", "html",
    "frontend", "backend", "node", "nodejs", "tailwind-css", "vuejs", "nuxt", "svelte",
    "sveltekit", "angular", "astro", "shadcn", "browser", "api", "accessibility",
    "web-performance", "webgl", "threejs", "design-systems", "ui",
}
TARGET_TAGS = AI_TAGS | WEB_TAGS
KEYWORD_RE = re.compile(
    r"(^|[-])(agent|agents|agentic|mcp|llm|prompt|claude|openai|webdev|react|nextjs|"
    r"javascript|typescript|css|html|frontend|backend|node|browser|api|rag|langchain|"
    r"tailwind|vite|bun|deno|component|accessibility|canvas|three|astro|svelte|vue|"
    r"angular|dom|auth|login|web|ui|design-system|state-management|server|hydration|wasm)([-]|$)",
    re.I,
)

CONCEPT_TITLES = {
    "ai-agents": "AI Agents", "agentic-ai": "Agentic AI", "ai-governance": "AI Governance",
    "mcp": "Model Context Protocol (MCP)", "claude": "Claude", "python": "Python",
    "llm": "Large Language Models (LLMs)", "rag": "Retrieval-Augmented Generation (RAG)",
    "prompt-engineering": "Prompt Engineering", "retrieval": "Retrieval",
    "observability": "Observability", "human-in-the-loop": "Human in the Loop",
    "testing": "Software Testing", "evals": "AI Evals", "developer-tools": "Developer Tools",
    "react": "React", "redux": "Redux", "zustand": "Zustand", "state-management": "State Management",
    "angular": "Angular", "typescript": "TypeScript", "tailwind-css": "Tailwind CSS",
    "web-development": "Web Development", "vuejs": "Vue.js", "css": "CSS",
    "web-performance": "Web Performance", "nextjs": "Next.js", "sveltekit": "SvelteKit",
    "webdev": "Web Development", "nuxt": "Nuxt", "shadcn": "shadcn/ui",
    "javascript": "JavaScript", "nodejs": "Node.js", "api": "API", "html": "HTML",
    "frontend": "Frontend", "backend": "Backend", "accessibility": "Accessibility",
}
CONCEPT_DEFS = {
    "ai-agents": "AI systems that plan and use tools to complete tasks, often with a language model at the center.",
    "agentic-ai": "AI systems built to reason through multi-step goals, choose actions, and adapt as results come back.",
    "ai-governance": "Policies and controls for how AI systems are scoped, reviewed, monitored, and kept accountable.",
    "mcp": "Model Context Protocol: an open standard for connecting AI tools to external data sources and developer tools.",
    "claude": "Anthropic's family of AI models and assistants used for coding, writing, and agent workflows.",
    "python": "A general-purpose programming language widely used for scripts, automation, and AI tooling.",
    "llm": "Large language models: models trained on text to predict and generate language for answers, code, and actions.",
    "rag": "Retrieval-augmented generation: retrieving source passages first, then giving them to a model to answer from.",
    "prompt-engineering": "Writing and testing instructions so a language model produces reliable, grounded output.",
    "retrieval": "Finding the most relevant passages from a collection before asking a model to answer or act.",
    "observability": "Logs, traces, and metrics that show what an AI system did, how long it took, and where it failed.",
    "human-in-the-loop": "A review or approval step where a person checks an AI system's output or proposed action before it ships.",
    "testing": "Checking software behavior with repeatable cases so changes do not silently break what works.",
    "evals": "Repeatable tests and scores used to measure whether an AI feature or agent is reliable.",
    "developer-tools": "Software that helps developers write, test, debug, review, and ship code.",
    "react": "A JavaScript library for building user interfaces from reusable components.",
    "redux": "A predictable state container for JavaScript apps, often used with React through Redux Toolkit.",
    "zustand": "A small state-management library for React that uses hooks and a simple store.",
    "state-management": "How an application stores and updates shared UI data and keeps components in sync.",
    "angular": "A TypeScript-based framework for building structured single-page web applications.",
    "typescript": "A typed superset of JavaScript that adds type checking to web and Node.js code.",
    "tailwind-css": "A utility-first CSS framework that styles pages by composing small utility classes.",
    "web-development": "Building and maintaining websites and web applications, including frontend, backend, and tooling.",
    "vuejs": "A JavaScript framework for building user interfaces with reactive components and templates.",
    "css": "Cascading Style Sheets: the language used to style and lay out web pages.",
    "web-performance": "Practices for making web pages load, render, and respond faster for users.",
    "nextjs": "A React framework for server rendering, routing, and building production web applications.",
    "sveltekit": "A framework for building web applications with Svelte, including routing and server rendering.",
    "webdev": "The practice and craft of building websites and web applications.",
    "nuxt": "A framework for building Vue applications with routing, rendering, and server helpers.",
    "shadcn": "Copy-in UI components built with accessible primitives that you own and style in your app.",
    "javascript": "The programming language of the web, used for browser interfaces and Node.js services.",
    "nodejs": "A JavaScript runtime used for servers, command-line tools, and build tooling.",
    "api": "An interface that lets software components exchange data and actions.",
    "html": "The markup language that gives web pages their structure and content.",
    "frontend": "The browser-facing part of a web application: markup, styles, and interaction.",
    "backend": "The server-side part of an application: data, APIs, jobs, and services.",
    "accessibility": "Designing and building interfaces that people with disabilities can use.",
}
PERSONAS = {
    "AI Agents": "AI engineer",
    "Web Development": "Web developer",
}
META = {
    "name": "dailydev",
    "title": "Daily.dev Library",
    "tag": "Daily.dev library",
    "tagline": "Web development and AI agents, filtered from daily.dev",
    "description": "A reviewed library of web development and AI agent posts from daily.dev, with the same two-gate flow, Markdown products, site, local glossary, and chat assistant as the other libraries.",
    "source_name": "daily.dev",
    "copy": {
        "items": "posts", "item": "post", "latest_label": "Latest posts", "rail_label": "In this post",
        "source_label": "Source post", "source_desc": "What this post covers and why it matters.",
        "part_desc": "Open this part of the post.", "filter_aria": "Filter posts by topic",
        "categories": "topics",
    },
}


def clean_md(text):
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.M)
    text = re.sub(r"[*_`>]+", "", text)
    text = re.sub(r"^[-+]\s+", "", text, flags=re.M)
    return re.sub(r"\s+", " ", text).strip()


def fetch_sitemap(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        xml = response.read().decode("utf-8", "replace")
    return re.findall(r"<loc>(https://daily\.dev/posts/[^<]+)</loc>", xml)


def fetch_post(url):
    req = urllib.request.Request(
        url + ".md",
        headers={"User-Agent": "Mozilla/5.0", "Accept": "text/markdown"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            text = response.read().decode("utf-8", "replace")
    except Exception:
        return None
    match = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not match:
        return None
    meta, body = match.groups()

    def field(name):
        found = re.search(rf"^{name}:\s*(.*)$", meta, re.M)
        return found.group(1).strip().strip('"') if found else ""

    tags_match = re.search(r"tags:\s*\[(.*?)\]", meta)
    tags = [tag.strip().strip('"') for tag in tags_match.group(1).split(",")] if tags_match else []
    title = field("title").replace('\\"', '"')
    reading = int(field("reading_time") or 5)
    published = field("published")[:10]
    summary = clean_md(body.split("## Summary", 1)[1].split("## Content", 1)[0]) if "## Summary" in body else ""
    content = clean_md(body.split("## Content", 1)[1]) if "## Content" in body else ""
    if len(content) < 600 or not title or not tags:
        return None
    if not (set(tags) & TARGET_TAGS):
        return None
    return {
        "url": url,
        "slug": re.sub(r"--[a-z0-9]+$", "", url.rsplit("/", 1)[-1])[:70].rstrip("-"),
        "title": title,
        "tags": tags,
        "published": published,
        "read_minutes": reading,
        "summary": summary,
        "content": content,
    }


def classify(tags):
    ai = sum(1 for tag in tags if tag in AI_TAGS)
    web = sum(1 for tag in tags if tag in WEB_TAGS)
    if ai == 0 and web == 0:
        return None
    if ai > web:
        return "AI Agents"
    if web > ai:
        return "Web Development"
    return "AI Agents" if any(tag in {"ai-agents", "llm", "mcp", "agentic-ai"} for tag in tags) else "Web Development"


def concept_entry(slug, category):
    return {
        "slug": slug,
        "title": CONCEPT_TITLES.get(slug, slug.replace("-", " ").title()),
        "type": "Concept",
        "category": category,
        "subcategory": "Community topic" if category == "Web Development" else "Agent practice",
        "definition": CONCEPT_DEFS.get(slug, f"A recurring topic tag on daily.dev for {slug.replace('-', ' ')}."),
        "url": f"https://daily.dev/tags/{slug}",
    }


def topic_from_post(post, existing_concepts):
    category = classify(post["tags"])
    if not category:
        return None, []
    persona = PERSONAS[category]
    preferred = [tag for tag in post["tags"] if tag in TARGET_TAGS]
    defaults = ["webdev", "frontend", "javascript", "css"] if category == "Web Development" else ["ai-agents", "llm", "agentic-ai", "ai-engineering"]
    concepts = []
    for tag in preferred + defaults:
        if tag not in concepts:
            concepts.append(tag)
        if len(concepts) == 4:
            break
    new_concepts = [concept_entry(tag, category) for tag in concepts if tag not in existing_concepts]
    summary = post["summary"]
    description = re.split(r"(?<=[.!?])\s+", summary)[0].strip() if summary else post["title"]
    if len(description) > 280:
        description = description[:277].rsplit(" ", 1)[0] + "…"
    chunks, current, length = [], [], 0
    for word in post["content"].split():
        current.append(word)
        length += len(word) + 1
        if length >= 1200:
            chunks.append(" ".join(current))
            current, length = [], 0
    if current:
        chunks.append(" ".join(current))
    sections = [
        {
            "heading": "At a glance",
            "text": f"Who this is for: {persona}s who want a practical briefing on {post['title']}. What it costs: Free to read on daily.dev; check the original post for access terms. How long it takes: {post['read_minutes']} minutes.",
        },
        {
            "heading": "Before you start",
            "text": "Skim the summary, keep the original daily.dev post open for examples and links, and note which idea fits your current project.",
        },
        {"heading": "Summary", "text": summary},
    ]
    for index, chunk in enumerate(chunks[:3], start=1):
        sections.append({"heading": f"Key points {index}", "text": chunk})
    topic = {
        "slug": post["slug"],
        "title": post["title"],
        "url": post["url"],
        "category": category,
        "agency": "daily.dev",
        "persona": persona,
        "description": description,
        "date": post["published"],
        "read_minutes": post["read_minutes"],
        "steps_count": 6,
        "concepts": concepts,
        "sections": sections,
    }
    return topic, new_concepts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=10, help="Total posts to keep (default 10).")
    parser.add_argument("--scan", type=int, default=300, help="Candidate posts to inspect (max 500).")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--sitemap", default=SITEMAP_URL)
    args = parser.parse_args(argv)

    existing = {}
    output = Path(args.output)
    if output.exists():
        try:
            old = json.loads(output.read_text(encoding="utf-8"))
            existing = {concept["slug"]: concept for concept in old.get("concepts", [])}
        except Exception:
            existing = {}

    urls = fetch_sitemap(args.sitemap)
    candidates, seen = [], set()
    for url in urls:
        slug = url.rsplit("/", 1)[-1]
        if KEYWORD_RE.search(slug) and slug not in seen:
            seen.add(slug)
            candidates.append(url)
        if len(candidates) >= min(args.scan, MAX_SCAN):
            break
    print(f"inspecting {len(candidates)} candidate post(s) from {len(urls)} sitemap entries")

    posts = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for post in pool.map(fetch_post, candidates):
            if post and post["slug"] not in {p["slug"] for p in posts}:
                posts.append(post)
    posts.sort(key=lambda p: (p["published"], p["title"]), reverse=True)
    print(f"matched {len(posts)} web/AI post(s)")

    by_category = {"AI Agents": [], "Web Development": []}
    for post in posts:
        category = classify(post["tags"])
        if category and len(by_category[category]) < max(1, args.limit // 2):
            by_category[category].append(post)
    selected = by_category["AI Agents"] + by_category["Web Development"]
    for post in posts:
        if len(selected) >= args.limit:
            break
        if post not in selected:
            selected.append(post)
    selected = selected[: args.limit]
    selected.sort(key=lambda p: (p["published"], p["title"]), reverse=True)

    concepts = dict(existing)
    topics = []
    for post in selected:
        topic, new_concepts = topic_from_post(post, concepts)
        if topic:
            topics.append(topic)
            for concept in new_concepts:
                concepts[concept["slug"]] = concept
    if not topics:
        raise SystemExit(f"no matching posts found; try a larger --scan")

    spec = {**META, "topics": topics, "concepts": [concepts[slug] for slug in sorted(concepts)]}
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = output.with_suffix(".json.tmp")
    temp.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(output)
    workspace_path = ROOT / "workspace.json"
    if workspace_path.exists():
        workspace = json.loads(workspace_path.read_text(encoding="utf-8"))
        workspace["topic_concepts"] = {topic["slug"]: topic.get("concepts", []) for topic in topics}
        workspace_path.write_text(json.dumps(workspace, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(topics)} topics and {len(spec['concepts'])} concepts to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
