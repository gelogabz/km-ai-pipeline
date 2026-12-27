# Draft review report — 2026-12-27-rag-s-dirty-secret-your-retrieval-isn-t-the-prob

- Generated: 2026-12-27T03:12:49+00:00
- Status: awaiting Gate 2 (final products review)
- Apply order: writing guide → UX outline → sitegen Markdown parser check

## Guides applied

- Writing guide: `km-ai-pipeline-proj/libraries/dailydev-library/style/writing-guide.md` (`bcd7a9f6302f`)
- UX outline: `km-ai-pipeline-proj/libraries/dailydev-library/style/ux-outline.md` (`3ea5f1e2c538`)
- Content type: Explainer · Persona: AI engineer · Audience: Public

## Trigger

**RAG's dirty secret: your retrieval isn't the problem, your prompt is.** — source · AI Agents · 2026-09-29 · https://daily.dev/posts/rag-s-dirty-secret-your-retrieval-isn-t-the-problem-your-prompt-is--wuhmq5xaw

## Draft samples

### Instructional material

- Title: RAG's dirty secret: your retrieval isn't the problem, your prompt is.
- Lead: Building a RAG assistant over dozens of scraped company pages revealed that the real source of hallucinations wasn't retrieval quality but the system prompt.
- Objectives:
  - Describe what the “RAG's dirty secret: your retrieval isn't the problem, your prompt is.” post argues and who it is for.
  - Identify 3 key concepts: Retrieval-Augmented Generation (RAG), Large Language Models (LLMs), Prompt Engineering.
  - Apply the post to a task for an AI engineer by naming one idea to try next.
- Practice task: You are helping an AI engineer apply “RAG's dirty secret: your retrieval isn't the problem, your prompt is.”. Using the post, name one idea you can try in their current project and the concept it connects to. Compare your answer with the Summary and Key points sections of the source post.
- Markdown: `draft/instructional-material/index.md`

### Learning path

- Title: Learning path — RAG's dirty secret: your retrieval isn't the problem, your prompt is.
- Format: custom lesson sequence for this topic (7 steps, about 21 minutes)
- Concepts: Retrieval-Augmented Generation (RAG), Large Language Models (LLMs), Prompt Engineering, Retrieval
- Markdown: `draft/learning-path/index.md`

### Quiz

- Title: Knowledge check — RAG's dirty secret: your retrieval isn't the problem, your prompt is. · 5 questions · types: ORDERING, SINGLE_CHOICE
- Sample question (SINGLE_CHOICE): Which summary best matches the source post “RAG's dirty secret: your retrieval isn't the problem, your prompt is.”?
- Options: As editors add support for swapping AI coding agents (Android Studio's bring-your-own-agent preview, JetBrains Air), the challenge shifts from choosing an agent to preserving a shared definition of done., A component library called UIPKGE offers 74 editable, shadcn-style map components for Vue and Nuxt dashboards: 34 Leaflet examples requiring no API keys (using OpenStreetMap and Esri presets) and 40 Mapbox examples for vector rendering, 3D…, CSS-in-JS is having a rough day., Building a RAG assistant over dozens of scraped company pages revealed that the real source of hallucinations wasn't retrieval quality but the system prompt.
- Answer: Building a RAG assistant over dozens of scraped company pages revealed that the real source of hallucinations wasn't retrieval quality but the system prompt.
- Feedback: The source says: “Building a RAG assistant over dozens of scraped company pages revealed that the real source of hallucinations wasn't retrieval quality but the system prompt.”

## Alignment

- Learning objectives: 3
- Learning path: custom lesson sequence, 7 steps, about 21 minutes
- Concepts: Retrieval-Augmented Generation (RAG), Large Language Models (LLMs), Prompt Engineering, Retrieval
- Quiz: 5 questions traced to objectives and learning-path concepts (ORDERING, SINGLE_CHOICE)
- Evaluation: L1=Informal reaction check after reading; no gate. L2=5 questions knowledge check with explanatory feedback. L3=Optional 7-day follow-up: ask the learner which step they completed or still need to prepare.
- AI bot: Published instructional material and learning path sections will be appended to data/published-vault.jsonl for retrieval.

## Review checklist

| Check | Result |
|---|---|
| Source URL and reviewed date present | pass |
| Persona and audience set | pass |
| Metadata present (category, type, status, reviewed date, relevancy) | pass |
| Learning objectives visible and measurable | pass |
| Persona-specific action included | pass |
| Practice or transfer task included | pass |
| Learning path concepts grounded in the guide | pass |
| Learning path is generated for this topic, not reused from a fixed course | pass |
| Learning path includes objectives, practice, and step checks | pass |
| Glossary links point to local glossary pages | pass |
| Quiz mixes question types | pass |
| Quiz includes explanatory feedback | pass |
| Evaluation plan covers L1/L2 and L3 where required | pass |
| Headline names the topic | pass |
| Reader-first lead verified by editor | manual |
| Every acronym/term explained on first use | manual |
| No hype words | pass |
| Quiz questions trace to objectives and learning path | pass |
| Markdown renders through static-site-gen parser | pass |

## Final Markdown files after Gate 2 approval

- `content/updates/2026-12-27-rag-s-dirty-secret-your-retrieval-isn-t-the-prob/instructional-material/index.md`
- `content/updates/2026-12-27-rag-s-dirty-secret-your-retrieval-isn-t-the-prob/learning-path/index.md`
- `content/updates/2026-12-27-rag-s-dirty-secret-your-retrieval-isn-t-the-prob/quiz/index.md`

## Human gate 2 — draft review

- Approve: `./run.sh products approve 2026-12-27-rag-s-dirty-secret-your-retrieval-isn-t-the-prob`
- Reject: `./run.sh products reject 2026-12-27-rag-s-dirty-secret-your-retrieval-isn-t-the-prob --note "reason"`
