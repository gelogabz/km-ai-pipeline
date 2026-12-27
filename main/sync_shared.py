"""Copy shared library files from main/boilerplate into libraries/.

This is an optional repo-maintenance tool. Generated libraries stay standalone:
they never import from main/ at runtime.

    python3 main/sync_shared.py           # copy shared files
    python3 main/sync_shared.py --check   # report drift
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

MAIN_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = MAIN_ROOT.parent
BOILERPLATE = MAIN_ROOT / "boilerplate"
LIBRARIES = PROJECT_ROOT / "libraries"

SHARED_FILES = (
    "pipeline/sourcegen.py",
    "bot/assistant.py",
    "bot/providers.py",
    "bot/retrieval.py",
    "bot/corpus.py",
    "bot/web.py",
    "sitegen/htmlnode.py",
    "sitegen/textnode.py",
    "sitegen/blockmarkdown.py",
    "sitegen/build.py",
    "sitegen/template.html",
    "sitegen/static/favicon.svg",
    "sitegen/static/gelo-baring-logo.webp",
    "sitegen/static/gb-icon.webp",
    "sitegen/static/site.css",
    "sitegen/static/site.js",
    "sitegen/static/chat.css",
    "sitegen/static/chat.js",
)


def library_dirs():
    if not LIBRARIES.exists():
        return []
    return sorted(path for path in LIBRARIES.iterdir() if path.is_dir() and path.name.endswith("-library"))


def check_shared():
    diffs = []
    for library in library_dirs():
        for rel in SHARED_FILES:
            source = BOILERPLATE / rel
            target = library / rel
            if not target.exists():
                diffs.append(f"{library.name}: missing {rel}")
            elif source.read_bytes() != target.read_bytes():
                diffs.append(f"{library.name}: differs {rel}")
    return diffs


def sync_shared():
    copied = []
    for library in library_dirs():
        for rel in SHARED_FILES:
            source = BOILERPLATE / rel
            target = library / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            copied.append(f"{library.name}/{rel}")
    return copied


def main(argv=None):
    parser = argparse.ArgumentParser(description="Sync shared boilerplate files into libraries.")
    parser.add_argument("--check", action="store_true", help="Report drift without copying.")
    args = parser.parse_args(argv)
    if args.check:
        diffs = check_shared()
        if diffs:
            print("\n".join(diffs))
            return 1
        print("shared files match")
        return 0
    copied = sync_shared()
    print(f"copied {len(copied)} shared file(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
