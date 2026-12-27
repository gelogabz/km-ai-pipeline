# Linux and FOSS

A reviewed library for Linux and open source news from It's FOSS and DistroWatch, with focused coverage of Fedora, Ubuntu, Linux Mint, Pop OS, and Debian.

Generated from `main/` as `libraries/linux-and-foss-library/`. This is the proof of concept for adding new entries from live sources.

## Sources

- It's FOSS feed: <https://feed.itsfoss.com/>
- DistroWatch: <https://distrowatch.com/> (news feed at <https://distrowatch.com/news/dw.xml>)

`scripts/refresh.py` fetches both feeds, resolves It's FOSS redirect links to the original article URL, matches existing entries by URL, updates them in place, and appends new feed items. It also updates `workspace.json` topic-concept mapping. Refresh never publishes; every new entry still goes through both human gates.

## Focus distributions

Fedora, Ubuntu, Linux Mint, Pop OS, and Debian are first-class concepts in `source.json` and categories on the library hub. Feed items whose title or summary mentions one of them are tagged and categorized under that distribution; general Linux and open source stories fall under Linux or Open Source.

## Adding new entries (POC)

```sh
python3 scripts/refresh.py                          # pull new feed entries
./run.sh ingest                                    # rebuild vault from refreshed source.json
./run.sh discover --guide <new-topic-slug>         # or --query "...", or --default
./run.sh report approve <run-id>                   # Gate 1
./run.sh products approve <run-id> --reviewer "Name"  # Gate 2; reviewer goes to contexts/review-log.md
uv run python bot/web.py --port 8003               # site + local Ollama chat
```

The generated GitHub Actions workflow `.github/workflows/refresh-linux-and-foss-library.yml` runs refresh and ingest daily at 06:15 UTC and commits changed snapshot data. New entries become available for `discover` after the refresh and ingest. Only approved entries are published to `content/` and `site/`.

## Flow

```mermaid
flowchart TD
    S["It's FOSS + DistroWatch feeds"] -->|scripts/refresh.py| T["source.json<br/>new entries appended by URL"]
    T -->|./run.sh ingest| V["Vault"]
    V -->|./run.sh discover --guide or --query| R["Gate 1 report"]
    R --> G1{"Gate 1 decision"}
    G1 -->|approve| D["Drafts + Gate 2 report"]
    G1 -->|reject| S1["Stop, nothing drafted"]
    D --> G2{"Gate 2 decision"}
    G2 -->|approve| P["Markdown + glossary + site + bot index"]
    G2 -->|reject| S2["Stop, nothing published"]
```

## Tests

```sh
uv sync
uv run python -m unittest discover -s tests -v
```

## Outputs

- `content/updates/<run-id>/{instructional-material,learning-path,quiz}/index.md`
- `content/glossary/index.md` and `content/glossary/<concept-slug>/index.md`
- `site/` built from Markdown by `sitegen/`
- `data/published.json`, `data/published-vault.jsonl`

## Limits

- Drafts are deterministic and extractive; no LLM prose pass yet.
- The local glossary covers only concepts used by published entries.
- Feed content is a point-in-time snapshot; confirm details on the original article.
