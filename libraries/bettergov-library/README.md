# BetterGov Library

The BetterGov library: a two-gate pipeline over bettergov.ph. Same features as `../fours-library/`: Gate 1 topic discovery report, Gate 2 draft review, three Markdown products (lesson, learning path, quiz), review site, local glossary, and local Ollama chat widget.

The source is the committed bettergov.ph snapshot used by `bootdev-projs/ai-bot/`: the directory index (`services.json`) and the rendered guides (`guides.json`). This library reads it read-only; the original `ai-bot` project is untouched.

## Flow

```mermaid
flowchart TD
    G["bettergov.ph guide"] -->|"./run.sh discover --query ..."| R["Topic discovery report<br/>Gate 1 — runs/&lt;run&gt;/report.md"]
    R --> G1{"Gate 1: report decision"}
    G1 -->|"report approve"| D["Drafts from writing guide + UX outline<br/>+ draft review report with samples and checklist<br/>Gate 2 — runs/&lt;run&gt;/draft-report.md"]
    G1 -->|"report reject"| S1["Stop, no drafts"]
    D --> G2{"Gate 2: products decision"}
    G2 -->|"products approve"| P["Markdown products in content/<br/>+ local glossary pages<br/>+ static site via adapted static-site-gen<br/>+ approved units added to bot index"]
    G2 -->|"products reject"| S2["Stop, nothing published"]
```

## The two gates

| Gate | Report to read | Approve | Reject |
|---|---|---|---|
| 1 | `runs/<run>/report.md` | Generates drafts and `draft-report.md` | Stops before drafting |
| 2 | `runs/<run>/draft-report.md` | Writes final Markdown to `content/`, rebuilds `site/` and `content/glossary/`, updates the bot index | Keeps drafts, publishes nothing |

## Run it

```sh
cd libraries/bettergov-library
./run.sh ingest                                    # refresh vault from the ai-bot bettergov snapshot
./run.sh discover --query "passport"               # or --guide passport, or --default
./run.sh report approve <run-id>                   # Gate 1
./run.sh products approve <run-id>                 # Gate 2
uv run python bot/web.py --port 8001               # http://localhost:8001 (site + chat)
```

The floating **Ask the library** button needs `bot/web.py` and a local Ollama model. Check installed models with `ollama list`, and start the server with `ollama serve` if it is not running. This library defaults to port `8001` so it can run beside `../fours-library/` on `8000`.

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

## Workspace config

`workspace.json` holds the topic-to-concept map for the 10 demo guides. Each guide slug maps to the 4 bettergov.ph services or agencies used in its custom learning path and local glossary. Guides without a mapping fall back to BM25 search over the concept vault.

The 10 published demo topics: passport, NBI clearance, TIN, PSA birth certificate, driver's license renewal, PhilHealth membership, SSS pension, Pag-IBIG membership, DTI sole proprietorship, and Mayor's Permit.

## Final products are Markdown

```
content/
  index.md                                             # library hub (generated)
  updates/<run-id>/
    instructional-material/index.md                   # lesson
    learning-path/index.md                            # custom lesson sequence for this guide
    quiz/index.md                                     # knowledge check
  glossary/
    index.md                                           # simplified glossary index (generated)
    <concept-slug>/index.md                           # service or agency reference + where it is used
site/                                                  # HTML built by sitegen
data/published.json                                    # published manifest
data/published-vault.jsonl                             # approved bot units
```

The site uses the same design as `../fours-library/`: `gelobaring-intro` palette, Outfit headings, Lato body text, editorial hub with category filters, LMS-style document rail, reading progress, collapsible quiz answers, and the floating chat widget.

## Refresh

```sh
cd scripts && npm install && npx playwright install chromium && cd ..
python3 scripts/refresh.py
./run.sh ingest
```

`scripts/refresh.py` fetches the services index and renders the guide pages from `data/guides.txt` with Playwright. GitHub Actions runs it daily through `.github/workflows/refresh-bettergov-library.yml`.

## Source snapshot

Read-only source files from `bootdev-projs/ai-bot/data/`:

- `services.json` — 1,000 bettergov.ph directory records: 190 services, 320 offices, 490 agency websites
- `guides.json` — 19 rendered bettergov.ph guides

`./run.sh ingest` parses the snapshot into `data/vault.jsonl` (1,158 units: 19 guides, 139 guide sections, and the directory records) and writes local copies under `data/snapshots/`.

## Limits

- Drafts are deterministic and extractive; no LLM prose pass yet.
- The demo holds 10 published guides under `content/updates/`; more can be added one guide at a time.
- The local glossary covers only services and agencies used by the published guides.
- The snapshot is a point in time. Confirm fees, requirements, and appointments on the official website.
- This library is an independent proof of concept. It is not affiliated with or endorsed by bettergov.ph.
