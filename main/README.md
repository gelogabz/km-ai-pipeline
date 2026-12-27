# Library generator

`generate.py` creates a standalone library under `libraries/<name>-library/` from a normalized source spec.

```sh
python3 main/generate.py --spec main/examples/sample-source.json
```

It copies `boilerplate/`, writes `source.json` and `workspace.json`, fills the README, and runs initial ingest. It refuses to overwrite an existing library.

Generated libraries are standalone and never import from `main/`. The generator also writes a `scripts/refresh.py` hook and a cron workflow at `.github/workflows/refresh-<name>-library.yml`, seeds a local gitignored `.env` from the ai-bot key when present, and sets the chat port in `workspace.json`. `sync_shared.py` is an optional maintainer tool that copies shared files from `boilerplate/` into existing libraries; `--check` verifies they match.

- `boilerplate/` — pipeline, bot, sitegen, style, and tests copied into each library.
- `examples/sample-source.json` — synthetic fixture used by the generator test.
- `tests/test_generate.py` — generates a sample library and runs both gates.
- `sync_shared.py` — optional copy-only sync for shared bot/site files.

A source spec needs `name`, `title`, `description`, `topics`, and `concepts`. Each topic needs at least 4 concepts. See `../SITE-DETAILS.md` for the full spec shape.
