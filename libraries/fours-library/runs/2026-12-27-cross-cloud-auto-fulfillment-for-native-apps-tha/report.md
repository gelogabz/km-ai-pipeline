# Topic discovery report — 2026-12-27-cross-cloud-auto-fulfillment-for-native-apps-tha

- Generated: 2026-12-27T01:07:38+00:00
- Status: awaiting Gate 1 (report review)

## Trigger update

**Cross-Cloud Auto-Fulfillment for Native Apps that share Iceberg tables**

- Platform: Snowflake
- Date: 2026-11-17
- Type: feature · Impact: low
- Source: https://docs.snowflake.com/en/release-notes/2026/other/2026-11-17-native-apps-iceberg-laf

Providers can enable Cross-Cloud Auto-Fulfillment for a Snowflake Native App listing that shares Apache Iceberg™ tables when every Iceberg table the app exposes can be auto-fulfilled, including tables reached through the REFERENCE_USAGE privilege.

## AI pipeline trace

1. Discovery: read the What's New snapshot and selected the trigger update.
2. Snap/diff: compared the update against vault glossary concepts and learning paths.
3. Mediation: scored impact, recency, concept coverage, and glossary path support.
4. Report: prepared rationale, alternatives, and proposed products for Gate 1.

## Score and routing

| Factor | Points | Why |
|---|---|---|
| Impact | 1/3 | Source impact is low. |
| Recency | 0/2 | The update is 34 days before the snapshot's latest update. |
| Concept coverage | 2/2 | Glossary concepts sharing a meaningful title word: 5. |
| Path support | 0/1 | No same-platform glossary path matched. |

**Total: 3/8 — hold**

Selected “Cross-Cloud Auto-Fulfillment for Native Apps that share Iceberg tables” (Snowflake, 2026-11-17). Its score is 3/8, routing it as hold. 5 glossary concepts support it, and the learning path will be generated for this update rather than reused from existing LMS courses. Gate 1 must approve this report before any draft is generated.

## Writing plan (applied after Gate 1 approval)

- Content type: What's New
- Persona: Sales Operations & Biz Tech
- UX audience: Tracker
- Writing guide: `cloud-marketplace-news-universal-guide/contexts/writing-guide.md`
- UX outline: `cloud-marketplace-news-universal-guide/contexts/ux-outline.md`

## Related concepts

- **Cortex Agents and MCP Servers — Snowflake** — A Snowflake Native App Framework capability, generally available August 7, 2026, that lets providers embed a Cortex Agent — a conversational interface over the app's shared data and functions — and a Snowflake-managed or Snowpark Container Services-hosted MCP server directly into a monetizable Snowflake Marketplace listing. The MCP server exposes app objects such as Cortex Search services, semantic views, procedures, and UDFs as MCP tools, and apps can call another app's agent or MCP server via inter-app communication, with each provider controlling what it exposes. ([source](/glossary/cortex-agents-and-mcp-servers-snowflake/))
- **Limited Trial Listing — Snowflake** — A Snowflake Marketplace listing type that gives prospective buyers time-limited or consumption-limited access to a Native App or data product without immediate payment commitment. Providers configure trial duration and access scope; when the trial expires, buyers must convert to a paid listing to retain access. Limited Trial listings are distinct from free-tier listings in that they are explicitly time-bounded and are designed as a conversion funnel entry point for paid Snowflake Marketplace transactions. ([source](/glossary/limited-trial-listing-snowflake/))
- **Marketplace Capacity Drawdown (MCD) — Snowflake** — Snowflake's committed spend mechanism for Marketplace purchases, generally available February 2026. Enterprises pre-commit to Snowflake Marketplace consumption capacity; purchases of participating listings draw down against that committed capacity rather than incurring incremental charges. MCD is the Snowflake-native equivalent of AWS EDP, Azure MACC, and GCP CUD — it is the primary commercial lever for enterprise Snowflake Marketplace procurement. ([source](/glossary/marketplace-capacity-drawdown-mcd-snowflake/))
- **Google BigQuery Integration** — Fours' connection to Google BigQuery that allows Fours to query or update data in BigQuery tables. Used for advanced analytics, custom reporting, and syncing marketplace data into an existing data warehouse. ([source](/glossary/google-bigquery-integration/))
- **Snowflake Data Clean Rooms — Snowflake** — A secure environment that allows multiple parties to join and analyze data without exposing the raw underlying data to each other. Often sold as a specialized application or service on the Snowflake Marketplace. ([source](/glossary/snowflake-data-clean-rooms-snowflake/))

## Proposed draft products (generated only after Gate 1 approval)

- **Instructional material:** Cross-Cloud Auto-Fulfillment for Native Apps that share Iceberg tables: what changed and what to know
  - Markdown lesson using writing guide + UX outline
- **Learning path:** Learning path — Cross-Cloud Auto-Fulfillment for Native Apps that share Iceberg tables
  - Custom lesson sequence generated for this update; no existing LMS lessons reused
  - Terms: Cortex Agents and MCP Servers — Snowflake, Limited Trial Listing — Snowflake, Marketplace Capacity Drawdown (MCD) — Snowflake, Google BigQuery Integration, Snowflake Data Clean Rooms — Snowflake
  - Glossary sequence: —
- **Quiz:** Knowledge check — Cross-Cloud Auto-Fulfillment for Native Apps that share Iceberg tables — 5 questions

## Alternatives considered

| Score | Date | Platform | Title | Why not selected |
|---|---|---|---|---|
| 8 | 2026-12-15 | AWS | AWS Marketplace now supports seller tax management in AWS Partner Central | Higher score (8), but the human supplied this trigger. |
| 7 | 2026-12-21 | Azure | Help customers defend against ARTEX with the Perception trial, now open to customers with ME5 or ME7 | Higher score (7), but the human supplied this trigger. |
| 7 | 2026-12-18 | Azure | Create offers quickly with App Advisor | Higher score (7), but the human supplied this trigger. |
| 7 | 2026-12-18 | Azure | Introducing Azure Catalyst | Higher score (7), but the human supplied this trigger. |

## Human gate 1 — report review

Nothing has been drafted yet. Choose one:

- Approve: `./run.sh report approve 2026-12-27-cross-cloud-auto-fulfillment-for-native-apps-tha`
- Reject: `./run.sh report reject 2026-12-27-cross-cloud-auto-fulfillment-for-native-apps-tha --note "reason"`
