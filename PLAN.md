# KM AI Pipeline — Plan

## Goal

One repo for generating and running source-grounded libraries. Each library ingests a source snapshot, runs two human gates, publishes Markdown learning products, builds a static site and local glossary, and feeds a local chat assistant. Source projects stay read-only.

## Current shape

- `libraries/bettergov-library/` is the public-services library over the ai-bot bettergov.ph snapshot.
- `libraries/dailydev-library/` is the web development and AI agents library over daily.dev public posts.
- `main/` is the generator. `main/generate.py` copies the boilerplate, writes `source.json` and `workspace.json`, and runs ingest. Code in `main/` is the starting point for new libraries.
- Every library follows the name `{term or topic}-library/` inside `libraries/`.

## Rules

- One vault per library. Lessons, learning paths, and quizzes are generated from `vault.jsonl`. Existing LMS lessons are not reused; the generated learning path is the lesson for that topic.
- Config decides what varies between libraries: source snapshot, topics, concepts, site title, style rules. Keep source-specific parsing in that library's ingest adapter.
- Gates are mandatory. Gate 1 reviews the topic report. Gate 2 reviews the drafts, checklist, and alignment notes. Only approved content reaches `content/`, `content/glossary/`, `site/`, or the bot index.
- Markdown is the source; HTML is a build artifact from the adapted `static-site-gen` parser.
- The bot uses BM25 over the base and approved vaults, local Ollama models for answers, and citations. Keep quiz pages out of the retrieval index.
- Glossary links in content point to local glossary pages. Only concepts used by published topics get pages.
- Keep state on disk as JSON and JSONL. No database, auth, CMS, or scheduler.
- Keep the internal admin review log in `contexts/review-log.md` rather than on library sites; include source links and provenance for every published change.
- Keep edits inside `km-ai-pipeline-proj/`. Do not modify source projects or copy their files without approval.

## Next steps

1. Move the existing raw-source parsers behind a common source adapter shape so `main/` can generate from raw snapshots without per-library ingest edits.
2. Add an optional LLM prose pass behind the same schema, citation, and Gate 2 checks.
3. Re-audit one run from each library after the prose pass and add manual review notes where extractive text still drifts.
4. Add a second generated sample library with a different domain to test the generator beyond public services.
5. Keep the refresh workflow pulling fresh snapshots, then review new topics through both gates before publishing.
