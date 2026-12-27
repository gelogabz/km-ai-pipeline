# Knowledge check — Insulin: MCP Tool Annotations: What readOnlyHint Decides

**Tier:** Quick Check · **Questions:** 5 · **Pass bar:** Informal, no gate
**Traces to:** [Learning path](/updates/2026-12-27-insulin-mcp-tool-annotations-what-readonlyhint-d/learning-path/) · [Instructional material](/updates/2026-12-27-insulin-mcp-tool-annotations-what-readonlyhint-d/instructional-material/)

## Questions

### Question 1

A Sales Operations & Biz Tech teammate asks what changed in the Fours update from 2026-12-15. Which summary matches the source update?

- a) Insulin's allowlist decides which systems an agent can reach, and each one's Read-only or Edit setting decides whether the agent keeps that system's write tools.
- b) A job run keeps a full tool-call transcript now — which tools ran, in what order, what each returned, and how long it took — so a scheduled or on-demand run is more than its final answer, and a run that failed shows how far it got.
- c) Azure Microsoft Marketplace MCP Server, Explained Microsoft now offers an MCP server that lets an AI agent create, validate and publish your Marketplace offers.
- d) MCP tool annotations decide which of a server’s tools an agent keeps once you narrow its access.

### Question 2

Your Sales Operations & Biz Tech teammate needs a term for this description:

“A Fours integration type that connects any external Model Context Protocol (MCP)-compatible server to Fours AI, allowing Fours' Insulin agents to discover and use all tools exposed by that server.”

Which concept should you point them to?

- a) Fours MCP Server
- b) MCP Integration — Fours
- c) Cortex Agents and MCP Servers — Snowflake
- d) Co-Sell MCP Server — Fours

### Question 3

Your Sales Operations & Biz Tech teammate needs a term for this description:

“A production-available server built on the Model Context Protocol (MCP) standard that lets AI assistants and agents interact with Fours' marketplace management platform through natural language.”

Which concept should you point them to?

- a) Cortex Agents and MCP Servers — Snowflake
- b) MCP Integration — Fours
- c) Co-Sell MCP Server — Fours
- d) Fours MCP Server

### Question 4

Your Sales Operations & Biz Tech teammate needs a term for this description:

“A Snowflake Native App Framework capability, generally available August 7, 2026, that lets providers embed a Cortex Agent — a conversational interface over the app's shared data and functions — and a Snowflake-managed or Snowpark Container Services-hosted MCP server directly…”

Which concept should you point them to?

- a) Cortex Agents and MCP Servers — Snowflake
- b) Limited Trial Listing — Snowflake
- c) MCP Integration — Fours
- d) Fours MCP Server

### Question 5 — ordering

Put these concepts in the order they appear in the learning path.

- MCP Integration — Fours
- Fours MCP Server
- Cortex Agents and MCP Servers — Snowflake
- AWS Marketplace MCP Server — AWS

## Answers and feedback

### Question 1

**Correct answer:** d) MCP tool annotations decide which of a server’s tools an agent keeps once you narrow its access.

**Feedback:** The source update says: “MCP tool annotations decide which of a server’s tools an agent keeps once you narrow its access. A server that sends none leaves it nothing below Full.”

### Question 2

**Correct answer:** b) MCP Integration — Fours

**Feedback:** MCP Integration — Fours: A Fours integration type that connects any external Model Context Protocol (MCP)-compatible server to Fours AI, allowing Fours' Insulin agents to discover and use all tools exposed by that server. Supports OAuth (PKCE), client credentials, and API key authentication methods. Fours provides a catalog of 77 pre-configured MCP servers spanning payments, project management, and productivity tools, plus the ability to connect custom MCP servers by URL. The MCP Integration is directionally opposite to the Fours MCP Server — where the MCP Server exposes Fours' own data to external AI tools, the MCP Integration brings external tool capabilities into Fours' AI layer. [Glossary reference](/glossary/mcp-integration-fours/)

### Question 3

**Correct answer:** d) Fours MCP Server

**Feedback:** Fours MCP Server: A production-available server built on the Model Context Protocol (MCP) standard that lets AI assistants and agents interact with Fours' marketplace management platform through natural language. It exposes 120+ tools spanning the full Fours API surface across nine categories: Products & Offers, Buyers & Contacts, Entitlements, Metering & Usage, Billing & Revenue, Support, Operations & Auditing, Co-Sell, and Knowledge Search. An AI client connected to the Fours MCP Server can create offers, manage entitlements, report usage, pull revenue reports, and manage buyer relationships without navigating the Fours Console directly. [Glossary reference](/glossary/fours-mcp-server/)

### Question 4

**Correct answer:** a) Cortex Agents and MCP Servers — Snowflake

**Feedback:** Cortex Agents and MCP Servers — Snowflake: A Snowflake Native App Framework capability, generally available August 7, 2026, that lets providers embed a Cortex Agent — a conversational interface over the app's shared data and functions — and a Snowflake-managed or Snowpark Container Services-hosted MCP server directly into a monetizable Snowflake Marketplace listing. The MCP server exposes app objects such as Cortex Search services, semantic views, procedures, and UDFs as MCP tools, and apps can call another app's agent or MCP server via inter-app communication, with each provider controlling what it exposes. [Glossary reference](/glossary/cortex-agents-and-mcp-servers-snowflake/)

### Question 5

Correct order:

1. MCP Integration — Fours
2. Fours MCP Server
3. Cortex Agents and MCP Servers — Snowflake
4. AWS Marketplace MCP Server — AWS

**Feedback:** The learning path orders concepts as: MCP Integration — Fours → Fours MCP Server → Cortex Agents and MCP Servers — Snowflake → AWS Marketplace MCP Server — AWS.

## Alignment

- Each question maps to an objective and the aligned learning path.
- Objectives: Describe what changed in the Fours update from 2026-12-15 in one or two sentences.; Identify 3 key concepts connected to the update: MCP Integration — Fours, Fours MCP Server, Cortex Agents and MCP Servers — Snowflake.; Apply the update to a Sales Operations & Biz Tech scenario by choosing the right concept and next step.
- Learning path: 6 steps, about 18 minutes, generated for this update.
