"""Markdown -> HTML site builder, adapted from bootdev-projs/static-site-gen.

The Markdown parser (htmlnode.py, textnode.py, blockmarkdown.py) is copied from
that project. This file keeps only the generic build behavior: copy static
assets, then render every ``content/**/index.md`` through one template.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import shutil
from pathlib import Path

from blockmarkdown import extract_title, markdown_to_html_node

POC_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONTENT = POC_ROOT / "content"
DEFAULT_TEMPLATE = POC_ROOT / "sitegen" / "template.html"
DEFAULT_STATIC = POC_ROOT / "sitegen" / "static"
DEFAULT_OUTPUT = POC_ROOT / "site"
DEFAULT_SITE_TITLE = "KM AI Pipeline — Library"
WORKSPACE_FILE = POC_ROOT / "workspace.json"

DEFAULT_COPY = {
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
    "disclaimer": "",
}


def workspace_context():
    workspace = {}
    if WORKSPACE_FILE.exists():
        workspace = json.loads(WORKSPACE_FILE.read_text(encoding="utf-8"))
    copy = {**DEFAULT_COPY, **workspace.get("copy", {})}
    return {
        "tag": workspace.get("tag") or "Library",
        "tagline": workspace.get("tagline") or "Reviewed guides for the library",
        "copy": json.dumps(copy, ensure_ascii=False).replace("</", "<\\/"),
        "all_items": f"All {copy['items']}",
        "disclaimer": html.escape(copy.get("disclaimer", "")),
    }


def page_title(from_path, markdown, content_root, site_title):
    relative = Path(from_path).resolve().relative_to(Path(content_root).resolve())
    if relative == Path("index.md"):
        return site_title
    return extract_title(markdown)


def page_class(from_path, content_root):
    relative = Path(from_path).resolve().relative_to(Path(content_root).resolve())
    if relative == Path("index.md"):
        return "page-hub"
    if relative.parts and relative.parts[0] == "glossary":
        return "page-doc page-glossary"
    for folder, name in (
        ("instructional-material", "page-lesson"),
        ("learning-path", "page-path"),
        ("quiz", "page-quiz"),
    ):
        if folder in relative.parts:
            return f"page-doc {name}"
    return "page-doc"


PRODUCTS = (
    ("instructional-material", "01", "Instructional material"),
    ("learning-path", "02", "Learning path"),
    ("quiz", "03", "Knowledge check"),
)


def product_nav(from_path, content_root):
    relative = Path(from_path).resolve().relative_to(Path(content_root).resolve())
    parts = relative.parts
    if "updates" not in parts:
        return ""
    update_index = parts.index("updates")
    if len(parts) < update_index + 4:
        return ""
    run_id = parts[update_index + 1]
    active = parts[update_index + 2]
    tabs = []
    for product, number, label in PRODUCTS:
        current = ' aria-current="page"' if product == active else ""
        state = " is-active" if product == active else ""
        tabs.append(
            f'<a class="product-tab{state}" href="/updates/{html.escape(run_id)}/{product}/"{current}>'
            f'<span class="product-tab__num">{number}</span>'
            f'<span class="product-tab__label">{label}</span></a>'
        )
    return (
        '<nav class="product-nav" aria-label="Products in this update">'
        f'<div class="product-nav__inner">{"".join(tabs)}</div></nav>'
    )


def _clear_directory(directory):
    directory = Path(directory)
    if not directory.exists():
        directory.mkdir(parents=True)
        return
    for entry in directory.iterdir():
        if entry.is_dir():
            shutil.rmtree(entry)
        else:
            entry.unlink()


def copy_static(source, destination):
    source = Path(source)
    if not source.is_dir():
        raise FileNotFoundError(f"Static source directory not found: {source}")
    _clear_directory(destination)
    for entry in source.iterdir():
        if entry.name.startswith("."):
            continue
        if entry.is_file():
            shutil.copy(entry, Path(destination) / entry.name)
        else:
            shutil.copytree(entry, Path(destination) / entry.name)


def generate_page(from_path, template_path, dest_path, basepath, content_root, site_title, context=None):
    context = context or workspace_context()
    markdown = Path(from_path).read_text(encoding="utf-8")
    template = Path(template_path).read_text(encoding="utf-8")
    relative = Path(from_path).resolve().relative_to(Path(content_root).resolve())
    depth = len(relative.parent.parts)
    if basepath == "/":
        prefix = "../" * depth
        root_href = prefix or "./"
    else:
        prefix = basepath
        root_href = basepath
    page_html = (
        template.replace("{{ Title }}", page_title(from_path, markdown, content_root, site_title))
        .replace("{{ PageClass }}", page_class(from_path, content_root))
        .replace("{{ ProductNav }}", product_nav(from_path, content_root))
        .replace("{{ LibraryTag }}", html.escape(context["tag"]))
        .replace("{{ LibraryTagline }}", html.escape(context["tagline"]))
        .replace("{{ LibraryCopy }}", context["copy"])
        .replace("{{ AllItems }}", html.escape(context["all_items"]))
        .replace("{{ LibraryDisclaimer }}", context["disclaimer"])
        .replace("{{ Content }}", markdown_to_html_node(markdown).to_html())
        .replace('href="/"', f'href="{root_href}"')
        .replace('href="/', f'href="{prefix}')
        .replace('src="/', f'src="{prefix}')
    )
    dest_path = Path(dest_path)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    dest_path.write_text(page_html, encoding="utf-8")


def build_site(
    content_dir=DEFAULT_CONTENT,
    template_path=DEFAULT_TEMPLATE,
    static_dir=DEFAULT_STATIC,
    output_dir=DEFAULT_OUTPUT,
    base_path="/",
    site_title=DEFAULT_SITE_TITLE,
):
    content_dir = Path(content_dir)
    template_path = Path(template_path)
    static_dir = Path(static_dir)
    output_dir = Path(output_dir)
    if not content_dir.is_dir():
        raise FileNotFoundError(f"Content directory not found: {content_dir}")
    if not template_path.is_file():
        raise FileNotFoundError(f"Template not found: {template_path}")
    if not base_path.endswith("/"):
        base_path += "/"
    context = workspace_context()

    copy_static(static_dir, output_dir)
    pages = 0
    for source in sorted(content_dir.rglob("*.md")):
        relative = source.relative_to(content_dir)
        destination = output_dir / relative.with_suffix(".html")
        generate_page(source, template_path, destination, base_path, content_dir, site_title, context)
        pages += 1
    return pages


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build the library static site from approved Markdown.")
    parser.add_argument("--content", default=str(DEFAULT_CONTENT))
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--base-path", default="/")
    parser.add_argument("--site-title", default=DEFAULT_SITE_TITLE)
    args = parser.parse_args(argv)
    pages = build_site(
        content_dir=args.content,
        output_dir=args.output,
        base_path=args.base_path,
        site_title=args.site_title,
    )
    print(f"built {pages} page(s) -> {Path(args.output).relative_to(POC_ROOT) if Path(args.output).is_absolute() else args.output}")


if __name__ == "__main__":
    main()
