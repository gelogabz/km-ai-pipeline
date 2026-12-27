"""Load the normalized library vault for retrieval."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT.parent / "data"
DEFAULT_VAULT = DATA_DIR / "vault.jsonl"
PUBLISHED_VAULT = DATA_DIR / "published-vault.jsonl"
GLOSSARY_CONTENT = DATA_DIR.parent / "content" / "glossary"


def _slug(value):
    return re.sub(r"[^a-z0-9]+", "-", str(value or "").lower()).strip("-")


def _local_glossary_url(record):
    url = record.get("url", "")
    if "gelogabz.github.io/marketplaceglossary" not in url:
        return url
    meta = record.get("meta", {})
    kind = record.get("kind", "")
    if kind == "term":
        page = GLOSSARY_CONTENT / _slug(meta.get("slug")) / "index.md"
        if page.exists():
            return f"/glossary/{_slug(meta.get('slug'))}/"
    if kind == "path":
        page = GLOSSARY_CONTENT / "paths" / _slug(meta.get("slug")) / "index.md"
        if page.exists():
            return f"/glossary/paths/{_slug(meta.get('slug'))}/"
    if (GLOSSARY_CONTENT / "index.md").exists():
        return "/glossary/"
    return url


@dataclass
class Document:
    id: str
    title: str
    text: str
    url: str
    kind: str
    meta: dict = field(default_factory=dict)


def _read_jsonl(path, documents, seen):
    with Path(path).open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            if record["id"] in seen:
                continue
            seen.add(record["id"])
            documents.append(
                Document(
                    id=record["id"],
                    title=record["title"],
                    text=record["text"],
                    url=_local_glossary_url(record),
                    kind=record.get("kind", ""),
                    meta=record.get("meta", {}),
                )
            )


def load_documents(path=None):
    vault = Path(path) if path else DEFAULT_VAULT
    documents, seen = [], set()
    _read_jsonl(vault, documents, seen)
    if path is None and PUBLISHED_VAULT.exists():
        _read_jsonl(PUBLISHED_VAULT, documents, seen)
    return documents
