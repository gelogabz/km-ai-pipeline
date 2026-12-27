# Draft review report — 2026-12-27-insulin-mcp-tool-annotations-what-readonlyhint-d

- Generated: 2026-12-27T01:07:37+00:00
- Status: awaiting Gate 2 (final products review)
- Apply order: writing guide → UX outline → sitegen Markdown parser check

## Guides applied

- Writing guide: `cloud-marketplace-news-universal-guide/contexts/writing-guide.md` (`19dfe28e7d38`)
- UX outline: `cloud-marketplace-news-universal-guide/contexts/ux-outline.md` (`b6e54ff62ded`)
- Content type: What's New · Persona: Sales Operations & Biz Tech · Audience: Tracker

## Trigger

**Insulin: MCP Tool Annotations: What readOnlyHint Decides** — Fours · 2026-12-15 · https://www.insulin.dev/blog/mcp-tool-annotations/

## Draft samples

### Instructional material

- Title: Insulin: MCP Tool Annotations: What readOnlyHint Decides
- Lead: This update matters to Sales Operations & Biz Tech teams working in Fours. MCP tool annotations decide which of a server’s tools an agent keeps once you narrow its access. A server that sends none leaves it nothing below Full.
- Objectives:
  - Describe what changed in the Fours update from 2026-12-15 in one or two sentences.
  - Identify 3 key concepts connected to the update: MCP Integration — Fours, Fours MCP Server, Cortex Agents and MCP Servers — Snowflake.
  - Apply the update to a Sales Operations & Biz Tech scenario by choosing the right concept and next step.
- Practice task: You are supporting a Sales Operations & Biz Tech teammate on Fours. They forward the 2026-12-15 update and ask what changed and what your team should check first. Answer in your own words, then compare with “What changed for you” and confirm details in the source update.
- Markdown: `draft/instructional-material/index.md`

### Learning path

- Title: Learning path — Insulin: MCP Tool Annotations: What readOnlyHint Decides
- Format: custom lesson sequence for this update (6 steps, about 18 minutes; no reused LMS lessons)
- Terms: Insulin: MCP Tool Annotations: What readOnlyHint Decides, MCP Integration — Fours, Fours MCP Server, Cortex Agents and MCP Servers — Snowflake, AWS Marketplace MCP Server — AWS
- Glossary sequence: —
- Markdown: `draft/learning-path/index.md`

### Quiz

- Title: Knowledge check — Insulin: MCP Tool Annotations: What readOnlyHint Decides · 5 questions · types: ORDERING, SINGLE_CHOICE
- Sample question (SINGLE_CHOICE): A Sales Operations & Biz Tech teammate asks what changed in the Fours update from 2026-12-15. Which summary matches the source update?
- Options: Insulin's allowlist decides which systems an agent can reach, and each one's Read-only or Edit setting decides whether the agent keeps that system's write tools., A job run keeps a full tool-call transcript now — which tools ran, in what order, what each returned, and how long it took — so a scheduled or on-demand run is more than its final answer, and a run that failed shows how far it got., Azure Microsoft Marketplace MCP Server, Explained Microsoft now offers an MCP server that lets an AI agent create, validate and publish your Marketplace offers., MCP tool annotations decide which of a server’s tools an agent keeps once you narrow its access.
- Answer: MCP tool annotations decide which of a server’s tools an agent keeps once you narrow its access.
- Feedback: The source update says: “MCP tool annotations decide which of a server’s tools an agent keeps once you narrow its access. A server that sends none leaves it nothing below Full.”

## Alignment

- Learning objectives: 3
- Learning path: custom lesson sequence, 6 steps, about 18 minutes
- Learning path inputs: 5 terms · glossary path: none
- Quiz: 5 questions traced to objectives and learning-path terms (ORDERING, SINGLE_CHOICE)
- Evaluation: L1=Informal reaction check after reading; no gate. L2=5 questions knowledge check with explanatory feedback. L3=Optional 30-day follow-up: ask the learner what changed in their workflow.
- AI bot: Published instructional material, learning path, and quiz sections will be appended to data/published-vault.jsonl for retrieval.

## Review checklist

| Check | Result |
|---|---|
| Source URL and date present | pass |
| Persona and audience set | pass |
| UX card metadata present (domain, type, status, timestamp, relevancy) | pass |
| Learning objectives visible and measurable | pass |
| Persona-specific action included | pass |
| Practice or transfer task included | pass |
| Learning path terms grounded in the update | pass |
| Learning path is generated per update, not reused from existing LMS lessons | pass |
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

- `content/updates/2026-12-27-insulin-mcp-tool-annotations-what-readonlyhint-d/instructional-material/index.md`
- `content/updates/2026-12-27-insulin-mcp-tool-annotations-what-readonlyhint-d/learning-path/index.md`
- `content/updates/2026-12-27-insulin-mcp-tool-annotations-what-readonlyhint-d/quiz/index.md`

## Human gate 2 — draft review

- Approve: `./run.sh products approve 2026-12-27-insulin-mcp-tool-annotations-what-readonlyhint-d`
- Reject: `./run.sh products reject 2026-12-27-insulin-mcp-tool-annotations-what-readonlyhint-d --note "reason"`
