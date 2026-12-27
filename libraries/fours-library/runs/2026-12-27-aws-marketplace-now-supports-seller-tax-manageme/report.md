# Topic discovery report — 2026-12-27-aws-marketplace-now-supports-seller-tax-manageme

- Generated: 2026-12-27T01:07:35+00:00
- Status: awaiting Gate 1 (report review)

## Trigger update

**AWS Marketplace now supports seller tax management in AWS Partner Central**

- Platform: AWS
- Date: 2026-12-15
- Type: feature · Impact: high
- Source: https://aws.amazon.com/about-aws/whats-new/2026/11/marketplace-tax-mgmt-partner-central/

On November 20, AWS Marketplace launched the ability for sellers to manage tax settings, tax documents, and invoices in AWS Partner Central. These items have moved from the AWS Marketplace Management Portal to Settings > Tax and invoices.

## AI pipeline trace

1. Discovery: read the What's New snapshot and selected the trigger update.
2. Snap/diff: compared the update against vault glossary concepts and learning paths.
3. Mediation: scored impact, recency, concept coverage, and glossary path support.
4. Report: prepared rationale, alternatives, and proposed products for Gate 1.

## Score and routing

| Factor | Points | Why |
|---|---|---|
| Impact | 3/3 | Source impact is high. |
| Recency | 2/2 | The update is 6 days before the snapshot's latest update. |
| Concept coverage | 2/2 | Glossary concepts sharing a meaningful title word: 5. |
| Path support | 1/1 | A same-platform glossary path supports the custom learning path. |

**Total: 8/8 — recommend**

Selected “AWS Marketplace now supports seller tax management in AWS Partner Central” (AWS, 2026-12-15). Its score is 8/8, routing it as recommend. 5 glossary concepts support it, and the learning path will be generated for this update rather than reused from existing LMS courses. Gate 1 must approve this report before any draft is generated.

## Writing plan (applied after Gate 1 approval)

- Content type: What's New
- Persona: Finance & Deal Desk
- UX audience: Tracker
- Writing guide: `cloud-marketplace-news-universal-guide/contexts/writing-guide.md`
- UX outline: `cloud-marketplace-news-universal-guide/contexts/ux-outline.md`

## Related concepts

- **Tax Details Dashboard — AWS** — A self-service portal in AWS Partner Central that lets marketplace sellers view, search, filter, and download tax invoices. Covers two invoice types: listing fee invoices (AWS charges to sellers for listing fees) and customer invoices (tax invoices generated on behalf of sellers to buyers). Bulk downloads are supported, and programmatic access is available via the ListInvoiceSummaries and GetInvoicePDF APIs. Customer invoice downloads are currently available to India-based sellers only. ([source](/glossary/tax-details-dashboard-aws/))
- **Marketplace Tax Management — GCP** — Google Cloud Marketplace's Agency Transaction model for tax, defined in the Marketplace Vendor Agreement. Where both the vendor's and buyer's countries qualify as Agency Jurisdictions, Google collects applicable taxes from buyers and remits them to tax authorities on the vendor's behalf. Vendors are required to notify Google if they have independent tax collection obligations in any jurisdiction. Google may withhold taxes and provide withholding certificates where local law requires. ([source](/glossary/marketplace-tax-management-gcp/))
- **Marketplace Tax Management — Azure** — Microsoft's framework governing tax obligations on Azure Marketplace transactions. Countries and regions are split into three categories: Microsoft-managed (Microsoft calculates, collects, and remits transaction taxes on the publisher's behalf), publisher-managed (the publisher is solely responsible for tax compliance, collection, and remittance), and reseller jurisdictions (currently Brazil only, where Microsoft acts as the reseller and handles all transaction tax). Publishers must determine which model applies in each target market to maintain compliance. ([source](/glossary/marketplace-tax-management-azure/))
- **Seller of Record** — The legal entity responsible for a marketplace transaction — who invoices and collects from the buyer. In CPPOs and CSP/MPO transactions, the channel partner is the seller of record, not the ISV. ([source](/glossary/seller-of-record/))
- **AWS Brazil 2P Distribution Program — AWS** — A program letting non-Brazilian ISVs grant AWS Brazil distribution authorization — via AWS Partner Central or public APIs — to sell their SaaS licenses to Brazilian customers without the ISV needing a local Brazilian entity. AWS Brazil becomes the local seller of record: it creates private offers for Brazilian buyers, sets buyer-facing pricing, and auto-generates BRL invoices (the buyer sees a USD-priced private offer, invoiced in BRL at the invoice-date exchange rate) with tax included. The program automates distribution authorizations, seller disbursements, withholding tax calculation, invoicing, and seller reporting; ISVs track performance via the Seller Insights dashboard. ([source](/glossary/aws-brazil-2p-distribution-program-aws/))

## Proposed draft products (generated only after Gate 1 approval)

- **Instructional material:** AWS Marketplace now supports seller tax management in AWS Partner Central: what changed and what to know
  - Markdown lesson using writing guide + UX outline
- **Learning path:** Learning path — AWS Marketplace now supports seller tax management in AWS Partner Central
  - Custom lesson sequence generated for this update; no existing LMS lessons reused
  - Terms: Tax Details Dashboard — AWS, Marketplace Tax Management — GCP, Marketplace Tax Management — Azure, Seller of Record, AWS Brazil 2P Distribution Program — AWS
  - Glossary sequence: Marketplace Tax & Compliance
- **Quiz:** Knowledge check — AWS Marketplace now supports seller tax management in AWS Partner Central — 5 questions

## Alternatives considered

| Score | Date | Platform | Title | Why not selected |
|---|---|---|---|---|
| 7 | 2026-12-21 | Azure | Help customers defend against ARTEX with the Perception trial, now open to customers with ME5 or ME7 | Lower score (7 vs 8). |
| 7 | 2026-12-18 | Azure | Create offers quickly with App Advisor | Lower score (7 vs 8). |
| 7 | 2026-12-18 | Azure | Introducing Azure Catalyst | Lower score (7 vs 8). |
| 7 | 2026-12-18 | Azure | New resources to drive Copilot usage and adoption | Lower score (7 vs 8). |

## Human gate 1 — report review

Nothing has been drafted yet. Choose one:

- Approve: `./run.sh report approve 2026-12-27-aws-marketplace-now-supports-seller-tax-manageme`
- Reject: `./run.sh report reject 2026-12-27-aws-marketplace-now-supports-seller-tax-manageme --note "reason"`
