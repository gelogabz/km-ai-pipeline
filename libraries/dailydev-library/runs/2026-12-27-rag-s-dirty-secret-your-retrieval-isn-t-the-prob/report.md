# Topic discovery report — 2026-12-27-rag-s-dirty-secret-your-retrieval-isn-t-the-prob

- Generated: 2026-12-27T02:19:04+00:00
- Status: awaiting Gate 1 (report review)

## Trigger guide

**RAG's dirty secret: your retrieval isn't the problem, your prompt is.**

- Category: AI Agents
- Agency: daily.dev
- Reviewed: 2026-09-29
- Source: https://daily.dev/posts/rag-s-dirty-secret-your-retrieval-isn-t-the-problem-your-prompt-is--wuhmq5xaw

Building a RAG assistant over dozens of scraped company pages revealed that the real source of hallucinations wasn't retrieval quality but the system prompt.

## AI pipeline trace

1. Discovery: read the source snapshot and selected the trigger guide.
2. Snap/diff: compared the guide against the concept vault.
3. Mediation: scored guide depth, step coverage, concept coverage, and freshness.
4. Report: prepared rationale, alternatives, and proposed products for Gate 1.

## Score and routing

| Factor | Points | Why |
|---|---|---|
| Guide depth | 1/3 | Guide is 1 minute to read. |
| Step coverage | 1/2 | Guide lists 6 steps across its routes. |
| Concept coverage | 2/2 | 4 related concepts support the path. |
| Freshness | 1/1 | Guide last reviewed 2026-09-29. |

**Total: 5/8 — recommend**

Selected “RAG's dirty secret: your retrieval isn't the problem, your prompt is.” (AI Agents). Its score is 5/8, routing it as recommend. 4 related concepts support a custom learning path for this topic. Gate 1 must approve this report before any draft is generated.

## Writing plan (applied after Gate 1 approval)

- Content type: How-to guide
- Persona: AI engineer
- UX audience: Public
- Writing guide: `km-ai-pipeline-proj/libraries/dailydev-library/style/writing-guide.md`
- UX outline: `km-ai-pipeline-proj/libraries/dailydev-library/style/ux-outline.md`

## Related concepts

- **Retrieval-Augmented Generation (RAG)** — Retrieval-augmented generation: retrieving source passages first, then giving them to a model to answer from. ([source](https://daily.dev/tags/rag))
- **Large Language Models (LLMs)** — Large language models: models trained on text to predict and generate language for answers, code, and actions. ([source](https://daily.dev/tags/llm))
- **Prompt Engineering** — Writing and testing instructions so a language model produces reliable, grounded output. ([source](https://daily.dev/tags/prompt-engineering))
- **Retrieval** — Finding the most relevant passages from a collection before asking a model to answer or act. ([source](https://daily.dev/tags/retrieval))

## Proposed draft products (generated only after Gate 1 approval)

- **Instructional material:** RAG's dirty secret: your retrieval isn't the problem, your prompt is.: what the guide covers
  - Markdown lesson using writing guide + UX outline
- **Learning path:** Learning path — RAG's dirty secret: your retrieval isn't the problem, your prompt is.
  - Custom lesson sequence generated for this topic; no reused LMS lessons
  - Terms: Retrieval-Augmented Generation (RAG), Large Language Models (LLMs), Prompt Engineering, Retrieval
- **Quiz:** Knowledge check — RAG's dirty secret: your retrieval isn't the problem, your prompt is. — 5 questions

## Alternatives considered

| Score | Reviewed | Category | Title | Why not selected |
|---|---|---|---|---|
| 7 | 2026-10-02 | AI Agents | Your AI Agent Works. But Is It Actually Ready for Production? | Higher score (7), but the human supplied this trigger. |
| 7 | 2026-09-28 | AI Agents | MCP Crash Course: Model Context Protocol Explained (Simply) | Higher score (7), but the human supplied this trigger. |
| 6 | 2026-10-01 | AI Agents | Building an AI Agent Is Easy. The Last 20% Is Where It Gets Hard. | Higher score (6), but the human supplied this trigger. |
| 6 | 2026-09-29 | Web Development | React and Vue's compilers converge, Linear finishes its 1,000-PR CSS migration | Higher score (6), but the human supplied this trigger. |

## Human gate 1 — report review

- Approve: `./run.sh report approve 2026-12-27-rag-s-dirty-secret-your-retrieval-isn-t-the-prob`
- Reject: `./run.sh report reject 2026-12-27-rag-s-dirty-secret-your-retrieval-isn-t-the-prob --note "reason"`
