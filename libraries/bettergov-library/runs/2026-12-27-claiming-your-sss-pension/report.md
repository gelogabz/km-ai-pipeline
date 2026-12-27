# Topic discovery report — 2026-12-27-claiming-your-sss-pension

- Generated: 2026-12-27T01:16:33+00:00
- Status: awaiting Gate 1 (report review)

## Trigger guide

**Claiming your SSS pension**

- Category: Benefits
- Agency: SSS
- Reviewed: 2026-10-09
- Source: https://bettergov.ph/guides/sss-claim

Eligibility, documents and application routes for retirement, disability, and death or survivor benefits.

## AI pipeline trace

1. Discovery: read the bettergov.ph guides snapshot and selected the trigger guide.
2. Snap/diff: compared the guide against bettergov.ph services, offices, and agency records.
3. Mediation: scored guide depth, step coverage, service coverage, and freshness.
4. Report: prepared rationale, alternatives, and proposed products for Gate 1.

## Score and routing

| Factor | Points | Why |
|---|---|---|
| Guide depth | 2/3 | Guide is 4 minutes to read. |
| Step coverage | 2/2 | Guide lists 11 steps across its routes. |
| Service coverage | 2/2 | 4 related services or agencies support the path. |
| Freshness | 1/1 | Guide last reviewed 2026-10-09. |

**Total: 7/8 — recommend**

Selected “Claiming your SSS pension” (Benefits, bettergov.ph). Its score is 7/8, routing it as recommend. 4 related services or agencies support a custom learning path for this topic. Gate 1 must approve this report before any draft is generated.

## Writing plan (applied after Gate 1 approval)

- Content type: How-to guide
- Persona: SSS member
- UX audience: Public
- Writing guide: `km-ai-pipeline-proj/poc-2/style/writing-guide.md`
- UX outline: `km-ai-pipeline-proj/poc-2/style/ux-outline.md`

## Related services and agencies

- **Calculate Possible Retirement Benefit With SSS** — Calculate Possible Retirement Benefit With SSS is a Contributions service under Benefits Registration listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://www.sss.gov.ph/pension-calculator/))
- **Update SSS Information** — Update SSS Information is a Contributions service under Benefits Registration listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://www.sss.gov.ph/register-to-mysss/))
- **Get A Mysss Card** — Get A Mysss Card is a Certificates and IDs service under ID listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://www.sss.gov.ph/mysss-card/))
- **Social Security System** — Government agency: Social Security System. Address: SSS Bldg., East Avenue, Diliman, Quezon City. Website: www.sss.gov.ph. Email: usssaptayo@sss.gov.ph. ([source](https://www.sss.gov.ph))

## Proposed draft products (generated only after Gate 1 approval)

- **Instructional material:** Claiming your SSS pension: what the guide covers
  - Markdown lesson using writing guide + UX outline
- **Learning path:** Learning path — Claiming your SSS pension
  - Custom lesson sequence generated for this topic; no reused LMS lessons
  - Terms: Calculate Possible Retirement Benefit With SSS, Update SSS Information, Get A Mysss Card, Social Security System
- **Quiz:** Knowledge check — Claiming your SSS pension — 5 questions

## Alternatives considered

| Score | Reviewed | Category | Title | Why not selected |
|---|---|---|---|---|
| 8 | 2026-10-09 | Travel & ID | Getting a Philippine passport | Higher score (8), but the human supplied this trigger. |
| 8 | 2026-10-09 | Taxes | Getting your TIN for the first time | Higher score (8), but the human supplied this trigger. |
| 8 | 2026-10-09 | Property | Transferring a land title | Higher score (8), but the human supplied this trigger. |
| 7 | 2026-10-09 | Taxes | Filing your Annual ITR (BIR Form 1700) | Tied on score; lost the date/id tie-break. |

## Human gate 1 — report review

- Approve: `./run.sh report approve 2026-12-27-claiming-your-sss-pension`
- Reject: `./run.sh report reject 2026-12-27-claiming-your-sss-pension --note "reason"`
