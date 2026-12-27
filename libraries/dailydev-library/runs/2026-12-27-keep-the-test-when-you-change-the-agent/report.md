# Topic discovery report — 2026-12-27-keep-the-test-when-you-change-the-agent

- Generated: 2026-12-27T02:19:04+00:00
- Status: awaiting Gate 1 (report review)

## Trigger guide

**Keep the Test When You Change the Agent**

- Category: AI Agents
- Agency: daily.dev
- Reviewed: 2026-09-29
- Source: https://daily.dev/posts/keep-the-test-when-you-change-the-agent-7elk0d54a

As editors add support for swapping AI coding agents (Android Studio's bring-your-own-agent preview, JetBrains Air), the challenge shifts from choosing an agent to preserving a shared definition of done.

## AI pipeline trace

1. Discovery: read the source snapshot and selected the trigger guide.
2. Snap/diff: compared the guide against the concept vault.
3. Mediation: scored guide depth, step coverage, concept coverage, and freshness.
4. Report: prepared rationale, alternatives, and proposed products for Gate 1.

## Score and routing

| Factor | Points | Why |
|---|---|---|
| Guide depth | 1/3 | Guide is 3 minutes to read. |
| Step coverage | 1/2 | Guide lists 6 steps across its routes. |
| Concept coverage | 2/2 | 4 related concepts support the path. |
| Freshness | 1/1 | Guide last reviewed 2026-09-29. |

**Total: 5/8 — recommend**

Selected “Keep the Test When You Change the Agent” (AI Agents). Its score is 5/8, routing it as recommend. 4 related concepts support a custom learning path for this topic. Gate 1 must approve this report before any draft is generated.

## Writing plan (applied after Gate 1 approval)

- Content type: How-to guide
- Persona: AI engineer
- UX audience: Public
- Writing guide: `km-ai-pipeline-proj/libraries/dailydev-library/style/writing-guide.md`
- UX outline: `km-ai-pipeline-proj/libraries/dailydev-library/style/ux-outline.md`

## Related concepts

- **AI Agents** — AI systems that plan and use tools to complete tasks, often with a language model at the center. ([source](https://daily.dev/tags/ai-agents))
- **Software Testing** — Checking software behavior with repeatable cases so changes do not silently break what works. ([source](https://daily.dev/tags/testing))
- **AI Evals** — Repeatable tests and scores used to measure whether an AI feature or agent is reliable. ([source](https://daily.dev/tags/evals))
- **Developer Tools** — Software that helps developers write, test, debug, review, and ship code. ([source](https://daily.dev/tags/developer-tools))

## Proposed draft products (generated only after Gate 1 approval)

- **Instructional material:** Keep the Test When You Change the Agent: what the guide covers
  - Markdown lesson using writing guide + UX outline
- **Learning path:** Learning path — Keep the Test When You Change the Agent
  - Custom lesson sequence generated for this topic; no reused LMS lessons
  - Terms: AI Agents, Software Testing, AI Evals, Developer Tools
- **Quiz:** Knowledge check — Keep the Test When You Change the Agent — 5 questions

## Alternatives considered

| Score | Reviewed | Category | Title | Why not selected |
|---|---|---|---|---|
| 7 | 2026-10-02 | AI Agents | Your AI Agent Works. But Is It Actually Ready for Production? | Higher score (7), but the human supplied this trigger. |
| 7 | 2026-09-28 | AI Agents | MCP Crash Course: Model Context Protocol Explained (Simply) | Higher score (7), but the human supplied this trigger. |
| 6 | 2026-10-01 | AI Agents | Building an AI Agent Is Easy. The Last 20% Is Where It Gets Hard. | Higher score (6), but the human supplied this trigger. |
| 6 | 2026-09-29 | Web Development | React and Vue's compilers converge, Linear finishes its 1,000-PR CSS migration | Higher score (6), but the human supplied this trigger. |

## Human gate 1 — report review

- Approve: `./run.sh report approve 2026-12-27-keep-the-test-when-you-change-the-agent`
- Reject: `./run.sh report reject 2026-12-27-keep-the-test-when-you-change-the-agent --note "reason"`
