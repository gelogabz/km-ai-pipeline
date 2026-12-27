# Topic discovery report — 2026-12-27-aws-partner-central-now-supports-aws-marketplace

- Generated: 2026-12-27T01:07:36+00:00
- Status: awaiting Gate 1 (report review)

## Trigger update

**AWS Partner Central now supports AWS Marketplace disbursement settings**

- Platform: AWS
- Date: 2026-12-17
- Type: release · Impact: medium
- Source: https://aws.amazon.com/about-aws/whats-new/2026/12/partner-central-disbursement-settings/

AWS Marketplace sellers can now manage bank accounts and disbursement methods on the new Disbursements page in AWS Partner Central. Until now, sellers could manage these settings only in the AWS Marketplace Management Portal (AMMP).

## AI pipeline trace

1. Discovery: read the What's New snapshot and selected the trigger update.
2. Snap/diff: compared the update against vault glossary concepts and learning paths.
3. Mediation: scored impact, recency, concept coverage, and glossary path support.
4. Report: prepared rationale, alternatives, and proposed products for Gate 1.

## Score and routing

| Factor | Points | Why |
|---|---|---|
| Impact | 2/3 | Source impact is medium. |
| Recency | 2/2 | The update is 4 days before the snapshot's latest update. |
| Concept coverage | 2/2 | Glossary concepts sharing a meaningful title word: 5. |
| Path support | 0/1 | No same-platform glossary path matched. |

**Total: 6/8 — recommend**

Selected “AWS Partner Central now supports AWS Marketplace disbursement settings” (AWS, 2026-12-17). Its score is 6/8, routing it as recommend. 5 glossary concepts support it, and the learning path will be generated for this update rather than reused from existing LMS courses. Gate 1 must approve this report before any draft is generated.

## Writing plan (applied after Gate 1 approval)

- Content type: What's New
- Persona: Finance & Deal Desk
- UX audience: Tracker
- Writing guide: `cloud-marketplace-news-universal-guide/contexts/writing-guide.md`
- UX outline: `cloud-marketplace-news-universal-guide/contexts/ux-outline.md`

## Related concepts

- **ISV Workload Migration Program (WMP) — AWS** — An AWS program providing promotional credits and go-to-market support to ISVs that help migrate customer workloads from on-premises to a SaaS model on AWS. As of 2026, WMP now offers direct credit disbursement to end customers for eligible migrations. Requires: Foundational Technical Review completion, Validated stage status, a SaaS solution on AWS, and a qualified migration use case. ([source](/glossary/isv-workload-migration-program-wmp-aws/))
- **Subsidiary Account Connection — AWS** — An AWS Partner Central feature allowing partners with multiple AWS Marketplace accounts to link them all under a single primary account. Required for partners managing multiple marketplace storefronts who want unified PRM tracking and APN program management. Connected accounts can now share qualifications — specializations, certifications, and program enrollments — across the group, with a consolidated public profile and scorecard, and tier recalculation based on combined metrics. ([source](/glossary/subsidiary-account-connection-aws/))
- **AWS Marketplace Management Portal (AMMP) — AWS** — The web-based portal where AWS Marketplace sellers create and manage listings, private offers, agreements, and reports. Also known as Seller Central for marketplace. Accessible at aws.amazon.com/marketplace/management . ([source](/glossary/aws-marketplace-management-portal-ammp-aws/))
- **AWS Marketplace Agreements API — AWS** — A programmatic API for querying and managing the full lifecycle of AWS Marketplace purchase agreements, available to both buyers and sellers. Launched May 2026, key operations include SearchAgreements, DescribeAgreement, GetAgreementTerms, GetAgreementEntitlements, ListAgreementCharges, UpdatePurchaseOrders, and SendAgreementPaymentRequest. Before this API, agreement status, terms, entitlements, and payment history could only be accessed through the AWS Marketplace Management Portal UI; the API makes these operations auditable and automatable at scale, enabling integration with procurement systems, ERP tools, and billing pipelines. ([source](/glossary/aws-marketplace-agreements-api-aws/))
- **Concurrent Agreements — AWS** — An AWS Marketplace capability (required for all new SaaS products from June 1, 2026) that allows a single AWS account to hold multiple active agreements for the same product simultaneously. Before this feature, a buyer could only have one active agreement per product per account. Sellers must migrate from Amazon SNS to Amazon EventBridge for subscription notifications before concurrent agreements support is activated, and must update their SaaS integration to use LicenseArn as the primary key (replacing CustomerIdentifier) in ResolveCustomer, GetEntitlements, and BatchMeterUsage API calls. Each concurrent agreement carries a unique LicenseArn, which is now the authoritative identifier for routing metering records and provisioning decisions. Event routing follows the Manufacturer/Proposer role model: License Deprovisioned events go to the Manufacturer account, while Agreement Cancellation events go to the Proposer. ([source](/glossary/concurrent-agreements-aws/))

## Proposed draft products (generated only after Gate 1 approval)

- **Instructional material:** AWS Partner Central now supports AWS Marketplace disbursement settings: what changed and what to know
  - Markdown lesson using writing guide + UX outline
- **Learning path:** Learning path — AWS Partner Central now supports AWS Marketplace disbursement settings
  - Custom lesson sequence generated for this update; no existing LMS lessons reused
  - Terms: ISV Workload Migration Program (WMP) — AWS, Subsidiary Account Connection — AWS, AWS Marketplace Management Portal (AMMP) — AWS, AWS Marketplace Agreements API — AWS, Concurrent Agreements — AWS
  - Glossary sequence: —
- **Quiz:** Knowledge check — AWS Partner Central now supports AWS Marketplace disbursement settings — 5 questions

## Alternatives considered

| Score | Date | Platform | Title | Why not selected |
|---|---|---|---|---|
| 8 | 2026-12-15 | AWS | AWS Marketplace now supports seller tax management in AWS Partner Central | Higher score (8), but the human supplied this trigger. |
| 7 | 2026-12-21 | Azure | Help customers defend against ARTEX with the Perception trial, now open to customers with ME5 or ME7 | Higher score (7), but the human supplied this trigger. |
| 7 | 2026-12-18 | Azure | Create offers quickly with App Advisor | Higher score (7), but the human supplied this trigger. |
| 7 | 2026-12-18 | Azure | Introducing Azure Catalyst | Higher score (7), but the human supplied this trigger. |

## Human gate 1 — report review

Nothing has been drafted yet. Choose one:

- Approve: `./run.sh report approve 2026-12-27-aws-partner-central-now-supports-aws-marketplace`
- Reject: `./run.sh report reject 2026-12-27-aws-partner-central-now-supports-aws-marketplace --note "reason"`
