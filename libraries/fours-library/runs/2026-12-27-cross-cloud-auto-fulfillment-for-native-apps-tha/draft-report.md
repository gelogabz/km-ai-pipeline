# Draft review report — 2026-12-27-cross-cloud-auto-fulfillment-for-native-apps-tha

- Generated: 2026-12-27T01:07:38+00:00
- Status: awaiting Gate 2 (final products review)
- Apply order: writing guide → UX outline → sitegen Markdown parser check

## Guides applied

- Writing guide: `cloud-marketplace-news-universal-guide/contexts/writing-guide.md` (`19dfe28e7d38`)
- UX outline: `cloud-marketplace-news-universal-guide/contexts/ux-outline.md` (`b6e54ff62ded`)
- Content type: What's New · Persona: Sales Operations & Biz Tech · Audience: Tracker

## Trigger

**Cross-Cloud Auto-Fulfillment for Native Apps that share Iceberg tables** — Snowflake · 2026-11-17 · https://docs.snowflake.com/en/release-notes/2026/other/2026-11-17-native-apps-iceberg-laf

## Draft samples

### Instructional material

- Title: Cross-Cloud Auto-Fulfillment for Native Apps that share Iceberg tables
- Lead: This update matters to Sales Operations & Biz Tech teams working in Snowflake. Providers can enable Cross-Cloud Auto-Fulfillment for a Snowflake Native App listing that shares Apache Iceberg™ tables when every Iceberg table the app exposes can be auto-fulfilled, including tables reached through the REFERENCE_USAGE privilege.
- Objectives:
  - Describe what changed in the Snowflake update from 2026-11-17 in one or two sentences.
  - Identify 3 key concepts connected to the update: Cortex Agents and MCP Servers — Snowflake, Limited Trial Listing — Snowflake, Snowflake Marketplace — Snowflake.
  - Apply the update to a Sales Operations & Biz Tech scenario by choosing the right concept and next step.
- Practice task: You are supporting a Sales Operations & Biz Tech teammate on Snowflake. They forward the 2026-11-17 update and ask what changed and what your team should check first. Answer in your own words, then compare with “What changed for you” and confirm details in the source update.
- Markdown: `draft/instructional-material/index.md`

### Learning path

- Title: Learning path — Cross-Cloud Auto-Fulfillment for Native Apps that share Iceberg tables
- Format: custom lesson sequence for this update (6 steps, about 18 minutes; no reused LMS lessons)
- Terms: Cross-Cloud Auto-Fulfillment for Native Apps that share Iceberg tables, Cortex Agents and MCP Servers — Snowflake, Limited Trial Listing — Snowflake, Snowflake Marketplace — Snowflake, Marketplace Capacity Drawdown (MCD) — Snowflake
- Glossary sequence: —
- Markdown: `draft/learning-path/index.md`

### Quiz

- Title: Knowledge check — Cross-Cloud Auto-Fulfillment for Native Apps that share Iceberg tables · 5 questions · types: ORDERING, SINGLE_CHOICE
- Sample question (SINGLE_CHOICE): A Sales Operations & Biz Tech teammate asks what changed in the Snowflake update from 2026-11-17. Which summary matches the source update?
- Options: Providers can enable Cross-Cloud Auto-Fulfillment for a Snowflake Native App listing that shares Apache Iceberg™ tables when every Iceberg table the app exposes can be auto-fulfilled, including tables reached through the REFERENCE_USAGE…, Today, AWS announces that AWS partners who operate multiple legal entities can publish a product listing once in their primary account and enable their local subsidiaries to sell it through direct private offers — eliminating the need to…, Apache Iceberg is now a standard open table format for AWS lakehouses, and because that data feeds AI pipelines and financial reporting, it needs stronger protection., Amazon S3, including S3 Tables and S3 Vectors, is now available on the Vercel Marketplace and v0 by Vercel.
- Answer: Providers can enable Cross-Cloud Auto-Fulfillment for a Snowflake Native App listing that shares Apache Iceberg™ tables when every Iceberg table the app exposes can be auto-fulfilled, including tables reached through the REFERENCE_USAGE…
- Feedback: The source update says: “Providers can enable Cross-Cloud Auto-Fulfillment for a Snowflake Native App listing that shares Apache Iceberg™ tables when every Iceberg table the app exposes can be auto-fulfilled, including tables reached through the REFERENCE_USAGE privilege.”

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

- `content/updates/2026-12-27-cross-cloud-auto-fulfillment-for-native-apps-tha/instructional-material/index.md`
- `content/updates/2026-12-27-cross-cloud-auto-fulfillment-for-native-apps-tha/learning-path/index.md`
- `content/updates/2026-12-27-cross-cloud-auto-fulfillment-for-native-apps-tha/quiz/index.md`

## Human gate 2 — draft review

- Approve: `./run.sh products approve 2026-12-27-cross-cloud-auto-fulfillment-for-native-apps-tha`
- Reject: `./run.sh products reject 2026-12-27-cross-cloud-auto-fulfillment-for-native-apps-tha --note "reason"`
