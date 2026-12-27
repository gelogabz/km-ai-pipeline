# Site details

Reference for `km-ai-pipeline-proj`: what each part does, how data moves, and what is still limited.

## Repository layout

```
km-ai-pipeline-proj/
  index.html                 bookshelf landing page linking the libraries
  serve.py / serve.sh        root server: shelf + all libraries + per-library chat APIs
  README.md                  short overview and quick start
  SITE-DETAILS.md            this file
  PLAN.md                    current direction and next steps
  contexts/
    features.md              feature state and change log
    review-log.md            internal admin review log and source provenance
  main/
    generate.py              library generator CLI
    boilerplate/             standalone library template
    examples/sample-source.json
    tests/test_generate.py
  libraries/
    bettergov-library/       bettergov.ph library
    dailydev-library/        daily.dev web development and AI agents library
    linux-and-foss-library/  Linux and FOSS news library (new-entry POC)
```

A library follows the template `{term or topic}-library/`. Each library is self-contained: its own pipeline, bot, site builder, data, runs, content, site, and tests. Libraries do not import from each other or from `main/`. You can copy any `libraries/<name>-library/` folder elsewhere and deploy or run it without `main/`.

## Library anatomy

| Path | Role |
|---|---|
| `source.json` | Normalized source spec in generated libraries. |
| `data/snapshots/` | Local source snapshot copies; ingest prefers these so a library folder runs without the original source repos. |
| `workspace.json` | Library name, site title, and topic-to-concept map. |
| `pipeline/ingest.py` | Reads the source snapshot and writes the vault. |
| `pipeline/flow.py` | Runs topic discovery, both gates, draft generation, publishing, and glossary rebuild. |
| `bot/` | BM25 retrieval, provider clients, CLI assistant, local web server with streaming chat API. Web chat uses local Ollama when available, OpenRouter via `OPENROUTER_API_KEY`, or both. |
| `sitegen/` | Markdown parser from `static-site-gen`, build script, HTML template, CSS, and `site.js`. |
| `style/` | Local writing and UX rules applied to drafts. |
| `scripts/` | Snapshot refresh tools (bettergov and dailydev libraries). |
| `tests/` | End-to-end tests for the library flow. |
| `runs/<run-id>/` | Gate reports and drafts, kept per run. |
| `content/` | Approved Markdown products and generated glossary pages. |
| `site/` | Built HTML artifact. Rebuilt from `content/`. |
| `data/` | `vault.jsonl`, `published.json`, `published-vault.jsonl`, source metadata. |

## Two-gate flow

```mermaid
flowchart TD
    S["Source snapshot"] --> V["Vault"]
    V --> D["Topic discovery report"]
    D --> G1{"Gate 1"}
    G1 -->|reject| R1["report_rejected — no drafts"]
    G1 -->|approve| W["Draft lesson, learning path, quiz<br/>+ Gate 2 draft report"]
    W --> G2{"Gate 2"}
    G2 -->|reject| R2["products_rejected — drafts kept, nothing published"]
    G2 -->|approve| P["Publish Markdown + local glossary<br/>rebuild site + update bot index"]
```

Run states in `runs/<run-id>/run.json`:

| Status | Meaning |
|---|---|
| `awaiting_report_review` | Gate 1 report exists; no drafts yet. |
| `report_rejected` | Gate 1 rejected; flow stops. |
| `awaiting_products_review` | Drafts and Gate 2 report exist; library unchanged. |
| `products_rejected` | Gate 2 rejected; drafts stay in `runs/`, nothing published. |
| `published` | Markdown in `content/`, glossary rebuilt, site rebuilt, bot index updated. |

Gate commands:

```sh
./run.sh discover ...
./run.sh report approve|reject <run-id> [--note "..."]
./run.sh products approve|reject <run-id> [--note "..."] [--reviewer "Name"]
```

Gate 1 reports the trigger, score breakdown, alternatives, related concepts, writing plan, and proposed products. Gate 2 reports draft samples, objectives, practice task, alignment, evaluation notes, and a review checklist covering source metadata, objectives, persona action, practice, path structure, local glossary links, quiz mix, feedback, evaluation, and Markdown parsing.

Gate 2 approvals append a row to `contexts/review-log.md` when that file exists and the library is not ignored by root `.gitignore`. Pass `--reviewer "Name"` to record the approver; omitted values appear as `not recorded`. Published runs are sorted newest-first by source date (then publish time), and the library hub paginates at 10 entries per page.

## Generated products

Every published run produces three Markdown pages under `content/updates/<run-id>/`:

1. **Instructional material** — metadata grid (category, type, audience, persona, source date, status, source link; no relevancy dots), measurable objectives, guide/update summary, at-a-glance or role context, key concepts, practice task, next steps, sources.
2. **Learning path** — custom lesson sequence: outcome, objectives, short orientation, numbered steps with a check after each step, preparation step when the guide provides one, application task, and links to the other products. It is generated per topic; existing LMS courses are not reused.
3. **Quiz** — five questions mixing single-choice and ordering items, with answers and explanatory feedback. Quiz pages are excluded from the bot retrieval index.

Each draft has `draft/manifest.json` with objectives, persona action, practice task, evaluation plan (`L1` reaction, `L2` knowledge check, `L3` follow-up), paths, quiz answers, alignment, and checklist.

## Data model

`data/vault.jsonl` holds one JSON object per line:

```json
{
  "id": "term:...",
  "kind": "term",
  "title": "...",
  "text": "...",
  "url": "...",
  "source": "...",
  "meta": {}
}
```

Unit kinds by library:

| Library | Kinds | Vault units |
|---|---|---|
| `bettergov-library` | guide, guide-section, service, office, agency | 1,158 (19 guides, 139 guide sections, 190 services, 320 offices, 490 agency websites) |
| `dailydev-library` | guide, guide-section, concept | 10 posts, 57 guide sections, 31 concepts |
| Generated from `main/` | guide, guide-section, concept | Depends on `source.json` |

`data/published-vault.jsonl` holds searchable sections from published instructional material and learning paths. `bot/corpus.py` merges the base vault and the published vault.

Local glossary pages are rebuilt at publish time under `content/glossary/`. Only concepts used by published runs get a page. Each page shows metadata, definition, and the topics where it appears. Links in learner content point to `/glossary/<slug>/`, never to an undeployed external glossary.

## Source adapters

Each source has its own ingest adapter. The pipeline flow and site code work from the normalized vault and `data/guides.json`.

| Library | Source | Ingest behavior |
|---|---|---|
| `bettergov-library` | `data/snapshots/services.json` and `guides.json` (fallback: `bootdev-projs/ai-bot/data/`) | Parses guide metadata and sections, splits guides into section units, and normalizes directory records into services, offices, and agencies. |
| `dailydev-library` | `source.json` refreshed from daily.dev public sitemaps and markdown post pages | Keeps only posts tagged in web development or AI agent topics, balances 5 web and 5 AI posts by default, and builds guide, section, and concept units. |
| `linux-and-foss-library` | `source.json` refreshed from It's FOSS RSS and DistroWatch news RSS | Matches existing entries by URL, updates them in place, appends new feed items, tags focus distributions (Fedora, Ubuntu, Linux Mint, Pop OS, Debian), and syncs `workspace.json` topic concepts. |
| Generated from `main/` | Library `source.json` | Builds guide, guide-section, and concept units directly from the normalized spec. |

`bettergov-library/workspace.json` maps the 10 demo guide slugs to 4 concept slugs each. Guides without a mapping fall back to BM25 search over the concept vault. The generator requires at least 4 concepts per topic so the quiz has 5 questions.

## Generator

`main/generate.py` copies `main/boilerplate/` into `libraries/<name>-library/`, writes `source.json` and `workspace.json`, replaces README and template placeholders, then runs the initial ingest.

Source spec shape:

```json
{
  "name": "sample",
  "title": "Sample Library",
  "description": "...",
  "topics": [
    {
      "slug": "topic-slug",
      "title": "Topic title",
      "persona": "Resident",
      "url": "https://...",
      "category": "Category",
      "agency": "Owner",
      "description": "...",
      "date": "2026-10-09",
      "read_minutes": 4,
      "steps_count": 6,
      "concepts": ["concept-a", "concept-b", "concept-c", "concept-d"],
      "sections": [{"heading": "At a glance", "text": "..."}]
    }
  ],
  "concepts": [
    {"slug": "concept-a", "title": "Concept A", "type": "Service", "category": "...", "subcategory": "...", "definition": "...", "url": "https://..."}
  ]
}
```

`main/examples/sample-source.json` is a synthetic 2-topic fixture. `main/tests/test_generate.py` generates it in a temp folder, runs both gates, and checks the built site, glossary, refresh script, and cron workflow. `main/sync_shared.py` copies shared bot/site files from the boilerplate into existing libraries; `--check` reports drift and `main/tests/test_sync.py` enforces it. Raw-source parsing still lives in each library's `ingest.py`; turning those into reusable source adapters is next.

`workspace.json` also carries `tag`, `tagline`, and a `copy` object (collection labels, rail label, source label, filter wording). `sitegen/build.py` injects those values into the shared template, so all libraries use one `sitegen/static/site.js` and one template.

## Bot and API

- Retrieval: hand-written BM25 in `bot/retrieval.py` over vault documents.
- Providers: OpenRouter, local Ollama, or Gemini through the OpenAI-compatible API (`bot/providers.py`).
- CLI: `bot/main.py "<question>" --offline` shows passages; `--provider ollama` answers with a local model.
- Web: `bot/web.py` serves `site/` and two endpoints:
  - `GET /api/config` — provider label, available model options (local Ollama and/or OpenRouter), default model, document count, error.
  - `POST /api/ask` — newline-delimited JSON stream with `sources`, `token`, `done`. Model values are prefixed (`ollama:...` or `openrouter:...`).
- Root `serve.py` loads every library's bot, serves the repo root and all library sites, and exposes `/api/<library>/config` and `/api/<library>/ask`. `chat.js` derives the library prefix from `/libraries/<library>/site/...` URLs, so the same widget works on the root server and on a single-library server.
- Provider order: local Ollama models if running; OpenRouter default free model when `OPENROUTER_API_KEY` is set. If both are available, both appear in the widget selector. If neither is available, the widget says which env key or local service is needed.
- The floating widget in `sitegen/static/chat.js` streams replies, lists sources, and shows an offline message when the backend is missing.

## Design system

All libraries share one visual system.

| Token | Value |
|---|---|
| Forest | `#00493a` |
| Khaki | `#e7e8e6` |
| Desk | `#d0d3d0` |
| Lint | `#ccd6d2` |
| Ink | `#001f17` |
| Muted | `#47564f` |
| Accent | `#00614f` |
| Surface | `#ffffff` |

- Headings: **Outfit**. All other text: **Lato**.
- Layout: editorial newsletter masthead and hub cards, plus an LMS-style reading sheet with product tabs, sticky outline, and reading progress.
- Hub: newest-first by source date, lead card for the newest entry, category filters, 10 entries per page with pagination, three product tracks per topic.
- Docs: section callouts for objectives, role action, practice, key concepts; numbered learning-path timeline; radio-style quiz options with collapsible answers.
- Accessibility: native semantics, skip link, visible focus, 44px minimum chat controls, keyboard-operable controls, reduced-motion support, print styles, no horizontal overflow from 320px to 1440px.

## Operations

| Task | Command |
|---|---|
| Ingest | `./run.sh ingest` |
| Discover | `./run.sh discover --guide ...` (bettergov, dailydev) / `--query ...` (generated libraries) / `--default` |
| Gate 1 | `./run.sh report approve\|reject <run-id>` |
| Gate 2 | `./run.sh products approve\|reject <run-id> [--reviewer "Name"]` |
| Review log | `contexts/review-log.md` (internal admin log, not linked from library sites) |
| Build site only | `python3 sitegen/build.py` |
| Tests | `uv run python -m unittest discover -s tests -v` |
| Refresh bettergov snapshot | `cd libraries/bettergov-library && python3 scripts/refresh.py` |
| Refresh daily.dev snapshot | `cd libraries/dailydev-library && python3 scripts/refresh.py` |
| New library refresh script | Generated as `scripts/refresh.py` with a type-specific workflow at `.github/workflows/refresh-<name>-library.yml` |
| Root server (all libraries + chat) | `./serve.sh` → `http://localhost:8000` |
| Single-library chat server | `uv run python bot/web.py` in a library (ports from `workspace.json`) |
| Sync shared boilerplate files | `python3 main/sync_shared.py` (or `--check` to verify) |

State lives on disk as Markdown, JSON, and JSONL. No database, auth layer, scheduler, or background worker. Pipeline and site build use the Python standard library; bot dependencies are `openai` and `python-dotenv`.

Publishing stages the site build in `.site-next/` and swaps it into `site/` only after a successful build; the published manifest is written after the swap. Sitegen emits relative links for `/` builds, so a library site works from any subpath, including the GitHub Pages bookshelf at the repo root.

`index.html` at the repo root is a standalone bookshelf page linking the published libraries (`bettergov-library` and `dailydev-library` in the public snapshot).

Both published libraries are independent fan projects, unaffiliated with their sources. Each library site footer renders a `disclaimer` string from `workspace.json` `copy`, and the shelf page repeats the note in its colophon.

Refresh automation uses one workflow per library under `.github/workflows/`: `refresh-bettergov-library.yml` (daily 06:00 UTC, installs Playwright for client-rendered guides), `refresh-dailydev-library.yml` (daily 06:10 UTC, public sitemap and markdown endpoints), and `refresh-linux-and-foss-library.yml` (daily 06:15 UTC, additive feed refresh; new source entries still need Gate 1 and Gate 2 approval before publishing). Each runs on manual dispatch, rebuilds its vault, commits changed snapshot data, and shares the `refresh-libraries` concurrency group so pushes serialize.

## Limits and open work

- Drafts are deterministic and extractive. A prose pass will improve variety and update-specific depth.
- The local glossary only covers concepts used by published runs.
- BetterGov snapshot is a point in time; confirm fees, requirements, and appointments on the official site.
- The generator consumes a normalized spec. Raw source parsers (the internal glossary export, BetterGov snapshot) are still library-specific and should move behind source adapters.
- No authentication, multi-tenant support, or review UI; the internal review log is Markdown under `contexts/`.
