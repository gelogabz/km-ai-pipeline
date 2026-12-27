# Instructional Design Audit — 10 Published Runs

- Date: 2026-12-27
- Method: Master Instructional Design (Audit Mode, 9-dimension framework; performance, inclusive, and emotional design lenses)
- Scope: 10 published runs in `content/updates/` — 10 instructional materials, 10 learning paths, 10 quizzes (30 files)
- Source generator: `pipeline/flow.py` → `build_draft()`

## Verdict

The runs are well-sourced update briefs, not yet instructional designs. Every run shares the same strengths and the same gaps because the generator uses one extractive template. Fix the generator and regenerate; editing 30 Markdown files individually would hide the real problem.

## Strengths

- Every run cites its source update with a URL and date, and links every glossary concept back to its reference.
- Each run ships the same three-artifact structure and a manifest with paths, guide hashes, alignment data, and quiz answers.
- Quiz questions are traceable to learning-path terms in the manifest; answers stay separate from the learner-facing quiz.
- The site reading layout is accessible and consistent across all 30 pages.
- The tax-management and CSP-offers runs have the closest learning-path alignment; most terms genuinely support the update.

## Audit by design dimension

| Dimension | Verdict | Evidence and impact |
|---|---|---|
| A. Alignment | Gap | None of the 10 learner-facing materials states a learning objective or performance outcome. The generator does not produce objectives and the Gate 2 report does not check for them. All 50 quiz items test definition recognition, so there is no objective-to-assessment chain. Content type is also assigned by a keyword heuristic: `create-offers-quickly-with-app-advisor` is labeled **Action Required** although the source describes an optional drafting capability with no deadline or consequence. `csp-program-guide-clarifications-take-effect-jan` has a real deadline (January 19, 2027) but is labeled **Policy Update** and never states what breaks if the reader does nothing. |
| B. Learner-centeredness | Gap | Personas are assigned in metadata but never used in the body. The tax run is labeled **Finance & Deal Desk** yet never says what a finance reader should do differently. Every run is labeled **Tracker**; prior knowledge is not assessed, and the text assumes marketplace fluency. "What changed for you" opens with the vendor announcement ("On November 20, AWS Marketplace launched…") instead of the reader's change. |
| C. Cognitive load | Gap | Key concepts are five dense glossary definitions in one unbroken list; materials run 401–828 words (average about 606). The Private Offer definition alone is roughly 150 words. No essential/optional split, no short plain summary before the definition, and every research path is forced to seven terms regardless of the update's actual scope. |
| D. Practice and transfer | Fail | 0 of 10 materials contain a practice task, real scenario, worked example, or role-specific next action. All ten "What to do next" lists are the same three generic steps (read source, review concepts, walk path/take quiz). Nothing helps a learner apply the update on the job or helps a manager follow up. |
| E. Feedback and assessment | Fail | All 50 questions use the same stem, "Which concept matches this description?", and the same four-option recognition format. There are no application, ordering, or decision items. Published quizzes show no answers or explanations; the answer key sits only in `draft/manifest.json`, so a learner gets no feedback on the site. Distractors are often implausible or unfair: for `Tax Details Dashboard — AWS` the options include `Combined Pricing — GCP`, `Collectable Amount`, and `Cloud Committed Spend (CCS)`; for `Seller of Record` one option is `Dragon Copilot Physician Apps and Agents — Azure`. No L1/L2 evaluation plan exists; higher-stakes runs have no L3 follow-up. |
| F. Engagement and motivation | Partial | Content is accurate and calm, which fits a Tracker audience. But there is no scenario, consequence, or stakes. Most "why this matters" lines describe the source score ("high-impact feature update") instead of the reader's problem. |
| G. Visual design and accessibility | Adequate | The built site passes the earlier UI pass: 18px serif body, 68ch measure, semantic headings, visible focus, 44px chat controls, print styles. The main issue is content formatting: long definitions sit inside single bullets with references appended at the end. No media or alt-text issues. |
| H. Inclusive design | Gap | Jargon is not defined on first use despite the writing guide's rule. The tax run uses `CPPOs`, `CSP/MPO`, `ISV`, `MDF/MAP`, `AMMP` without expansion in the body. The definitions assume a reader already knows marketplace mechanics. No stereotype or cultural-bias findings; the issue is prior-knowledge access. |
| I. Emotional design | Partial | The low-stakes quiz avoids shame-based grading, which is good. But there is no inviting opening, no confidence-building sequence, and a quiz with no feedback can feel like a test rather than practice. |

## Run-by-run notes

| Run | Content type | Path fit | Main concern |
|---|---|---|---|
| Microsoft 365 data residency update | Policy Update | Weak | Path has no data-residency concept; it uses Microsoft Marketplace, Dynamics 365 Integration, Preferred Solutions Badge, Plan, Private Plan. Eligibility conditions (India, Japan, Canada, UK, five EU education-only countries) are listed only as a source summary. |
| Cross-Cloud Auto-Fulfillment / Iceberg | What's New | Weak | Path is generic Snowflake: Cortex Agents, Limited Trial, MCD, Marketplace, BigQuery, CCS, EDP. Iceberg and auto-fulfillment are absent. |
| GCP reseller private offer plans | What's New | Partial | First terms fit; ends with PRM — Fours and Integration Partner. Title starts with raw feed label `Feature You are…`. |
| Insulin MCP Tool Annotations | What's New | Weak | No `readOnlyHint` or annotation concept; path is an MCP platform inventory that ends with Suger and Organization. |
| PRM 2026 Year in Review | What's New | Partial | Terms fit PRM, but a year-in-review needs synthesis and outcomes, not just seven glossary definitions. Title runs long because it includes the blog summary. |
| AWS disbursement settings | What's New | Partial | AMMP, Agreements API, and Payee Central fit; remaining AWS Marketplace, APN, and PRM steps drift. |
| Create offers with App Advisor | Action Required (wrong) | Weak | Optional capability with no deadline or consequence. Path has no App Advisor concept; it drifts into Product Ingestion API, Test Purchase, and Snowflake Listing Access History. |
| CSP Program Guide clarifications | Policy Update | Weak | Azure CSP update's path pulls AWS SPP, AWS Marketplace, AMMP, APN, and PRM. Source summary is thin ("Review the updated guide") so the lesson has almost no concrete change to teach. |
| Grow AI activation / CSP offers | What's New | Partial | Mostly Azure/CSP terms; still no persona-specific action or practice. |
| AWS seller tax management | What's New | Good (relative) | Path mostly fits tax and billing; still has no objectives, practice, or feedback, and includes GCP/Azure tax plus Invoice and Marketplace Fee. |

## Concrete rewrites

### 1. Add visible learning objectives (AWS tax run)

Current published material: no objectives section.

Proposed objectives:

- Locate the tax settings, tax documents, and invoice pages that moved from the AWS Marketplace Management Portal to AWS Partner Central.
- Explain who is the seller of record in a CPPO and why that matters for tax collection.
- Given a seller scenario, decide where to download listing-fee and customer tax invoices, including the current India-only limit for customer invoice downloads.

### 2. Replace a definition-recall quiz item with a scenario item (AWS tax run)

Current Q1:

> Which concept matches this description?
> "A self-service portal in AWS Partner Central that lets marketplace sellers view, search, filter, and download tax invoices…"

Options: Combined Pricing — GCP; Collectable Amount; Cloud Committed Spend (CCS); Tax Details Dashboard — AWS.

Proposed replacement:

> A Finance & Deal Desk analyst at an AWS Marketplace seller needs to download a listing-fee invoice and a customer tax invoice. Where should they go now?
>
> a) AWS Marketplace Management Portal → Billing
> b) AWS Partner Central → Settings > Tax and invoices
> c) Amazon Payee Central → Payment registration
> d) AWS Support → Billing case

Correct: **b**. Feedback: "The update moved tax settings, tax documents, and invoices from the AWS Marketplace Management Portal to AWS Partner Central. The Tax Details Dashboard covers both invoice types; customer invoice downloads are currently limited to India-based sellers."

The distractors are now plausible workflows rather than unrelated glossary terms, and the feedback explains the correct answer.

### 3. Make persona framing operational (AWS tax run)

Current: `Persona: Finance & Deal Desk` in the metadata line only.

Add after "What changed":

- Finance & Deal Desk: check which month-end close steps and bookmarks still point to AWS Marketplace Management Portal → Billing, and confirm whether any seller entity uses the India-only customer invoice download path.

### 4. Build a topic-specific learning path (data residency run)

Current path: Microsoft Marketplace → Dynamics 365 Integration → Preferred Solutions Badge → Partner Center → Partner Center Agent → Plan → Private Plan.

Proposed path:

1. What data residency means for Microsoft 365 data — generate this concept from the source update; it does not exist in the glossary.
2. Which customers are eligible — India, Japan, Canada, UK, and five EU countries (Education only).
3. What the eligible customer can choose — where data is stored.
4. Where to verify the change — Microsoft Partner Center announcement.
5. Existing LMS lesson only if it actually covers data residency or Microsoft Marketplace setup.

## Prioritized action list

1. **Add objectives and an assessment map to the generator.** Produce 2–4 measurable objectives for every material, show them on the page, and require each quiz item to name the objective it measures. Add this to the Gate 2 checklist.
2. **Replace the quiz generator.** Mix scenario/application items with a small number of definition checks; generate plausible role-relevant distractors; include immediate explanatory feedback; show answers/feedback on the site after submission.
3. **Fix routing rules and path selection.** Separate Action Required (must have deadline, consequence, and action) from What's New and Policy Update. Require path terms to be grounded in the trigger update, cap at 5–6 terms, prevent cross-provider drift, and generate a temporary concept from the source when the glossary lacks one (App Advisor, readOnlyHint, data residency, Iceberg auto-fulfillment).
4. **Make persona real.** Use persona and audience to write one role-specific consequence and one next action. Reframe the opening sentence from vendor announcement to reader change.
5. **Add practice, transfer, and evaluation.** Every material needs one short scenario or decision prompt. Define at least L1/L2 measures; add an L3 follow-up for Action Required and high-impact updates.
6. **Reduce load and jargon.** Show 3 essential concepts in plain language, move full glossary definitions behind links, and expand every acronym on first use.
7. **Regenerate the 10 runs.** Do this after steps 1–6, then re-audit a sample (tax, data residency, App Advisor) before calling the template fixed.

## What is still needed from you

- Confirm whether the main learner outcome is awareness, decision-making, or on-the-job task performance for each content type.
- Confirm the minimum reading level and whether learners are internal Suger staff, external sellers, or both.
- Decide whether quiz feedback lives on the static site or only in the LMS.

Most important design risk: the current pipeline produces confident, well-sourced summaries that look like training but contain no objective, no practice, and no feedback — so they cannot show whether anyone learned anything.
