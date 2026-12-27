# Topic discovery report — 2026-12-27-building-an-ai-agent-is-easy-the-last-20-is-wher

- Generated: 2026-12-27T02:19:04+00:00
- Status: awaiting Gate 1 (report review)

## Trigger guide

**Building an AI Agent Is Easy. The Last 20% Is Where It Gets Hard.**

- Category: AI Agents
- Agency: daily.dev
- Reviewed: 2026-10-01
- Source: https://daily.dev/posts/building-an-ai-agent-is-easy-the-last-20-is-where-it-gets-hard--jny5of6tc

A conceptual breakdown of why getting an AI agent demo working is the easy 80%, while the remaining 20% — handling tool failures, low-confidence outputs, permission boundaries, human-in-the-loop approvals, cost controls, and auditability — is what actually determines whether…

## AI pipeline trace

1. Discovery: read the source snapshot and selected the trigger guide.
2. Snap/diff: compared the guide against the concept vault.
3. Mediation: scored guide depth, step coverage, concept coverage, and freshness.
4. Report: prepared rationale, alternatives, and proposed products for Gate 1.

## Score and routing

| Factor | Points | Why |
|---|---|---|
| Guide depth | 2/3 | Guide is 4 minutes to read. |
| Step coverage | 1/2 | Guide lists 6 steps across its routes. |
| Concept coverage | 2/2 | 4 related concepts support the path. |
| Freshness | 1/1 | Guide last reviewed 2026-10-01. |

**Total: 6/8 — recommend**

Selected “Building an AI Agent Is Easy. The Last 20% Is Where It Gets Hard.” (AI Agents). Its score is 6/8, routing it as recommend. 4 related concepts support a custom learning path for this topic. Gate 1 must approve this report before any draft is generated.

## Writing plan (applied after Gate 1 approval)

- Content type: How-to guide
- Persona: AI engineer
- UX audience: Public
- Writing guide: `km-ai-pipeline-proj/libraries/dailydev-library/style/writing-guide.md`
- UX outline: `km-ai-pipeline-proj/libraries/dailydev-library/style/ux-outline.md`

## Related concepts

- **AI Agents** — AI systems that plan and use tools to complete tasks, often with a language model at the center. ([source](https://daily.dev/tags/ai-agents))
- **Agentic AI** — AI systems built to reason through multi-step goals, choose actions, and adapt as results come back. ([source](https://daily.dev/tags/agentic-ai))
- **Observability** — Logs, traces, and metrics that show what an AI system did, how long it took, and where it failed. ([source](https://daily.dev/tags/observability))
- **Large Language Models (LLMs)** — Large language models: models trained on text to predict and generate language for answers, code, and actions. ([source](https://daily.dev/tags/llm))

## Proposed draft products (generated only after Gate 1 approval)

- **Instructional material:** Building an AI Agent Is Easy. The Last 20% Is Where It Gets Hard.: what the guide covers
  - Markdown lesson using writing guide + UX outline
- **Learning path:** Learning path — Building an AI Agent Is Easy. The Last 20% Is Where It Gets Hard.
  - Custom lesson sequence generated for this topic; no reused LMS lessons
  - Terms: AI Agents, Agentic AI, Observability, Large Language Models (LLMs)
- **Quiz:** Knowledge check — Building an AI Agent Is Easy. The Last 20% Is Where It Gets Hard. — 5 questions

## Alternatives considered

| Score | Reviewed | Category | Title | Why not selected |
|---|---|---|---|---|
| 7 | 2026-10-02 | AI Agents | Your AI Agent Works. But Is It Actually Ready for Production? | Higher score (7), but the human supplied this trigger. |
| 7 | 2026-09-28 | AI Agents | MCP Crash Course: Model Context Protocol Explained (Simply) | Higher score (7), but the human supplied this trigger. |
| 6 | 2026-09-29 | Web Development | React and Vue's compilers converge, Linear finishes its 1,000-PR CSS migration | Tied on score; lost the date/id tie-break. |
| 5 | 2026-10-01 | Web Development | Linear ditches CSS-in-JS for StyleX, GitHub's migration pays off | Lower score (5 vs 6). |

## Human gate 1 — report review

- Approve: `./run.sh report approve 2026-12-27-building-an-ai-agent-is-easy-the-last-20-is-wher`
- Reject: `./run.sh report reject 2026-12-27-building-an-ai-agent-is-easy-the-last-20-is-wher --note "reason"`
