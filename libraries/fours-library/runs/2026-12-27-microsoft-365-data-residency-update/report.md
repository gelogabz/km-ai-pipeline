# Topic discovery report — 2026-12-27-microsoft-365-data-residency-update

- Generated: 2026-12-27T01:07:39+00:00
- Status: awaiting Gate 1 (report review)

## Trigger update

**Microsoft 365 data residency update**

- Platform: Azure
- Date: 2026-12-08
- Type: pricing · Impact: high
- Source: https://learn.microsoft.com/en-us/partner-center/announcements/2026-december#microsoft-365-data-residency-update

Eligible customers in India, Japan, Canada, the UK, and five European countries (Education only) can choose where data is stored.

## AI pipeline trace

1. Discovery: read the What's New snapshot and selected the trigger update.
2. Snap/diff: compared the update against vault glossary concepts and learning paths.
3. Mediation: scored impact, recency, concept coverage, and glossary path support.
4. Report: prepared rationale, alternatives, and proposed products for Gate 1.

## Score and routing

| Factor | Points | Why |
|---|---|---|
| Impact | 3/3 | Source impact is high. |
| Recency | 1/2 | The update is 13 days before the snapshot's latest update. |
| Concept coverage | 2/2 | Glossary concepts sharing a meaningful title word: 5. |
| Path support | 0/1 | No same-platform glossary path matched. |

**Total: 6/8 — recommend**

Selected “Microsoft 365 data residency update” (Azure, 2026-12-08). Its score is 6/8, routing it as recommend. 5 glossary concepts support it, and the learning path will be generated for this update rather than reused from existing LMS courses. Gate 1 must approve this report before any draft is generated.

## Writing plan (applied after Gate 1 approval)

- Content type: Policy Update
- Persona: Sales Operations & Biz Tech
- UX audience: Tracker
- Writing guide: `cloud-marketplace-news-universal-guide/contexts/writing-guide.md`
- UX outline: `cloud-marketplace-news-universal-guide/contexts/ux-outline.md`

## Related concepts

- **AWS Specialization: Digital Sovereignty** — An AWS Partner specialization category recognizing ISVs and partners whose solutions help customers meet European and government data sovereignty requirements — including EU data residency, operational sovereignty (cloud management by EU-domiciled personnel), and software sovereignty (solutions deployable in on-premises or disconnected environments). Partners with this specialization gain co-sell prioritization with AWS field teams serving EU public sector, financial services, and regulated enterprise accounts, and are surfaced in the AWS European Sovereign Cloud Marketplace buyer discovery experience. Achieving the designation requires demonstrated customer deployments, technical validation, and alignment with the AWS Digital Sovereignty Pledge criteria. ([source](/glossary/aws-specialization-digital-sovereignty/))
- **AMI Listing — AWS European Sovereign Cloud** — The seller registration and publishing workflow for listing Amazon Machine Image (AMI) products on the AWS European Sovereign Cloud (ESC) Marketplace — an operationally distinct process from standard AWS Marketplace AMI publishing. Sellers register for the separate 'AWS Marketplace – European Sovereign Cloud' catalog within their existing commercial AWS Marketplace seller account (accessed through AWS Partner Central via a catalog-selector dropdown), re-submit AMI products through a dedicated onboarding flow scoped to the eusc-de-east-1 partition, and comply with European data residency requirements enforced by that isolated partition. Both AMI and SaaS products are supported for transactable listings in the AWS European Sovereign Cloud Marketplace, each with its own dedicated onboarding guide. ([source](/glossary/ami-listing-aws-european-sovereign-cloud/))
- **Multiparty Private Offer (MPO) — Azure** — Microsoft Marketplace's channel reseller mechanism — the Azure equivalent of AWS's CPPO. An ISV and channel partner collaborate to create a single private offer for an end customer; the partner sets their own margin, and the purchase counts toward the customer's MACC. With Resale-Enabled Offers, authorized channel partners can initiate MPOs independently for each customer deal without requiring per-deal ISV involvement. As of May 27, 2026, MPO is available across 30 European countries, and expanded to Japan, Australia, and South Africa on July 15, 2026. ([source](/glossary/multiparty-private-offer-mpo-azure/))
- **Business Applications Co-sell Incentive — Azure** — A co-sell incentive track in Microsoft Partner Center that applies exclusively to ISV solutions built on Dynamics 365 apps on Dataverse and Power Apps, and Dynamics 365 Operations Apps — structurally separate from Azure IP Co-sell Eligible status. Two tiers exist (Standard and Premium), both requiring active ISV Success program enrollment plus standard co-sell-ready prerequisites. Unlike Azure IP co-sell, this track does not require Azure Consumed Revenue thresholds or a reference architecture diagram; it is governed by offer type (Dynamics 365 and Power Platform only) and ISV Success enrollment. Microsoft sellers handling Dynamics 365 customer engagements are incentivized under MCI to prioritize solutions with this status. ([source](/glossary/business-applications-co-sell-incentive-azure/))
- **AI Apps and Agents — Azure** — A dedicated Microsoft Marketplace category and certification layer for AI and agentic solutions, surfaced in Azure Portal, Azure AI Foundry, Microsoft 365 Copilot, and Teams. Publishers choose between two deployment subtypes — Azure Agents (infrastructure-side, running on Azure compute) and Microsoft 365/Copilot Agents (client-side, integrated with Microsoft 365 surfaces) — and must select an underlying transactable offer type (SaaS, Container, VM, or Azure Application) before the AI Apps and Agents category layer is applied. The Standard Contract for Cloud Marketplace was extended in March 2026 to explicitly cover AI Apps and Agents offers. ISVs listing AI solutions here gain placement in AI-native discovery surfaces alongside the standard Marketplace catalog. ([source](/glossary/ai-apps-and-agents-azure/))

## Proposed draft products (generated only after Gate 1 approval)

- **Instructional material:** Microsoft 365 data residency update: what changed and what to know
  - Markdown lesson using writing guide + UX outline
- **Learning path:** Learning path — Microsoft 365 data residency update
  - Custom lesson sequence generated for this update; no existing LMS lessons reused
  - Terms: AWS Specialization: Digital Sovereignty, AMI Listing — AWS European Sovereign Cloud, Multiparty Private Offer (MPO) — Azure, Business Applications Co-sell Incentive — Azure, AI Apps and Agents — Azure
  - Glossary sequence: —
- **Quiz:** Knowledge check — Microsoft 365 data residency update — 5 questions

## Alternatives considered

| Score | Date | Platform | Title | Why not selected |
|---|---|---|---|---|
| 8 | 2026-12-15 | AWS | AWS Marketplace now supports seller tax management in AWS Partner Central | Higher score (8), but the human supplied this trigger. |
| 7 | 2026-12-21 | Azure | Help customers defend against ARTEX with the Perception trial, now open to customers with ME5 or ME7 | Higher score (7), but the human supplied this trigger. |
| 7 | 2026-12-18 | Azure | Create offers quickly with App Advisor | Higher score (7), but the human supplied this trigger. |
| 7 | 2026-12-18 | Azure | Introducing Azure Catalyst | Higher score (7), but the human supplied this trigger. |

## Human gate 1 — report review

Nothing has been drafted yet. Choose one:

- Approve: `./run.sh report approve 2026-12-27-microsoft-365-data-residency-update`
- Reject: `./run.sh report reject 2026-12-27-microsoft-365-data-residency-update --note "reason"`
