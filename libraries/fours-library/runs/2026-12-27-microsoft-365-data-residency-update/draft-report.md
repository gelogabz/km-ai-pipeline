# Draft review report — 2026-12-27-microsoft-365-data-residency-update

- Generated: 2026-12-27T01:07:39+00:00
- Status: awaiting Gate 2 (final products review)
- Apply order: writing guide → UX outline → sitegen Markdown parser check

## Guides applied

- Writing guide: `cloud-marketplace-news-universal-guide/contexts/writing-guide.md` (`19dfe28e7d38`)
- UX outline: `cloud-marketplace-news-universal-guide/contexts/ux-outline.md` (`b6e54ff62ded`)
- Content type: Policy Update · Persona: Sales Operations & Biz Tech · Audience: Tracker

## Trigger

**Microsoft 365 data residency update** — Azure · 2026-12-08 · https://learn.microsoft.com/en-us/partner-center/announcements/2026-december#microsoft-365-data-residency-update

## Draft samples

### Instructional material

- Title: Microsoft 365 data residency update
- Lead: This update matters to Sales Operations & Biz Tech teams working in Azure. Eligible customers in India, Japan, Canada, the UK, and five European countries (Education only) can choose where data is stored.
- Objectives:
  - Describe what changed in the Azure update from 2026-12-08 in one or two sentences.
  - Identify 3 key concepts connected to the update: Microsoft Marketplace — Azure, Partner Center — Azure, Partner Center Agent — Azure.
  - Apply the update to a Sales Operations & Biz Tech scenario by choosing the right concept and next step.
- Practice task: You are supporting a Sales Operations & Biz Tech teammate on Azure. They forward the 2026-12-08 update and ask what changed and what your team should check first. Answer in your own words, then compare with “What changed for you” and confirm details in the source update.
- Markdown: `draft/instructional-material/index.md`

### Learning path

- Title: Learning path — Microsoft 365 data residency update
- Format: custom lesson sequence for this update (6 steps, about 18 minutes; no reused LMS lessons)
- Terms: Microsoft 365 data residency update, Microsoft Marketplace — Azure, Partner Center — Azure, Partner Center Agent — Azure, Plan — Azure
- Glossary sequence: —
- Markdown: `draft/learning-path/index.md`

### Quiz

- Title: Knowledge check — Microsoft 365 data residency update · 5 questions · types: ORDERING, SINGLE_CHOICE
- Sample question (SINGLE_CHOICE): A Sales Operations & Biz Tech teammate asks what changed in the Azure update from 2026-12-08. Which summary matches the source update?
- Options: To support evolving global tax compliance requirements, Microsoft is enhancing the way Tax IDs are collected, validated, and stored, thus improving accuracy, and regulatory alignment across all countries/regions., AWS Marketplace sellers can now choose how often they receive disbursements by setting a custom frequency of every 2 to 14 days., Eligible customers in India, Japan, Canada, the UK, and five European countries (Education only) can choose where data is stored., Cloud GTM Marketplace Listing Without Public Pricing: Who Allows It?
- Answer: Eligible customers in India, Japan, Canada, the UK, and five European countries (Education only) can choose where data is stored.
- Feedback: The source update says: “Eligible customers in India, Japan, Canada, the UK, and five European countries (Education only) can choose where data is stored.”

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

- `content/updates/2026-12-27-microsoft-365-data-residency-update/instructional-material/index.md`
- `content/updates/2026-12-27-microsoft-365-data-residency-update/learning-path/index.md`
- `content/updates/2026-12-27-microsoft-365-data-residency-update/quiz/index.md`

## Human gate 2 — draft review

- Approve: `./run.sh products approve 2026-12-27-microsoft-365-data-residency-update`
- Reject: `./run.sh products reject 2026-12-27-microsoft-365-data-residency-update --note "reason"`
