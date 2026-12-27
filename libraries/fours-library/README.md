# Fours Library

The Fours library: a two-gate pipeline that turns one Fours/Suger marketplace update into three Markdown products: a lesson, a learning path, and a quiz. It reads the Suger glossary and writing/UX guides without changing them. Existing LMS course modules are not ingested or reused; every update gets its own generated learning path and quiz.

## Flow

```mermaid
flowchart TD
    U["Specific What's New update"] -->|"./run.sh discover --query ..."| R["AI topic discovery report<br/>Gate 1 — runs/&lt;run&gt;/report.md"]
    R --> G1{"Gate 1: report decision"}
    G1 -->|"report approve"| D["Drafts from writing guide + UX outline<br/>+ draft review report with samples and checklist<br/>Gate 2 — runs/&lt;run&gt;/draft-report.md"]
    G1 -->|"report reject"| S1["Stop, no drafts"]
    D --> G2{"Gate 2: products decision"}
    G2 -->|"products approve"| P["Markdown products in content/<br/>+ static site via adapted static-site-gen<br/>+ approved units added to bot index"]
    G2 -->|"products reject"| S2["Stop, nothing published"]
```

## The two gates

| Gate | Report to read               | Approve                                                                      | Reject                          |
| ---- | ---------------------------- | ---------------------------------------------------------------------------- | ------------------------------- |
| 1    | `runs/<run>/report.md`       | Generates drafts and `draft-report.md`                                       | Stops before drafting           |
| 2    | `runs/<run>/draft-report.md` | Writes final Markdown to `content/`, rebuilds `site/`, updates the bot index | Keeps drafts, publishes nothing |

The Gate 2 report shows the guides used, draft samples, alignment with the glossary path and custom learning path, quiz questions, and bot units, plus the review checklist.

## Run it

```sh
cd libraries/fours-library
./run.sh ingest                                    # refresh vault from the glossary
./run.sh discover --query "seller tax management" # or --update-id, or --default
./run.sh report approve <run-id>                   # Gate 1
./run.sh products approve <run-id>                 # Gate 2
uv run python bot/web.py                           # http://localhost:8000 (site + chat)
```

The floating **Ask the vault** button needs `bot/web.py` and a local Ollama model. Check installed models with `ollama list`, and start the server with `ollama serve` if it is not running. `python3 -m http.server 8000 --directory site` still serves the pages, but the chat panel will say the backend is offline.

Rejections:

```sh
./run.sh report reject <run-id> --note "reason"
./run.sh products reject <run-id> --note "reason"
```

Tests:

```sh
uv sync
uv run python -m unittest discover -s tests -v
```

## Final products are Markdown

```
content/
  index.md                                             # library hub (generated)
  updates/<run-id>/
    instructional-material/index.md                   # lesson
    learning-path/index.md                            # custom lesson sequence for this update
    quiz/index.md                                     # knowledge check
  glossary/
    index.md                                           # simplified glossary index (generated)
    <term-slug>/index.md                               # term definition + where it is used
    paths/<path-slug>/index.md                         # optional reading sequence
site/                                                  # HTML built by sitegen
  index.html
  updates/<run-id>/instructional-material/index.html
  updates/<run-id>/learning-path/index.html
  updates/<run-id>/quiz/index.html
data/published.json                                    # published manifest
data/published-vault.jsonl                             # approved bot units
```

`sitegen/` includes the Markdown parser from `bootdev-projs/static-site-gen/` (`htmlnode.py`, `textnode.py`, `blockmarkdown.py`) plus `build.py`, the page template, CSS, and `site.js`. Markdown stays the source; HTML is always a build artifact. `site.js` adds the hub's platform filters, the document outline and reading progress, quiz answer toggles, and the structured metadata grid.

The local glossary is rebuilt from the published runs. It covers only the terms used by the published updates and their optional reading sequences, with a definition and links back to the updates where each term appears. Learner-facing glossary links point to these local pages, not the undeployed glossary prototype.

Draft stage, before Gate 2 approves anything:

```
runs/<run-id>/
  report.md / report.json                 # Gate 1
  draft-report.md / draft-report.json     # Gate 2
  draft/
    instructional-material/index.md
    learning-path/index.md
    quiz/index.md
    manifest.json                         # guides, alignment, quiz answers, checklist
```

## Bot

```sh
uv run python bot/web.py                                # site + floating chat
uv run python bot/main.py "What is a CPPO?" --offline   # vault + approved content
uv run python bot/main.py "What is a CPPO?" --provider ollama --model qwen3.5:4b
```

The site chat uses local Ollama models. `GET /api/config` returns installed models and the document count; `POST /api/ask` streams the answer as newline-delimited JSON. The widget lets you pick a model, streams the reply, and lists clickable sources. `bot/corpus.py` loads `data/vault.jsonl` and `data/published-vault.jsonl`, so new products become answerable after Gate 2. `bot/retrieval.py`, `bot/providers.py`, and `bot/assistant.py` are copied from `bootdev-projs/ai-bot/`.

## Sources read (read-only)

- `marketplaceglossary-prototype-gelobaring/data/` — terms, paths, walkthroughs, What's New, links
- `marketplaceglossary-prototype-gelobaring/contexts/topic-discovery.md`
- `cloud-marketplace-news-universal-guide/contexts/writing-guide.md`
- `cloud-marketplace-news-universal-guide/contexts/ux-outline.md`

## Limits

- Drafts are deterministic and extractive; no LLM prose pass yet.
- Sources are wired specifically to the Fours glossary and What's New feed; existing LMS modules are not ingested. `main/` is the generator for new libraries; this library keeps its Fours source adapter.
- Learning paths are generated per update from the source update and grounded glossary concepts. No existing LMS lessons are reused.
- The glossary is a simplified reference for the published demo only, not a port of the full glossary prototype.
- This library holds 10 published updates under `content/updates/`; more can be added one run at a time.
- The site is a static shell rendered from Markdown. Layout uses Outfit for headings and Lato for body text, with the `gelobaring-intro` palette.
