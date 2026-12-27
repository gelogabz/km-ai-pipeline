# Custom learning paths — applied

The previous POC treated existing LMS modules as part of the learning path. That mixed two different jobs: reusing old courses and building a path for a new update. The POC now builds a new path for every update.

## What changed

- `pipeline/ingest.py` no longer reads `lms-courses/`. `data/lms-courses.json` and its `lesson` vault units are gone. The vault now holds glossary terms, glossary paths, walkthroughs, updates, and links.
- Topic discovery no longer scores a "Course hook." It scores impact, recency, concept coverage, and same-platform glossary path support.
- The learning path is a generated lesson sequence for the update:
  - states the outcome and measurable objectives;
  - opens with what changed and why it matters to the persona;
  - teaches up to four grounded concepts in order;
  - adds a short check after each step;
  - ends with a role-based application task and a link to the knowledge check.
- Existing LMS lesson links are gone from the instructional material, learning path, Gate 1 report, Gate 2 report, manifest, and site copy.
- Gate 2 now checks that the learning path is generated per update, not reused, and that it includes objectives, step checks, and practice.
- `bot/prompts.py` describes only the glossary vault and approved content.

## Instructional design basis

- **Alignment:** path outcome and objectives match the lesson and quiz objectives.
- **Practice and retrieval:** each concept step ends with a pause-and-check prompt; the final step applies the update to a role scenario.
- **Cognitive load:** concepts are capped and introduced one at a time with a plain summary, relevance note, and link to the full reference.
- **Emotional design:** the path opens with what changed, keeps checks low-stakes, and ends with a private application task rather than a graded gate.

## Remaining work

- The step stems are still deterministic and repeat across runs. A later prose pass should vary phrasing and make concept steps more update-specific.
- Unmatched updates still fall back to same-platform glossary concepts. Gate 2 keeps `Learning path terms grounded in the update` as `manual` for those runs.
