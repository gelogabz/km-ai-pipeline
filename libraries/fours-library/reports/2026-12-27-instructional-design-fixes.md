# Instructional Design Fixes — Applied

Follow-up to `2026-12-27-instructional-design-audit.md`. Code changed in `pipeline/flow.py`, then all 10 runs were regenerated through both gates.

## Fixed

- **Visible objectives:** every instructional material now has `## What you'll be able to do` with three measurable objectives; objectives are stored in the manifest and Gate 2 report.
- **Persona action:** `## What this means for <persona>` gives a concrete role-specific check, and the lead now addresses the reader before the source summary.
- **Practice:** `## Try it` adds a role-based scenario task to every material.
- **Content type:** Action Required now requires a real deadline plus an action signal. App Advisor is What's New; CSP Program Guide clarifications is Action Required with the January 19, 2027 deadline.
- **Learning path:** starts with the source update itself, takes grounded terms first, falls back to the same platform's glossary essentials instead of unrelated clouds, and caps at four glossary concepts.
- **Quiz:** 5 questions per run with mixed types — one source-summary match, three scenario-framed concept items with plausible same-tag distractors, one ordering item. Answers and explanatory feedback now appear on the page under `## Answers and feedback`.
- **Cognitive load:** material key concepts now show the top three concepts with one-sentence summaries and links to the full definitions.
- **Evaluation:** each manifest and Gate 2 report records L1, L2, and L3 follow-up; L3 is deadline-based for Action Required.
- **Gate 2 checklist:** added objectives, persona action, practice, path grounding, quiz type mix, explanatory feedback, and evaluation checks.
- **Bot index:** published quiz pages are excluded from retrieval so answer keys and question text do not outrank knowledge pages.

## Regenerated library

10 published runs, 31 Markdown files, 31 HTML pages. Every run now has 3 objectives, a Try it task, 5 mixed-type questions with feedback, and a persona action.

## Remaining manual checks

- Reader-first lead and acronym expansion still need editor review; generated text is extractive.
- Unmatched updates (data residency, App Advisor, Snowflake Iceberg) use a same-platform glossary foundations fallback. Gate 2 flags `Learning path terms grounded in the update` as `manual` so reviewers can replace those steps or add a source-derived concept.
