# Draft review report — 2026-12-27-aws-marketplace-now-supports-seller-tax-manageme

- Generated: 2026-12-27T01:07:35+00:00
- Status: awaiting Gate 2 (final products review)
- Apply order: writing guide → UX outline → sitegen Markdown parser check

## Guides applied

- Writing guide: `cloud-marketplace-news-universal-guide/contexts/writing-guide.md` (`19dfe28e7d38`)
- UX outline: `cloud-marketplace-news-universal-guide/contexts/ux-outline.md` (`b6e54ff62ded`)
- Content type: What's New · Persona: Finance & Deal Desk · Audience: Tracker

## Trigger

**AWS Marketplace now supports seller tax management in AWS Partner Central** — AWS · 2026-12-15 · https://aws.amazon.com/about-aws/whats-new/2026/11/marketplace-tax-mgmt-partner-central/

## Draft samples

### Instructional material

- Title: AWS Marketplace now supports seller tax management in AWS Partner Central
- Lead: This update matters to Finance & Deal Desk teams working in AWS. On November 20, AWS Marketplace launched the ability for sellers to manage tax settings, tax documents, and invoices in AWS Partner Central. These items have moved from the AWS Marketplace Management Portal to Settings > Tax and invoices.
- Objectives:
  - Describe what changed in the AWS update from 2026-12-15 in one or two sentences.
  - Identify 3 key concepts connected to the update: Tax Details Dashboard — AWS, Marketplace Tax Management — GCP, Marketplace Tax Management — Azure.
  - Apply the update to a Finance & Deal Desk scenario by choosing the right concept and next step.
- Practice task: You are supporting a Finance & Deal Desk teammate on AWS. They forward the 2026-12-15 update and ask what changed and what your team should check first. Answer in your own words, then compare with “What changed for you” and confirm details in the source update.
- Markdown: `draft/instructional-material/index.md`

### Learning path

- Title: Learning path — AWS Marketplace now supports seller tax management in AWS Partner Central
- Format: custom lesson sequence for this update (6 steps, about 18 minutes; no reused LMS lessons)
- Terms: AWS Marketplace now supports seller tax management in AWS Partner Central, Tax Details Dashboard — AWS, Marketplace Tax Management — GCP, Marketplace Tax Management — Azure, Seller of Record
- Glossary sequence: Marketplace Tax & Compliance
- Markdown: `draft/learning-path/index.md`

### Quiz

- Title: Knowledge check — AWS Marketplace now supports seller tax management in AWS Partner Central · 5 questions · types: ORDERING, SINGLE_CHOICE
- Sample question (SINGLE_CHOICE): A Finance & Deal Desk teammate asks what changed in the AWS update from 2026-12-15. Which summary matches the source update?
- Options: Billing & Metering Seller of Record: Why It Changes Your Books On a marketplace, somebody else invoices your customer and collects the cash., AWS Marketplace now collects Colombian value added tax (IVA) on professional services purchases between buyers and sellers in Colombia., AWS Marketplace sellers can now manage bank accounts and disbursement methods on the new Disbursements page in AWS Partner Central., On November 20, AWS Marketplace launched the ability for sellers to manage tax settings, tax documents, and invoices in AWS Partner Central.
- Answer: On November 20, AWS Marketplace launched the ability for sellers to manage tax settings, tax documents, and invoices in AWS Partner Central.
- Feedback: The source update says: “On November 20, AWS Marketplace launched the ability for sellers to manage tax settings, tax documents, and invoices in AWS Partner Central. These items have moved from the AWS Marketplace Management Portal to Settings > Tax and invoices.”

## Alignment

- Learning objectives: 3
- Learning path: custom lesson sequence, 6 steps, about 18 minutes
- Learning path inputs: 5 terms · glossary path: Marketplace Tax & Compliance
- Quiz: 5 questions traced to objectives and learning-path terms (ORDERING, SINGLE_CHOICE)
- Evaluation: L1=Informal reaction check after reading; no gate. L2=5 questions knowledge check with explanatory feedback. L3=Optional 30-day follow-up: ask the learner what changed in their workflow.
- AI bot: Published instructional material, learning path, and quiz sections will be appended to data/published-vault.jsonl for retrieval.

## Review checklist

| Check | Result |
|---|---|
| Source URL and date present | pass |
| Persona and audience set | pass |
| UX card metadata present (domain, type, status, timestamp, relevancy) | pass |
| Learning objectives visible and measurable | pass |
| Persona-specific action included | pass |
| Practice or transfer task included | pass |
| Learning path terms grounded in the update | pass |
| Learning path is generated per update, not reused from existing LMS lessons | pass |
| Learning path includes objectives, practice, and step checks | pass |
| Glossary links point to local glossary pages | pass |
| Quiz mixes question types | pass |
| Quiz includes explanatory feedback | pass |
| Evaluation plan covers L1/L2 and L3 where required | pass |
| Headline names the topic | pass |
| Reader-first lead verified by editor | manual |
| Every acronym/term explained on first use | manual |
| No hype words | pass |
| Quiz questions trace to objectives and learning path | pass |
| Markdown renders through static-site-gen parser | pass |

## Final Markdown files after Gate 2 approval

- `content/updates/2026-12-27-aws-marketplace-now-supports-seller-tax-manageme/instructional-material/index.md`
- `content/updates/2026-12-27-aws-marketplace-now-supports-seller-tax-manageme/learning-path/index.md`
- `content/updates/2026-12-27-aws-marketplace-now-supports-seller-tax-manageme/quiz/index.md`

## Human gate 2 — draft review

- Approve: `./run.sh products approve 2026-12-27-aws-marketplace-now-supports-seller-tax-manageme`
- Reject: `./run.sh products reject 2026-12-27-aws-marketplace-now-supports-seller-tax-manageme --note "reason"`
