# Draft review report — 2026-12-27-aws-partner-central-now-supports-aws-marketplace

- Generated: 2026-12-27T01:07:37+00:00
- Status: awaiting Gate 2 (final products review)
- Apply order: writing guide → UX outline → sitegen Markdown parser check

## Guides applied

- Writing guide: `cloud-marketplace-news-universal-guide/contexts/writing-guide.md` (`19dfe28e7d38`)
- UX outline: `cloud-marketplace-news-universal-guide/contexts/ux-outline.md` (`b6e54ff62ded`)
- Content type: What's New · Persona: Finance & Deal Desk · Audience: Tracker

## Trigger

**AWS Partner Central now supports AWS Marketplace disbursement settings** — AWS · 2026-12-17 · https://aws.amazon.com/about-aws/whats-new/2026/12/partner-central-disbursement-settings/

## Draft samples

### Instructional material

- Title: AWS Partner Central now supports AWS Marketplace disbursement settings
- Lead: This update matters to Finance & Deal Desk teams working in AWS. AWS Marketplace sellers can now manage bank accounts and disbursement methods on the new Disbursements page in AWS Partner Central. Until now, sellers could manage these settings only in the AWS Marketplace Management Portal (AMMP).
- Objectives:
  - Describe what changed in the AWS update from 2026-12-17 in one or two sentences.
  - Identify 3 key concepts connected to the update: AWS Marketplace — AWS, AWS Marketplace Management Portal (AMMP) — AWS, AWS Partner Network (APN) — AWS.
  - Apply the update to a Finance & Deal Desk scenario by choosing the right concept and next step.
- Practice task: You are supporting a Finance & Deal Desk teammate on AWS. They forward the 2026-12-17 update and ask what changed and what your team should check first. Answer in your own words, then compare with “What changed for you” and confirm details in the source update.
- Markdown: `draft/instructional-material/index.md`

### Learning path

- Title: Learning path — AWS Partner Central now supports AWS Marketplace disbursement settings
- Format: custom lesson sequence for this update (6 steps, about 18 minutes; no reused LMS lessons)
- Terms: AWS Partner Central now supports AWS Marketplace disbursement settings, AWS Marketplace — AWS, AWS Marketplace Management Portal (AMMP) — AWS, AWS Partner Network (APN) — AWS, Partner Revenue Measurement (PRM) — AWS
- Glossary sequence: —
- Markdown: `draft/learning-path/index.md`

### Quiz

- Title: Knowledge check — AWS Partner Central now supports AWS Marketplace disbursement settings · 5 questions · types: ORDERING, SINGLE_CHOICE
- Sample question (SINGLE_CHOICE): A Finance & Deal Desk teammate asks what changed in the AWS update from 2026-12-17. Which summary matches the source update?
- Options: AWS Marketplace sellers can now manage bank accounts and disbursement methods on the new Disbursements page in AWS Partner Central., AWS Marketplace now supports configurable net payment terms on private offers, with options including Net 30, Net 45, Net 60, or Net 90., AWS Marketplace sellers can now choose how often they receive disbursements by setting a custom frequency of every 2 to 14 days., On November 20, AWS Marketplace launched the ability for sellers to manage tax settings, tax documents, and invoices in AWS Partner Central.
- Answer: AWS Marketplace sellers can now manage bank accounts and disbursement methods on the new Disbursements page in AWS Partner Central.
- Feedback: The source update says: “AWS Marketplace sellers can now manage bank accounts and disbursement methods on the new Disbursements page in AWS Partner Central. Until now, sellers could manage these settings only in the AWS Marketplace Management Portal (AMMP).”

## Alignment

- Learning objectives: 3
- Learning path: custom lesson sequence, 6 steps, about 18 minutes
- Learning path inputs: 5 terms · glossary path: none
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
| Learning path terms grounded in the update | manual |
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

- `content/updates/2026-12-27-aws-partner-central-now-supports-aws-marketplace/instructional-material/index.md`
- `content/updates/2026-12-27-aws-partner-central-now-supports-aws-marketplace/learning-path/index.md`
- `content/updates/2026-12-27-aws-partner-central-now-supports-aws-marketplace/quiz/index.md`

## Human gate 2 — draft review

- Approve: `./run.sh products approve 2026-12-27-aws-partner-central-now-supports-aws-marketplace`
- Reject: `./run.sh products reject 2026-12-27-aws-partner-central-now-supports-aws-marketplace --note "reason"`
