# Topic discovery report — 2026-12-27-you-can-now-create-reseller-private-offer-plans

- Generated: 2026-12-27T01:07:38+00:00
- Status: awaiting Gate 1 (report review)

## Trigger update

**You can now create reseller private offer plans**

- Platform: GCP
- Date: 2026-11-08
- Type: feature · Impact: low
- Source: https://cloud.google.com/marketplace/docs/partners/release-notes

Feature You can now create reseller private offer plans to amend existing public orders and existing private offers created through the private offer flow. For more information, see reseller private offer plans.

## AI pipeline trace

1. Discovery: read the What's New snapshot and selected the trigger update.
2. Snap/diff: compared the update against vault glossary concepts and learning paths.
3. Mediation: scored impact, recency, concept coverage, and glossary path support.
4. Report: prepared rationale, alternatives, and proposed products for Gate 1.

## Score and routing

| Factor | Points | Why |
|---|---|---|
| Impact | 1/3 | Source impact is low. |
| Recency | 0/2 | The update is 43 days before the snapshot's latest update. |
| Concept coverage | 2/2 | Glossary concepts sharing a meaningful title word: 5. |
| Path support | 0/1 | No same-platform glossary path matched. |

**Total: 3/8 — hold**

Selected “You can now create reseller private offer plans” (GCP, 2026-11-08). Its score is 3/8, routing it as hold. 5 glossary concepts support it, and the learning path will be generated for this update rather than reused from existing LMS courses. Gate 1 must approve this report before any draft is generated.

## Writing plan (applied after Gate 1 approval)

- Content type: What's New
- Persona: Sales AEs
- UX audience: Tracker
- Writing guide: `cloud-marketplace-news-universal-guide/contexts/writing-guide.md`
- UX outline: `cloud-marketplace-news-universal-guide/contexts/ux-outline.md`

## Related concepts

- **Reseller Program — GCP** — Google Cloud Marketplace's channel program allowing authorized partners to resell ISV products via MCPO/RPOP, create private offers for customers, and leverage CUD committed spend. Partners manage orders via the Partner Sales Console. ([source](/glossary/reseller-program-gcp/))
- **Private Offer — AWS** — A custom pricing and terms agreement sent directly to a specific AWS account through AWS Marketplace. ISVs use private offers to negotiate custom pricing, payment schedules — including, as of August 2026, explicit net payment terms of Net 30, 45, 60, or 90 days, with channel partners able to offer terms within ISV-defined maximums — contract durations, and EULA terms outside the public listing price. Private offers are accessed via a unique URL and must be accepted before the expiry date set by the seller. Variants include Express Private Offer (simplified flow), Agreement-Based Offer (ABO, for renewals on existing agreements), and Channel Partner Private Offer (CPPO, for reseller transactions). As of September 2026, sellers can also configure auto-renewal terms so active subscriptions continue without re-negotiation at term end — choosing no price change, a fixed price change, or a bounded price-change range, with buyers able to opt in or out at acceptance and later. ([source](/glossary/private-offer-aws/))
- **Reseller Private Offer Plan (RPOP) — GCP** — GCP Marketplace's channel reseller mechanism — the equivalent of AWS's CPPO. An ISV creates a plan (single-use or multi-use) with a wholesale discount that an authorized reseller uses to create private offers for end customers. Fours manages the full RPOP lifecycle from the console and Salesforce. ([source](/glossary/reseller-private-offer-plan-rpop-gcp/))
- **Marketplace Channel Private Offer (MCPO) — GCP** — GCP Marketplace's channel reseller program — the GCP equivalent of AWS's CPPO. An ISV creates a Reseller Private Offer Plan (RPOP) with a wholesale discount; the reseller uses it to create a private offer with markup for the end customer. MCPO purchases count 100% toward the buyer's CUD committed spend, capped at 25% of total commitment. ([source](/glossary/marketplace-channel-private-offer-mcpo-gcp/))
- **Private Offer — Azure** — A direct ISV-to-customer custom-priced Microsoft Marketplace offer. The ISV creates a private offer in Partner Center for a specific customer, configuring a custom price, discount, or terms on top of an existing published plan. Distinct from Private Plan (a hidden plan within a published offer) and from Multiparty Private Offer (a tri-party ISV+partner+customer deal). Private Offer is the bilateral foundation on which MPO and Resale-Enabled Offers are built. As of July 6, 2026, SaaS and Professional Services private offers support custom contract lengths from 1–120 months (up to 10 years), including non-standard durations, raising the prior 5-year cap. ([source](/glossary/private-offer-azure/))

## Proposed draft products (generated only after Gate 1 approval)

- **Instructional material:** You can now create reseller private offer plans: what changed and what to know
  - Markdown lesson using writing guide + UX outline
- **Learning path:** Learning path — You can now create reseller private offer plans
  - Custom lesson sequence generated for this update; no existing LMS lessons reused
  - Terms: Reseller Program — GCP, Private Offer — AWS, Reseller Private Offer Plan (RPOP) — GCP, Marketplace Channel Private Offer (MCPO) — GCP, Private Offer — Azure
  - Glossary sequence: —
- **Quiz:** Knowledge check — You can now create reseller private offer plans — 5 questions

## Alternatives considered

| Score | Date | Platform | Title | Why not selected |
|---|---|---|---|---|
| 8 | 2026-12-15 | AWS | AWS Marketplace now supports seller tax management in AWS Partner Central | Higher score (8), but the human supplied this trigger. |
| 7 | 2026-12-21 | Azure | Help customers defend against ARTEX with the Perception trial, now open to customers with ME5 or ME7 | Higher score (7), but the human supplied this trigger. |
| 7 | 2026-12-18 | Azure | Create offers quickly with App Advisor | Higher score (7), but the human supplied this trigger. |
| 7 | 2026-12-18 | Azure | Introducing Azure Catalyst | Higher score (7), but the human supplied this trigger. |

## Human gate 1 — report review

Nothing has been drafted yet. Choose one:

- Approve: `./run.sh report approve 2026-12-27-you-can-now-create-reseller-private-offer-plans`
- Reject: `./run.sh report reject 2026-12-27-you-can-now-create-reseller-private-offer-plans --note "reason"`
