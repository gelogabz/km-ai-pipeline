# Topic discovery report — 2026-12-27-create-offers-quickly-with-app-advisor

- Generated: 2026-12-27T01:07:36+00:00
- Status: awaiting Gate 1 (report review)

## Trigger update

**Create offers quickly with App Advisor**

- Platform: Azure
- Date: 2026-12-18
- Type: blog · Impact: high
- Source: https://learn.microsoft.com/en-us/partner-center/announcements/2026-december#create-offers-quickly-with-app-advisor

Use your product materials to pre-fill more than 20 fields, draft a Microsoft Marketplace listing, and preview it before publishing.

## AI pipeline trace

1. Discovery: read the What's New snapshot and selected the trigger update.
2. Snap/diff: compared the update against vault glossary concepts and learning paths.
3. Mediation: scored impact, recency, concept coverage, and glossary path support.
4. Report: prepared rationale, alternatives, and proposed products for Gate 1.

## Score and routing

| Factor | Points | Why |
|---|---|---|
| Impact | 3/3 | Source impact is high. |
| Recency | 2/2 | The update is 3 days before the snapshot's latest update. |
| Concept coverage | 2/2 | Glossary concepts sharing a meaningful title word: 5. |
| Path support | 0/1 | No same-platform glossary path matched. |

**Total: 7/8 — recommend**

Selected “Create offers quickly with App Advisor” (Azure, 2026-12-18). Its score is 7/8, routing it as recommend. 5 glossary concepts support it, and the learning path will be generated for this update rather than reused from existing LMS courses. Gate 1 must approve this report before any draft is generated.

## Writing plan (applied after Gate 1 approval)

- Content type: What's New
- Persona: Sales Operations & Biz Tech
- UX audience: Tracker
- Writing guide: `cloud-marketplace-news-universal-guide/contexts/writing-guide.md`
- UX outline: `cloud-marketplace-news-universal-guide/contexts/ux-outline.md`

## Related concepts

- **Dynamics 365 App** — Fours' managed Dynamics 365 Sales application (in preview, not yet listed on AppSource) that lets sales teams manage AWS Marketplace deals directly from an opportunity record, beyond the standard Microsoft Dynamics 365 Integration's CRM data sync. A Fours button on the opportunity page opens a side pane to view co-sells, offers, and agreements; create AWS private offers (SaaS, Container, AMI, Professional Services, Machine Learning) or save them as drafts; create resale authorizations and CPPOs for channel partners; build offer sets of 2-7 products; amend, cancel, extend, or clone active agreements; and share an opportunity to AWS as a co-sell using an AI-assisted fill. Requires the org-level Microsoft Dynamics 365 Integration to already be connected, and each user needs an assigned Fours security role in Dynamics 365 to use it. AWS is the only supported marketplace; Azure and GCP aren't yet available. ([source](/glossary/dynamics-365-app/))
- **Product Ingestion API — Azure** — Microsoft's unified REST API for programmatic offer management in Partner Center, replacing the legacy Cloud Partner Portal (CPP) API. Uses a declarative, desired-state submission pattern rather than step-by-step calls. Supports all transactable offer types — SaaS, Azure VM, Container, Azure Application, Professional Service, the three Dynamics 365 offer variants (Business Central, Dataverse/Power Apps, Operations), Power BI app and visual, Microsoft 365 and Copilot apps/agents, Office Add-ins, SharePoint Solutions, and private offers. As of October 20, 2026, the SaaS and virtual machine ingestion APIs reached General Availability, and the API now covers every Microsoft Marketplace product — publishers can choose agent-assisted publishing via the Marketplace Ingestion MCP, direct API integration, or the GA REST APIs, with existing preview integrations continuing to work during migration. The Azure equivalent of the AWS Marketplace Catalog API. ([source](/glossary/product-ingestion-api-azure/))
- **Marketplace Ingestion MCP — Azure** — A Microsoft-provided Model Context Protocol (MCP) server, announced October 5, 2026 and expanded October 20, 2026, that connects MCP-compatible AI agent tools — such as Visual Studio Code and GitHub Copilot CLI — to Partner Center's Product Ingestion API. Publishers describe a marketplace offer in natural language and the agent drafts, validates, and moves it through certification and publishing, with a human reviewing and approving each change. It's one of three supported publishing paths alongside direct API integration and the GA REST ingestion APIs — existing preview integrations continue working during migration. ([source](/glossary/marketplace-ingestion-mcp-azure/))
- **Test Purchase** — Subscribing to or purchasing your own marketplace listing before it goes live, to verify the buyer experience end to end. On AWS Marketplace, a listing stays in 'Limited' status pre-publication — its product detail page visible only to the seller's own account — making a self-subscription safe to run; AWS doesn't support self-service cancellation of a test order, so unwinding one typically requires an AWS Support request. On Microsoft Marketplace, publishers test via a separate DEV offer or a private test plan on the production offer, then use the publisher-sign-off preview link to subscribe through the Azure portal; completing a real end-to-end purchase first requires notifying Microsoft via a support ticket so no charge is processed. On GCP Marketplace, publishers preview and test a SaaS product in the Producer Portal using a Test Billing Account, which discounts usage by 100% so a test purchase incurs no real cost. ([source](/glossary/test-purchase/))
- **Listing Access History — Snowflake** — A Snowflake provider-side analytics view (`LISTING_ACCESS_HISTORY`) that shows how consumers query a provider's shared Marketplace listings. As of a general-availability update on October 12, 2026, the view gained predicate-level detail and query-type information, giving providers substantially more visibility into consumer usage patterns than the prior version offered. ([source](/glossary/listing-access-history-snowflake/))

## Proposed draft products (generated only after Gate 1 approval)

- **Instructional material:** Create offers quickly with App Advisor: what changed and what to know
  - Markdown lesson using writing guide + UX outline
- **Learning path:** Learning path — Create offers quickly with App Advisor
  - Custom lesson sequence generated for this update; no existing LMS lessons reused
  - Terms: Dynamics 365 App, Product Ingestion API — Azure, Marketplace Ingestion MCP — Azure, Test Purchase, Listing Access History — Snowflake
  - Glossary sequence: —
- **Quiz:** Knowledge check — Create offers quickly with App Advisor — 5 questions

## Alternatives considered

| Score | Date | Platform | Title | Why not selected |
|---|---|---|---|---|
| 8 | 2026-12-15 | AWS | AWS Marketplace now supports seller tax management in AWS Partner Central | Higher score (8), but the human supplied this trigger. |
| 7 | 2026-12-21 | Azure | Help customers defend against ARTEX with the Perception trial, now open to customers with ME5 or ME7 | Tied on score; lost the date/id tie-break. |
| 7 | 2026-12-18 | Azure | Introducing Azure Catalyst | Tied on score; lost the date/id tie-break. |
| 7 | 2026-12-18 | Azure | New resources to drive Copilot usage and adoption | Tied on score; lost the date/id tie-break. |

## Human gate 1 — report review

Nothing has been drafted yet. Choose one:

- Approve: `./run.sh report approve 2026-12-27-create-offers-quickly-with-app-advisor`
- Reject: `./run.sh report reject 2026-12-27-create-offers-quickly-with-app-advisor --note "reason"`
