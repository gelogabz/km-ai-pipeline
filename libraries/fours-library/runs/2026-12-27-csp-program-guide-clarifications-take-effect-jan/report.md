# Topic discovery report — 2026-12-27-csp-program-guide-clarifications-take-effect-jan

- Generated: 2026-12-27T01:07:36+00:00
- Status: awaiting Gate 1 (report review)

## Trigger update

**CSP Program Guide clarifications take effect January 19, 2027**

- Platform: Azure
- Date: 2026-12-21
- Type: pricing · Impact: medium
- Source: https://learn.microsoft.com/en-us/partner-center/announcements/2026-december#csp-program-guide-clarifications-take-effect-january-19-2027

Review the updated guide to prepare for the changes.

## AI pipeline trace

1. Discovery: read the What's New snapshot and selected the trigger update.
2. Snap/diff: compared the update against vault glossary concepts and learning paths.
3. Mediation: scored impact, recency, concept coverage, and glossary path support.
4. Report: prepared rationale, alternatives, and proposed products for Gate 1.

## Score and routing

| Factor | Points | Why |
|---|---|---|
| Impact | 2/3 | Source impact is medium. |
| Recency | 2/2 | The update is 0 days before the snapshot's latest update. |
| Concept coverage | 2/2 | Glossary concepts sharing a meaningful title word: 5. |
| Path support | 0/1 | No same-platform glossary path matched. |

**Total: 6/8 — recommend**

Selected “CSP Program Guide clarifications take effect January 19, 2027” (Azure, 2026-12-21). Its score is 6/8, routing it as recommend. 5 glossary concepts support it, and the learning path will be generated for this update rather than reused from existing LMS courses. Gate 1 must approve this report before any draft is generated.

## Writing plan (applied after Gate 1 approval)

- Content type: Action Required
- Persona: Partnerships & Alliances
- UX audience: Tracker
- Writing guide: `cloud-marketplace-news-universal-guide/contexts/writing-guide.md`
- UX outline: `cloud-marketplace-news-universal-guide/contexts/ux-outline.md`

## Related concepts

- **CSP Promotions — Azure** — A Microsoft Cloud Solution Provider program mechanism, announced October 2026, that gives CSP partners a new margin and growth lever through targeted promotions — distinct from the standard CSP wholesale discount structure. ([source](/glossary/csp-promotions-azure/))
- **Cloud Solution Provider (CSP) — Azure** — A Microsoft partner program that lets authorized partners resell Microsoft cloud services and ISV Marketplace solutions to end customers. ISVs can create margin-sharing private offers for CSP partners via Multiparty Private Offers. Starting August 1, 2026, CSP New Commerce trials become transactable for the first time — previously trial subscriptions weren't billable or trackable through this channel. ([source](/glossary/cloud-solution-provider-csp-azure/))
- **CSP Private Offer — Azure** — A bilateral ISV-to-CSP-partner pricing agreement on Microsoft Marketplace. The ISV sets a wholesale price for a Cloud Solution Provider (CSP) to resell to end customers; the CSP adds their own margin on top. Distinct from the standard CSP channel (list-price resell with no ISV-set wholesale price) and from Multiparty Private Offer (a tri-party ISV+partner+customer deal). Managed through a separate Private Offers tab in Partner Center and visible to authorized CSP partners in Partner Center Marketplace. ([source](/glossary/csp-private-offer-azure/))
- **Partner Revenue Measurement (PRM) — AWS** — An AWS Partner Network capability that measures and quantifies the revenue impact an ISV's product has on AWS service consumption — across both partner-managed and customer-managed accounts. Launched in January 2026. Partners implement PRM via resource tagging to demonstrate their AWS contribution, unlock APN funding benefits, and gain consumption insights. Minimum compliance requires three things: a public or limited AWS Marketplace listing, a primary AWS account linked to Partner Central, and at least one eligible resource tagged with the partner's product code — AWS Cost Explorer must also be enabled on any account where resources are tagged, since PRM uses it to track consumption. Compliance deadline is July 31, 2026 (May 31, 2026 for AI Competency holders); PRM becomes the required foundation for co-sell funding eligibility starting January 2027. Supported in all Commercial AWS Regions only — European Sovereign Cloud and US GovCloud / Amazon Dedicated Cloud are not supported, though GovCloud-only partners may be eligible for an exception via their AWS partner team. ([source](/glossary/partner-revenue-measurement-prm-aws/))
- **Microsoft Preferred Solutions Badge — Azure** — A Microsoft Marketplace badge granted automatically to offers that achieve Azure IP co-sell eligible status (itself earned via co-sell-ready status plus offer-type-specific criteria), rather than through a separate nomination or annual review. The badge promotes an offer's quality, performance, and fit for a customer's industry or solution area, and appears on the offer's listing page in Microsoft Marketplace — it can take up to 30 days to display after eligibility is achieved. Because the badge rides on Azure IP co-sell eligibility, badge-holding offers also count toward customers' Microsoft Azure Consumption Commitment (MACC). ([source](/glossary/microsoft-preferred-solutions-badge-azure/))

## Proposed draft products (generated only after Gate 1 approval)

- **Instructional material:** CSP Program Guide clarifications take effect January 19, 2027: what changed and what to know
  - Markdown lesson using writing guide + UX outline
- **Learning path:** Learning path — CSP Program Guide clarifications take effect January 19, 2027
  - Custom lesson sequence generated for this update; no existing LMS lessons reused
  - Terms: CSP Promotions — Azure, Cloud Solution Provider (CSP) — Azure, CSP Private Offer — Azure, Partner Revenue Measurement (PRM) — AWS, Microsoft Preferred Solutions Badge — Azure
  - Glossary sequence: —
- **Quiz:** Knowledge check — CSP Program Guide clarifications take effect January 19, 2027 — 5 questions

## Alternatives considered

| Score | Date | Platform | Title | Why not selected |
|---|---|---|---|---|
| 8 | 2026-12-15 | AWS | AWS Marketplace now supports seller tax management in AWS Partner Central | Higher score (8), but the human supplied this trigger. |
| 7 | 2026-12-21 | Azure | Help customers defend against ARTEX with the Perception trial, now open to customers with ME5 or ME7 | Higher score (7), but the human supplied this trigger. |
| 7 | 2026-12-18 | Azure | Create offers quickly with App Advisor | Higher score (7), but the human supplied this trigger. |
| 7 | 2026-12-18 | Azure | Introducing Azure Catalyst | Higher score (7), but the human supplied this trigger. |

## Human gate 1 — report review

Nothing has been drafted yet. Choose one:

- Approve: `./run.sh report approve 2026-12-27-csp-program-guide-clarifications-take-effect-jan`
- Reject: `./run.sh report reject 2026-12-27-csp-program-guide-clarifications-take-effect-jan --note "reason"`
