# KM AI Pipeline

A generator and working libraries for source-grounded learning products. A source snapshot becomes a library: a discovery report, two human approval gates, a Markdown lesson, a custom learning path, a quiz, a static site, a local glossary, and a local chat assistant.

Each folder under `libraries/` is standalone. Copy it anywhere, install its two bot dependencies, and deploy it. `main/` is only the generator and maintenance template; libraries never import from it at runtime.

The chat widget works with a local Ollama model when one is running, or with OpenRouter through `OPENROUTER_API_KEY` in the library's `.env`. Existing local libraries have a gitignored `.env` seeded from the ai-bot key; generated libraries get the same local `.env` when that file is present. Do not commit `.env` or ship it in a shared folder.

This repo brings together four areas of my work. Knowledge management sets the vault, citations, and local glossary. Enablement and instructional design set the objectives, practice, feedback, and review gates. AI content and operations run through the generator and the grounded local assistant.

## What is here

| Path | Purpose |
|---|---|
| `main/` | Generator and boilerplate. `python3 main/generate.py --spec <source.json>` creates `libraries/<name>-library/`. |
| `libraries/bettergov-library/` | BetterGov.ph library built from the ai-bot snapshot. 10 published guides, 68 pages, local glossary and chat. |
| `libraries/dailydev-library/` | daily.dev library filtered to web development and AI agents. 10 published posts, 63 pages, local glossary and chat. |
| `libraries/linux-and-foss-library/` | Linux and FOSS library from It's FOSS and DistroWatch feeds. 25 source entries, 12 published entries, focus on Fedora, Ubuntu, Linux Mint, Pop OS, and Debian. New-entry refresh POC. |
| `index.html` | Bookshelf landing page linking all libraries for GitHub Pages. |
| `SITE-DETAILS.md` | Architecture, data model, design system, and operations. |
| `contexts/features.md` | Current feature state and change log. |
| `.github/workflows/refresh-bettergov-library.yml` | Daily/manual snapshot refresh for bettergov-library. |
| `.github/workflows/refresh-dailydev-library.yml` | Daily/manual snapshot refresh for dailydev-library. |
| `.github/workflows/refresh-linux-and-foss-library.yml` | Daily/manual refresh for linux-and-foss-library feed entries. |

## Quick start

Serve the bookshelf, every library, and all chat backends from one local server:

```sh
./serve.sh          # http://localhost:8000
```

Pages use per-library `/api/<library>/...` chat endpoints on that server. A plain static server can serve the pages, but chat needs `serve.sh` (or an individual library's `bot/web.py`).

Generate a library from a source spec:

```sh
python3 main/generate.py --spec main/examples/sample-source.json
cd libraries/sample-library
./run.sh discover --guide barangay-clearance
./run.sh report approve <run-id>
./run.sh products approve <run-id>
```

Run an existing library:

```sh
cd libraries/bettergov-library
./run.sh discover --guide passport
./run.sh report approve <run-id>
./run.sh products approve <run-id>
uv run python bot/web.py --port 8001
```

Tests:

```sh
python3 -m unittest discover -s main/tests -v
cd libraries/bettergov-library && uv run python -m unittest discover -s tests -v
cd ../dailydev-library && uv run python -m unittest discover -s tests -v
cd ../linux-and-foss-library && uv run python -m unittest discover -s tests -v
```
