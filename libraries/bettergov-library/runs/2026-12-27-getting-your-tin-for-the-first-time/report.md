# Topic discovery report — 2026-12-27-getting-your-tin-for-the-first-time

- Generated: 2026-12-27T01:16:31+00:00
- Status: awaiting Gate 1 (report review)

## Trigger guide

**Getting your TIN for the first time**

- Category: Taxes
- Agency: BIR
- Reviewed: 2026-10-09
- Source: https://bettergov.ph/guides/tin

Choose the right registration route for employment, self-employment, mixed income, or a one-time transaction.

## AI pipeline trace

1. Discovery: read the bettergov.ph guides snapshot and selected the trigger guide.
2. Snap/diff: compared the guide against bettergov.ph services, offices, and agency records.
3. Mediation: scored guide depth, step coverage, service coverage, and freshness.
4. Report: prepared rationale, alternatives, and proposed products for Gate 1.

## Score and routing

| Factor | Points | Why |
|---|---|---|
| Guide depth | 3/3 | Guide is 5 minutes to read. |
| Step coverage | 2/2 | Guide lists 16 steps across its routes. |
| Service coverage | 2/2 | 4 related services or agencies support the path. |
| Freshness | 1/1 | Guide last reviewed 2026-10-09. |

**Total: 8/8 — recommend**

Selected “Getting your TIN for the first time” (Taxes, bettergov.ph). Its score is 8/8, routing it as recommend. 4 related services or agencies support a custom learning path for this topic. Gate 1 must approve this report before any draft is generated.

## Writing plan (applied after Gate 1 approval)

- Content type: How-to guide
- Persona: Taxpayer or business owner
- UX audience: Public
- Writing guide: `km-ai-pipeline-proj/poc-2/style/writing-guide.md`
- UX outline: `km-ai-pipeline-proj/poc-2/style/ux-outline.md`

## Related services and agencies

- **Register for A Taxpayer Identification Number (TIN)** — Register for A Taxpayer Identification Number (TIN) is a Tax service under Register listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://orus.bir.gov.ph/))
- **File Tax Returns and Pay Taxes Online** — File Tax Returns and Pay Taxes Online is a Tax service under Register listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://efps.bir.gov.ph/))
- **Apply for BIR Tax Clearance Certificate** — Apply for BIR Tax Clearance Certificate is a Tax service under Certificates listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://tcsfo.bir.gov.ph/))
- **Bureau of Internal Revenue** — Government agency: Bureau of Internal Revenue. Address: BIR National Office Building, BIR Road Diliman, Quezon City. Website: www.bir.gov.ph. Email: commissioner@bir.gov.ph. Contact: 8922-3293; 8981-7121; 8981-7124. Parent department: DEPARTMENT OF FINANCE. ([source](https://www.bir.gov.ph))

## Proposed draft products (generated only after Gate 1 approval)

- **Instructional material:** Getting your TIN for the first time: what the guide covers
  - Markdown lesson using writing guide + UX outline
- **Learning path:** Learning path — Getting your TIN for the first time
  - Custom lesson sequence generated for this topic; no reused LMS lessons
  - Terms: Register for A Taxpayer Identification Number (TIN), File Tax Returns and Pay Taxes Online, Apply for BIR Tax Clearance Certificate, Bureau of Internal Revenue
- **Quiz:** Knowledge check — Getting your TIN for the first time — 5 questions

## Alternatives considered

| Score | Reviewed | Category | Title | Why not selected |
|---|---|---|---|---|
| 8 | 2026-10-09 | Travel & ID | Getting a Philippine passport | Tied on score; lost the date/id tie-break. |
| 8 | 2026-10-09 | Property | Transferring a land title | Tied on score; lost the date/id tie-break. |
| 7 | 2026-10-09 | Taxes | Filing your Annual ITR (BIR Form 1700) | Lower score (7 vs 8). |
| 7 | 2026-10-09 | Civil Registry | Getting married in the Philippines | Lower score (7 vs 8). |

## Human gate 1 — report review

- Approve: `./run.sh report approve 2026-12-27-getting-your-tin-for-the-first-time`
- Reject: `./run.sh report reject 2026-12-27-getting-your-tin-for-the-first-time --note "reason"`
