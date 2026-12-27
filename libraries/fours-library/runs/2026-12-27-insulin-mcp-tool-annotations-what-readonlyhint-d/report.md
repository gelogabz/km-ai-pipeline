# Topic discovery report — 2026-12-27-insulin-mcp-tool-annotations-what-readonlyhint-d

- Generated: 2026-12-27T01:07:37+00:00
- Status: awaiting Gate 1 (report review)

## Trigger update

**Insulin: MCP Tool Annotations: What readOnlyHint Decides**

- Platform: Fours
- Date: 2026-12-15
- Type: blog · Impact: low
- Source: https://www.insulin.dev/blog/mcp-tool-annotations/

MCP tool annotations decide which of a server’s tools an agent keeps once you narrow its access. A server that sends none leaves it nothing below Full.

## AI pipeline trace

1. Discovery: read the What's New snapshot and selected the trigger update.
2. Snap/diff: compared the update against vault glossary concepts and learning paths.
3. Mediation: scored impact, recency, concept coverage, and glossary path support.
4. Report: prepared rationale, alternatives, and proposed products for Gate 1.

## Score and routing

| Factor | Points | Why |
|---|---|---|
| Impact | 1/3 | Source impact is low. |
| Recency | 2/2 | The update is 6 days before the snapshot's latest update. |
| Concept coverage | 2/2 | Glossary concepts sharing a meaningful title word: 5. |
| Path support | 0/1 | No same-platform glossary path matched. |

**Total: 5/8 — recommend**

Selected “Insulin: MCP Tool Annotations: What readOnlyHint Decides” (Fours, 2026-12-15). Its score is 5/8, routing it as recommend. 5 glossary concepts support it, and the learning path will be generated for this update rather than reused from existing LMS courses. Gate 1 must approve this report before any draft is generated.

## Writing plan (applied after Gate 1 approval)

- Content type: What's New
- Persona: Sales Operations & Biz Tech
- UX audience: Tracker
- Writing guide: `cloud-marketplace-news-universal-guide/contexts/writing-guide.md`
- UX outline: `cloud-marketplace-news-universal-guide/contexts/ux-outline.md`

## Related concepts

- **MCP Integration — Fours** — A Fours integration type that connects any external Model Context Protocol (MCP)-compatible server to Fours AI, allowing Fours' Insulin agents to discover and use all tools exposed by that server. Supports OAuth (PKCE), client credentials, and API key authentication methods. Fours provides a catalog of 77 pre-configured MCP servers spanning payments, project management, and productivity tools, plus the ability to connect custom MCP servers by URL. The MCP Integration is directionally opposite to the Fours MCP Server — where the MCP Server exposes Fours' own data to external AI tools, the MCP Integration brings external tool capabilities into Fours' AI layer. ([source](/glossary/mcp-integration-fours/))
- **Fours MCP Server** — A production-available server built on the Model Context Protocol (MCP) standard that lets AI assistants and agents interact with Fours' marketplace management platform through natural language. It exposes 120+ tools spanning the full Fours API surface across nine categories: Products & Offers, Buyers & Contacts, Entitlements, Metering & Usage, Billing & Revenue, Support, Operations & Auditing, Co-Sell, and Knowledge Search. An AI client connected to the Fours MCP Server can create offers, manage entitlements, report usage, pull revenue reports, and manage buyer relationships without navigating the Fours Console directly. ([source](/glossary/fours-mcp-server/))
- **Cortex Agents and MCP Servers — Snowflake** — A Snowflake Native App Framework capability, generally available August 7, 2026, that lets providers embed a Cortex Agent — a conversational interface over the app's shared data and functions — and a Snowflake-managed or Snowpark Container Services-hosted MCP server directly into a monetizable Snowflake Marketplace listing. The MCP server exposes app objects such as Cortex Search services, semantic views, procedures, and UDFs as MCP tools, and apps can call another app's agent or MCP server via inter-app communication, with each provider controlling what it exposes. ([source](/glossary/cortex-agents-and-mcp-servers-snowflake/))
- **AWS Marketplace MCP Server — AWS** — An AWS-provided Model Context Protocol (MCP) server (GA May 2026) that enables AI assistants and agents to programmatically discover, evaluate, and transact AWS Marketplace products using natural language queries. Capabilities include finding products by business need, generating AI-written vendor comparison reports, and producing purchase proposals tailored to buyer requirements. Available without coding via the AWS Marketplace connector for Claude, where tool discovery and invocation happen automatically. Distinct from Fours' MCP Integration, which connects Fours platform workflows to AI models — this MCP server is buyer-facing and focused on product discovery and procurement. ([source](/glossary/aws-marketplace-mcp-server-aws/))
- **Marketplace Ingestion MCP — Azure** — A Microsoft-provided Model Context Protocol (MCP) server, announced October 5, 2026 and expanded October 20, 2026, that connects MCP-compatible AI agent tools — such as Visual Studio Code and GitHub Copilot CLI — to Partner Center's Product Ingestion API. Publishers describe a marketplace offer in natural language and the agent drafts, validates, and moves it through certification and publishing, with a human reviewing and approving each change. It's one of three supported publishing paths alongside direct API integration and the GA REST ingestion APIs — existing preview integrations continue working during migration. ([source](/glossary/marketplace-ingestion-mcp-azure/))

## Proposed draft products (generated only after Gate 1 approval)

- **Instructional material:** Insulin: MCP Tool Annotations: What readOnlyHint Decides: what changed and what to know
  - Markdown lesson using writing guide + UX outline
- **Learning path:** Learning path — Insulin: MCP Tool Annotations: What readOnlyHint Decides
  - Custom lesson sequence generated for this update; no existing LMS lessons reused
  - Terms: MCP Integration — Fours, Fours MCP Server, Cortex Agents and MCP Servers — Snowflake, AWS Marketplace MCP Server — AWS, Marketplace Ingestion MCP — Azure
  - Glossary sequence: —
- **Quiz:** Knowledge check — Insulin: MCP Tool Annotations: What readOnlyHint Decides — 5 questions

## Alternatives considered

| Score | Date | Platform | Title | Why not selected |
|---|---|---|---|---|
| 8 | 2026-12-15 | AWS | AWS Marketplace now supports seller tax management in AWS Partner Central | Higher score (8), but the human supplied this trigger. |
| 7 | 2026-12-21 | Azure | Help customers defend against ARTEX with the Perception trial, now open to customers with ME5 or ME7 | Higher score (7), but the human supplied this trigger. |
| 7 | 2026-12-18 | Azure | Create offers quickly with App Advisor | Higher score (7), but the human supplied this trigger. |
| 7 | 2026-12-18 | Azure | Introducing Azure Catalyst | Higher score (7), but the human supplied this trigger. |

## Human gate 1 — report review

Nothing has been drafted yet. Choose one:

- Approve: `./run.sh report approve 2026-12-27-insulin-mcp-tool-annotations-what-readonlyhint-d`
- Reject: `./run.sh report reject 2026-12-27-insulin-mcp-tool-annotations-what-readonlyhint-d --note "reason"`
