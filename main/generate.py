"""Generate a new library under libraries/<name>-library/ from a source spec.

    python main/generate.py --spec main/examples/sample-source.json
    python main/generate.py --spec path/to/source.json --name my-topic

The generator copies the standalone boilerplate, writes source.json and
workspace.json, and runs the initial ingest.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

MAIN_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = MAIN_ROOT.parent
DEFAULT_LIBRARIES = PROJECT_ROOT / "libraries"
BOILERPLATE = MAIN_ROOT / "boilerplate"
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".venv", ".env", "data", "runs", "content", "site")


def slugify(text):
    value = re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")
    return value or "library"


def _replace(path, replacements):
    text = path.read_text(encoding="utf-8")
    for key, value in replacements.items():
        text = text.replace(key, value)
    path.write_text(text, encoding="utf-8")


def generate_library(spec_path, libraries_root=None, name_override=None, run_ingest=True, workflows_root=None):
    libraries_root = Path(libraries_root) if libraries_root else DEFAULT_LIBRARIES
    libraries_root = libraries_root.resolve()
    if workflows_root is None:
        if libraries_root == DEFAULT_LIBRARIES.resolve():
            workflows_root = PROJECT_ROOT / ".github" / "workflows"
        else:
            workflows_root = libraries_root / ".github" / "workflows"
    workflows_root = Path(workflows_root)
    spec_path = Path(spec_path)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))

    slug = slugify(name_override or spec.get("name") or spec.get("title"))
    for field in ("title", "description", "topics", "concepts"):
        if not spec.get(field):
            raise ValueError(f"source spec needs a non-empty {field!r} field")
    topics = spec["topics"]
    concept_slugs = {concept["slug"] for concept in spec["concepts"]}
    for topic in topics:
        for required in ("slug", "title"):
            if not topic.get(required):
                raise ValueError(f"topic missing {required!r}")
        missing = [concept for concept in topic.get("concepts", []) if concept not in concept_slugs]
        if missing:
            raise ValueError(f"topic {topic['slug']} references unknown concepts: {missing}")
        if len(topic.get("concepts", [])) < 4:
            raise ValueError(f"topic {topic['slug']} needs at least 4 concepts for the 5-question quiz")

    target = (libraries_root / f"{slug}-library").resolve()
    if target.exists():
        raise FileExistsError(f"library already exists: {target}")

    libraries_root.mkdir(parents=True, exist_ok=True)
    shutil.copytree(BOILERPLATE, target, ignore=IGNORE)
    try:
        result = _populate_library(target, spec, slug, topics, run_ingest)
        write_refresh_workflow(slug, workflows_root)
        return result
    except Exception:
        shutil.rmtree(target, ignore_errors=True)
        raise


def _populate_library(target, spec, slug, topics, run_ingest):
    default_copy = {
        "items": "guides",
        "item": "guide",
        "latest_label": "Latest guides",
        "rail_label": "In this guide",
        "source_label": "Source guide",
        "source_desc": "What this guide covers and why it matters.",
        "part_desc": "Open this part of the guide.",
        "path_desc": "A custom lesson sequence built for this guide.",
        "filter_aria": "Filter guides by category",
        "categories": "categories",
        "content_type": "How-to guide",
        "source_name": spec.get("source_name") or spec["title"],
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
        "practice": "You are helping {persona} apply “{title}”. Using the source guide, name the first concrete thing you need to do and the {concept_noun} that helps. Compare your answer with the Before you start and Steps sections of the source guide.",
        "objective_cover": "Describe what the “{title}” guide covers, who it is for, and what it costs.",
        "objective_apply": "Apply the guide to a task for {persona} by naming the right next step.",
        "quiz_purpose_stem": "Which summary best matches the source guide “{title}”?",
        "quiz_concept_stem_one": "Which {concept_noun} linked to “{title}” matches this description?",
        "quiz_concept_stem_two": "Imagine you are {persona} working through “{title}”. Which {concept_noun} described below do you need?",
        "quiz_step_prompt": "Put these steps from the “{title}” guide in the order they appear in the source.",
        "glossary_heading": "Concepts",
        "glossary_source_label": "Official page",
        "used_in_label": "Guides",
    }
    workspace = {
        "name": slug,
        "title": spec["title"],
        "hub_title": spec.get("hub_title") or f"{spec['title']} — Published Library",
        "site_title": spec.get("site_title") or f"KM AI Pipeline — {spec['title']}",
        "chat_port": spec.get("chat_port", 8000),
        "tag": spec.get("tag") or spec["title"],
        "tagline": spec.get("tagline") or spec["description"],
        "source_name": spec.get("source_name") or spec["title"],
        "copy": {**default_copy, **spec.get("copy", {})},
        "topic_concepts": {topic["slug"]: topic.get("concepts", []) for topic in topics},
    }
    (target / "source.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (target / "workspace.json").write_text(json.dumps(workspace, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    replacements = {
        "__LIBRARY_TITLE__": spec["title"],
        "__LIBRARY_DESCRIPTION__": spec["description"],
        "__LIBRARY_TAG__": spec.get("tag") or spec["title"],
        "__LIBRARY_TAGLINE__": spec.get("tagline") or spec["description"],
        "__LIBRARY_SLUG__": slug,
    }
    _replace(target / "README.md", replacements)
    source_env = PROJECT_ROOT.parent / "bootdev-projs" / "ai-bot" / ".env"
    if source_env.exists():
        shutil.copy2(source_env, target / ".env")

    if run_ingest:
        proc = subprocess.run(
            [sys.executable, str(target / "pipeline" / "ingest.py")],
            cwd=target,
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"initial ingest failed:\n{proc.stdout}\n{proc.stderr}")

    return target


def write_refresh_workflow(slug, workflows_root):
    workflows_root = Path(workflows_root)
    workflows_root.mkdir(parents=True, exist_ok=True)
    library_path = f"libraries/{slug}-library"
    workflow = f"""name: Refresh {slug} library

on:
  schedule:
    - cron: "0 6 * * *"
  workflow_dispatch:

concurrency:
  group: refresh-libraries
  cancel-in-progress: false

jobs:
  refresh:
    runs-on: ubuntu-latest
    permissions:
      contents: write
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Setup Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Setup Node.js
        if: hashFiles('{library_path}/scripts/package.json') != ''
        uses: actions/setup-node@v4
        with:
          node-version: "20"

      - name: Install Playwright
        if: hashFiles('{library_path}/scripts/package.json') != ''
        working-directory: {library_path}/scripts
        run: |
          npm install --no-package-lock
          npx playwright install --with-deps chromium

      - name: Refresh snapshot
        working-directory: {library_path}
        run: python3 scripts/refresh.py

      - name: Rebuild vault
        working-directory: {library_path}
        run: ./run.sh ingest

      - name: Commit and push if data changed
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add {library_path}/source.json {library_path}/workspace.json {library_path}/data
          git diff --staged --quiet || (git commit -m "chore: refresh {slug} library snapshot [skip ci]" && git pull --rebase origin main && git push)
"""
    path = workflows_root / f"refresh-{slug}-library.yml"
    path.write_text(workflow, encoding="utf-8")
    return path


def main(argv=None):
    parser = argparse.ArgumentParser(description="Generate a library under libraries/<name>-library/.")
    parser.add_argument("--spec", required=True, help="Path to a library source spec JSON.")
    parser.add_argument("--name", help="Override the library slug / folder name.")
    parser.add_argument("--libraries-dir", help="Override the libraries output folder.")
    args = parser.parse_args(argv)
    try:
        target = generate_library(args.spec, args.libraries_dir, args.name)
    except (ValueError, FileExistsError, RuntimeError) as error:
        raise SystemExit(str(error))
    slug = target.name.removesuffix("-library")
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    first_topic = spec["topics"][0]["slug"]
    print(f"created  {target.relative_to(PROJECT_ROOT) if target.is_relative_to(PROJECT_ROOT) else target}")
    print(f"next     cd {target.relative_to(PROJECT_ROOT) if target.is_relative_to(PROJECT_ROOT) else target}")
    print(f"         ./run.sh discover --guide {first_topic}")
    print("         ./run.sh report approve <run-id>")
    print("         ./run.sh products approve <run-id>")


if __name__ == "__main__":
    main()
