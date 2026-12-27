# km-ai-pipeline-proj — features

State as of 2026-12-27.

## Current state

- Published libraries under `libraries/` (public portfolio snapshot):
  - `bettergov-library`: 10 guides, 68 Markdown files, 68 site pages, 36 glossary concept pages. Vault: 1,158 units (19 guides, 139 guide sections, 190 services, 320 offices, 490 agencies).
  - `dailydev-library`: 10 posts across Web Development and AI Agents, 63 Markdown files, 63 site pages, 31 glossary concept pages. Vault: 98 units (10 posts, 57 guide sections, 31 concepts).
  - `linux-and-foss-library`: 25 source entries from It's FOSS and DistroWatch, 12 published entries, 48 Markdown files, 48 site pages, 10 glossary concept pages. Focus concepts: Fedora, Ubuntu, Linux Mint, Pop OS, Debian. Vault: 171 units (25 entries, 130 guide sections, 16 concepts). New-entry refresh POC.
- `main/` generates new libraries from a normalized `source.json` spec using a standalone boilerplate.
- Each library runs the same two-gate pipeline, static site, local glossary, and local Ollama chat widget.
- Tests: 11 per library (44 total), 4 for the generator. Library tests snapshot and restore `runs/`, `content/`, `site/`, published data, and the root review log so a test run leaves library state unchanged.
- Running server: root `./serve.sh` serves the bookshelf and all local libraries.

## Features

### Two-gate pipeline

- `./run.sh ingest` builds `data/vault.jsonl` from the library's source.
- `./run.sh discover --guide ...` (bettergov, dailydev) or `--query ...` (generated libraries), or `--default`, creates a Gate 1 report and run state.
- Gate 1 approve generates drafts and the Gate 2 draft report. Gate 1 reject stops before drafting.
- Gate 2 approve publishes Markdown, rebuilds the local glossary and site, updates the bot index, and appends a row to `contexts/review-log.md` when the library is not gitignored. Gate 2 accepts `--reviewer` to record who approved. Gate 2 reject keeps drafts and leaves the library unchanged.
- Gate 2 checklist checks source metadata, objectives, persona action, practice, path generation, step checks, local glossary links, quiz mix, feedback, evaluation, and Markdown parsing. Learner-facing metadata carries source date, status, and source link; relevancy dots were removed.

### Products per published run

- Instructional material: metadata grid, objectives, topic summary, key concepts, practice task, next steps, sources.
- Learning path: custom lesson sequence with outcome, objectives, numbered steps, pause-and-check prompts, preparation step, application task, and product links.
- Quiz: 5 questions (4 single-choice, 1 ordering), answers and explanatory feedback, objective traceability. Quiz pages stay out of the bot retrieval index.

### Site and chat

- Shared editorial/LMS design: forest and khaki palette from `gelobaring-intro`, Outfit headings, Lato body.
- Hub: newest-first by source date, lead card for the newest entry, category/platform filters, 10 entries per page with pagination, product track cards.
- Docs: product tabs, sticky outline rail, reading progress, objectives/action/practice callouts, numbered path timeline, selectable quiz options, collapsible answers.
- Structured metadata grid on every product page; no relevancy dots.
- Local glossary under `/glossary/`; glossary links in content resolve locally.
- Floating local Ollama chat widget with streaming replies, source list, model selector, responsive layout, reduced-motion and print support.
- Bot CLI supports offline retrieval, OpenRouter, Ollama, and Gemini through the shared provider layer.

### Chat providers

- Widget uses local Ollama when available, OpenRouter through `OPENROUTER_API_KEY`, or both. Model values are prefixed by provider; config reports available providers and labels.
- Local libraries have gitignored `.env` files for OpenRouter; generated libraries get the same local `.env` when a source key file is present. Keep `.env` out of commits and shared folders.
- Chat ports live in `workspace.json` (`chat_port`): bettergov 8001, dailydev 8002, linux-and-foss 8003, new libraries default 8000.

### Landing page and refresh

- Root `index.html` is a bookshelf page linking all library sites for GitHub Pages.
- Library sites use relative links, so they work from any subpath.
- `bettergov-library/scripts/refresh.py` pulls the services index and renders guides with Playwright.
- Every library site footer carries a config-driven `disclaimer` (from `workspace.json` `copy`): both published libraries are marked as independent fan projects, unaffiliated with their source. The shelf page repeats the note in its colophon.
- `dailydev-library/scripts/refresh.py` pulls daily.dev public sitemap/markdown posts filtered to web development and AI agents, and keeps `workspace.json` topic-concept mapping in step with `source.json`.
- `linux-and-foss-library/scripts/refresh.py` pulls It's FOSS (https://feed.itsfoss.com/) and DistroWatch (https://distrowatch.com/news/dw.xml), matches existing entries by URL, updates in place, appends new entries, and tags Fedora, Ubuntu, Linux Mint, Pop OS, and Debian. New entries are published only through both gates; `./run.sh discover --guide <slug>` picks them up after refresh + ingest.
- `.github/workflows/refresh-linux-and-foss-library.yml` refreshes the Linux and FOSS snapshot daily at 06:15 UTC / manual dispatch, commits source/workspace/data changes, and shares the `refresh-libraries` concurrency group.
- Per-library refresh workflows under `.github/workflows/` — `refresh-bettergov-library.yml`, `refresh-dailydev-library.yml`, and `refresh-linux-and-foss-library.yml` — refresh, ingest, and commit each library snapshot daily and on manual dispatch, sharing the `refresh-libraries` concurrency group.
- Root `serve.py` / `serve.sh` serves the bookshelf, all library sites, and per-library chat APIs under `/api/<library>/...`; `chat.js` detects the library from the page URL.
- New libraries generated from `main/` get their own `scripts/refresh.py` hook and `.github/workflows/refresh-<name>-library.yml` cron workflow automatically.
- `contexts/review-log.md` is the internal admin review log: sources per library plus published changes and reviewer. Not linked from library sites.
- Root bookshelf lists 3 libraries / 32 published topics, including Linux and FOSS; Linux library site footer carries its own It's FOSS/DistroWatch disclaimer.

### Generator

- `main/generate.py --spec <source.json>` creates `libraries/<name>-library/`, writes `source.json` and `workspace.json`, replaces template placeholders, and runs initial ingest.
- Requires at least 4 concepts per topic.
- Copies a self-contained library boilerplate: pipeline, bot, sitegen, style, tests, README.
- Rejects an existing library folder instead of overwriting it.

## Change log

- **2026-12-27 — Initial POC flow.** Built the two-gate pipeline over a marketplace glossary snapshot, Markdown products, Gate 1 and Gate 2 reports, static site, bot index, and local Ollama chat widget.
- **2026-12-27 — Site design pass.** Replaced the placeholder reading sheet with the forest/khaki editorial layout, hub cards and filters, product tabs, document rail, reading progress, section callouts, path timeline, quiz cards, collapsible answers, and matching chat widget.
- **2026-12-27 — Accessibility and polish.** Fixed chat toggle visibility, added 44px controls, focus states, reduced-motion rules, mobile layout fixes, print styles, and responsive checks from 320px to 1440px.
- **2026-12-27 — Instructional design audit fixes.** Added visible objectives, persona actions, practice tasks, corrected content type/deadline logic, grounded path selection, mixed quiz types, explanatory feedback, L1/L2/L3 evaluation notes, expanded Gate 2 checklist, and excluded quiz pages from the bot index.
- **2026-12-27 — Title cleanup.** Added `display_title()` to repair clipped source titles from the summary and shorten long titles at natural boundaries.
- **2026-12-27 — Structured metadata.** Replaced inline dot-separated metadata lines with a responsive field grid on product pages.
- **2026-12-27 — Custom learning paths.** Removed LMS course ingestion and reuse. Learning paths are generated per topic as custom lesson sequences; Gate 2 checks path generation and structure.
- **2026-12-27 — Local glossary.** Publishing rebuilds a simplified glossary for published concepts only. Learner-facing glossary links point to local `/glossary/` pages; bot glossary links map to local pages; Gate 2 checks local links.
- **2026-12-27 — Mermaid flow.** Replaced ASCII README flow with Mermaid and fixed a quote-escape syntax issue.
- **2026-12-27 — BetterGov source.** Built the second proof of concept over the ai-bot bettergov.ph snapshot (`services.json`, `guides.json`), with 10 published guides, workspace topic-concept mapping, local glossary, and port 8001.
- **2026-12-27 — Library rename and move.** Adopted "library" naming; moved POC folders into `libraries/` under `<topic>-library` names; updated paths, test filenames, package names, and locks.
- **2026-12-27 — Generator.** Added `main/generate.py`, `main/boilerplate/`, synthetic sample spec, generator tests, and generic library wording.
- **2026-12-27 — Test isolation.** Library tests now snapshot and restore published state; running tests no longer leaves extra runs or changed site files behind.
- **2026-12-27 — Audit fixes.** Added shared-file sync checker (`main/sync_shared.py` + test) while keeping libraries standalone; optional `persona` in source specs; workspace-driven site wording; staged site publish swapped in after a successful build; local snapshot and local style fallbacks so library folders run without source repos.
- **2026-12-27 — Daily.dev library.** Added `libraries/dailydev-library/` with 10 published web development and AI agent posts, 31 concepts, local glossary, site, and chat; added `scripts/refresh.py` using daily.dev public sitemap/markdown endpoints.
- **2026-12-27 — Refresh workflow and bookshelf.** Added BetterGov refresh scripts (services index + Playwright guide renderer), matrix GitHub Actions refresh workflow for bettergov-library and dailydev-library, root bookshelf `index.html`, and relative library site links for GitHub Pages.
- **2026-12-27 — Chat providers and generated refresh jobs.** Web chat now falls back between local Ollama and OpenRouter, with model labels and provider-prefixed values. Libraries carry gitignored local `.env` keys; generated libraries inherit the key and get a refresh script plus cron workflow automatically.
- **2026-12-27 — Root server and chat path fix.** Added `serve.py`/`serve.sh` to serve the shelf, all libraries, and per-library chat APIs from port 8000; `chat.js` now calls `/api/<library>/...` when served under `/libraries/<library>/site/`, so chat is active from the root server.
- **2026-12-27 — Docs.** Added root README, `SITE-DETAILS.md`, this change log, and refreshed `PLAN.md`.
- **2026-12-27 — Library presentation and review provenance.** Removed relevancy dots from generated and existing product metadata; sorted published runs newest-first by source date; added 10-per-page hub pagination; added internal `contexts/review-log.md` with automatic publish append and optional `--reviewer`; refreshed Daily.dev topic-concept mapping on refresh.
- **2026-12-27 — Per-library refresh workflows.** Split the BetterGov and Daily.dev matrix workflow into separate per-library workflows (`refresh-bettergov-library.yml`, `refresh-dailydev-library.yml`), removed `refresh-libraries.yml`, and updated generator output to include the shared `refresh-libraries` concurrency group, `workspace.json` staging, and rebase-before-push. Schedules stagger at 06:00, 06:10, and 06:15 UTC.
- **2026-12-27 — Linux and FOSS library (new-entry POC).** Generated `libraries/linux-and-foss-library/` from `main/` with It's FOSS RSS and DistroWatch RSS adapters. Seed 10 latest entries, ran refresh to append 15 additional source entries (25 total, 16 concepts including Fedora, Ubuntu, Linux Mint, Pop OS, Debian), published 12 entries including two new entries from the refreshed DistroWatch feed, added generated workflow and bookshelf card, logged sources and publishes in `contexts/review-log.md`. Existing libraries untouched.

## Deliberate limits

- Drafts are deterministic and extractive.
- Local glossary covers only published concepts.
- Generator consumes a normalized spec; raw source parsing remains per-library for now.
- Snapshot data is point-in-time; confirm live details at the official source.
- No auth, database, admin UI, scheduler, or multi-tenant hosting.
