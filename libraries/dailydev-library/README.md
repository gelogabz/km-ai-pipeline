# Daily.dev Library

A reviewed library of web development and AI agent posts from daily.dev, with the same two-gate flow, Markdown products, site, local glossary, and chat assistant as the other libraries.

Generated from `main/` as `libraries/dailydev-library/`.

## Flow

```mermaid
flowchart TD
    T["Source topic"] -->|"./run.sh discover --guide ..."| R["Topic discovery report<br/>Gate 1"]
    R --> G1{"Gate 1: report decision"}
    G1 -->|"report approve"| D["Drafts + draft review report<br/>Gate 2"]
    G1 -->|"report reject"| S1["Stop, no drafts"]
    D --> G2{"Gate 2: products decision"}
    G2 -->|"products approve"| P["Markdown products + local glossary<br/>+ static site + bot index"]
    G2 -->|"products reject"| S2["Stop, nothing published"]
```

## Run it

```sh
cd libraries/dailydev-library
./run.sh ingest                                    # build vault from source.json
./run.sh discover --guide <topic-slug>             # or --query "...", or --default
./run.sh report approve <run-id>                   # Gate 1
./run.sh products approve <run-id>                 # Gate 2
uv run python bot/web.py --port 8002               # site + local Ollama chat
```

Tests:

```sh
uv sync
uv run python -m unittest discover -s tests -v
```

## Refresh

```sh
python3 scripts/refresh.py     # pull fresh daily.dev web development and AI agent posts into source.json
./run.sh ingest
```

The script reads daily.dev public sitemaps and markdown post pages, keeps only posts tagged in web development or AI agent topics, and balances web and AI topics. GitHub Actions can run this daily through `.github/workflows/refresh-dailydev-library.yml`.

## Source

`source.json` holds the normalized topic and concept records used by `./run.sh ingest`.
`workspace.json` maps each topic slug to its concept slugs and holds the site title.

## Outputs

- `content/updates/<run-id>/{instructional-material,learning-path,quiz}/index.md`
- `content/glossary/index.md` and `content/glossary/<concept-slug>/index.md`
- `site/` built from Markdown by `sitegen/`
- `data/published.json`, `data/published-vault.jsonl`

## Limits

- Drafts are deterministic and extractive; no LLM prose pass yet.
- The local glossary covers only concepts used by published topics.
- Confirm details on the official source before acting.
