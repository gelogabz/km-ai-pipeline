# Local glossary — applied

The glossary prototype is not deployed, so every `Full reference` link in the demo pointed at a 404. The POC now builds a small glossary of its own.

## What changed

- Glossary links in published content now use local paths:
  - `/glossary/<term-slug>/`
  - `/glossary/paths/<path-slug>/` for optional reading sequences
  - `/glossary/` for the index
- Publishing rebuilds `content/glossary/` from the published runs and the vault. Only terms used by the 10 updates and their optional reading sequences get pages.
- Each term page shows the definition, platform/category/level metadata, and links to the updates and reading sequences where the term appears.
- Each reading-sequence page lists its steps and links to the local term pages.
- Gate 1 reports, Gate 2 reports, manifests, learner materials, learning paths, and quiz feedback no longer carry the undeployed glossary URLs.
- The bot rewrites glossary citations to local glossary pages when those pages exist, and falls back to `/glossary/` for other glossary records.
- The site footer links to `/glossary/`.

## Scope

The glossary is intentionally incomplete. It is not a port of the full glossary app, and it does not include terms that no published update uses.
