# Topic discovery report — 2026-12-27-getting-your-mayor-s-permit

- Generated: 2026-12-27T01:16:33+00:00
- Status: awaiting Gate 1 (report review)

## Trigger guide

**Getting your Mayor's Permit**

- Category: Business
- Agency: LGU
- Reviewed: 2026-10-09
- Source: https://bettergov.ph/guides/mayors

Prepare your business permit application, with Quezon City as a worked example and guidance on fees that vary by LGU.

## AI pipeline trace

1. Discovery: read the bettergov.ph guides snapshot and selected the trigger guide.
2. Snap/diff: compared the guide against bettergov.ph services, offices, and agency records.
3. Mediation: scored guide depth, step coverage, service coverage, and freshness.
4. Report: prepared rationale, alternatives, and proposed products for Gate 1.

## Score and routing

| Factor | Points | Why |
|---|---|---|
| Guide depth | 2/3 | Guide is 4 minutes to read. |
| Step coverage | 1/2 | Guide lists 9 steps across its routes. |
| Service coverage | 2/2 | 4 related services or agencies support the path. |
| Freshness | 1/1 | Guide last reviewed 2026-10-09. |

**Total: 6/8 — recommend**

Selected “Getting your Mayor's Permit” (Business, bettergov.ph). Its score is 6/8, routing it as recommend. 4 related services or agencies support a custom learning path for this topic. Gate 1 must approve this report before any draft is generated.

## Writing plan (applied after Gate 1 approval)

- Content type: How-to guide
- Persona: Taxpayer or business owner
- UX audience: Public
- Writing guide: `km-ai-pipeline-proj/poc-2/style/writing-guide.md`
- UX outline: `km-ai-pipeline-proj/poc-2/style/ux-outline.md`

## Related services and agencies

- **Register A Sole Proprietorship Business** — Register A Sole Proprietorship Business is a Business and Trade service under Business Registration, Certificates and Compliance listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://web-services.bir.gov.ph/newbizreg/))
- **Register A Business Name** — Register A Business Name is a Business and Trade service under Business Registration, Certificates and Compliance listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://bnrs.dti.gov.ph/registration))
- **Report Gross Monthly Sales of Business Taxpayers** — Report Gross Monthly Sales of Business Taxpayers is a Tax service under File Taxes listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://esales.bir.gov.ph/SALES/login.html))
- **Request A Business Name Certificate** — Request A Business Name Certificate is a Business and Trade service under Business Registration, Certificates and Compliance listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://bnrs.dti.gov.ph/request-certification))

## Proposed draft products (generated only after Gate 1 approval)

- **Instructional material:** Getting your Mayor's Permit: what the guide covers
  - Markdown lesson using writing guide + UX outline
- **Learning path:** Learning path — Getting your Mayor's Permit
  - Custom lesson sequence generated for this topic; no reused LMS lessons
  - Terms: Register A Sole Proprietorship Business, Register A Business Name, Report Gross Monthly Sales of Business Taxpayers, Request A Business Name Certificate
- **Quiz:** Knowledge check — Getting your Mayor's Permit — 5 questions

## Alternatives considered

| Score | Reviewed | Category | Title | Why not selected |
|---|---|---|---|---|
| 8 | 2026-10-09 | Travel & ID | Getting a Philippine passport | Higher score (8), but the human supplied this trigger. |
| 8 | 2026-10-09 | Taxes | Getting your TIN for the first time | Higher score (8), but the human supplied this trigger. |
| 8 | 2026-10-09 | Property | Transferring a land title | Higher score (8), but the human supplied this trigger. |
| 7 | 2026-10-09 | Taxes | Filing your Annual ITR (BIR Form 1700) | Higher score (7), but the human supplied this trigger. |

## Human gate 1 — report review

- Approve: `./run.sh report approve 2026-12-27-getting-your-mayor-s-permit`
- Reject: `./run.sh report reject 2026-12-27-getting-your-mayor-s-permit --note "reason"`
