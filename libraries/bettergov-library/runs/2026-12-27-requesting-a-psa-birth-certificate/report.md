# Topic discovery report — 2026-12-27-requesting-a-psa-birth-certificate

- Generated: 2026-12-27T01:16:32+00:00
- Status: awaiting Gate 1 (report review)

## Trigger guide

**Requesting a PSA Birth Certificate**

- Category: Civil Registry
- Agency: PSA
- Reviewed: 2026-10-09
- Source: https://bettergov.ph/guides/psa

Compare a PSA outlet visit with online delivery, prepare the required identification, and handle missing or incorrect records.

## AI pipeline trace

1. Discovery: read the bettergov.ph guides snapshot and selected the trigger guide.
2. Snap/diff: compared the guide against bettergov.ph services, offices, and agency records.
3. Mediation: scored guide depth, step coverage, service coverage, and freshness.
4. Report: prepared rationale, alternatives, and proposed products for Gate 1.

## Score and routing

| Factor | Points | Why |
|---|---|---|
| Guide depth | 1/3 | Guide is 3 minutes to read. |
| Step coverage | 2/2 | Guide lists 10 steps across its routes. |
| Service coverage | 2/2 | 4 related services or agencies support the path. |
| Freshness | 1/1 | Guide last reviewed 2026-10-09. |

**Total: 6/8 — recommend**

Selected “Requesting a PSA Birth Certificate” (Civil Registry, bettergov.ph). Its score is 6/8, routing it as recommend. 4 related services or agencies support a custom learning path for this topic. Gate 1 must approve this report before any draft is generated.

## Writing plan (applied after Gate 1 approval)

- Content type: How-to guide
- Persona: Taxpayer or business owner
- UX audience: Public
- Writing guide: `km-ai-pipeline-proj/poc-2/style/writing-guide.md`
- UX outline: `km-ai-pipeline-proj/poc-2/style/ux-outline.md`

## Related services and agencies

- **Request A Birth Certificate Via PSA Serbilis** — Request A Birth Certificate Via PSA Serbilis is a Certificates and IDs service under Certificates listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://www.psaserbilis.com.ph/Census/BirthCertificate))
- **Request A Birth Certificate Via Psahelpline.ph** — Request A Birth Certificate Via Psahelpline.ph is a Certificates and IDs service under Certificates listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://psahelpline.ph/))
- **Request A Certificate of No Marriage Record (cenomar) Via PSA Serbilis** — Request A Certificate of No Marriage Record (cenomar) Via PSA Serbilis is a Certificates and IDs service under Certificates listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://www.psaserbilis.com.ph/Census/CENOMARCertificate))
- **Request A Marriage Certificate Via Psahelpline.ph** — Request A Marriage Certificate Via Psahelpline.ph is a Certificates and IDs service under Certificates listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://psahelpline.ph/))

## Proposed draft products (generated only after Gate 1 approval)

- **Instructional material:** Requesting a PSA Birth Certificate: what the guide covers
  - Markdown lesson using writing guide + UX outline
- **Learning path:** Learning path — Requesting a PSA Birth Certificate
  - Custom lesson sequence generated for this topic; no reused LMS lessons
  - Terms: Request A Birth Certificate Via PSA Serbilis, Request A Birth Certificate Via Psahelpline.ph, Request A Certificate of No Marriage Record (cenomar) Via PSA Serbilis, Request A Marriage Certificate Via Psahelpline.ph
- **Quiz:** Knowledge check — Requesting a PSA Birth Certificate — 5 questions

## Alternatives considered

| Score | Reviewed | Category | Title | Why not selected |
|---|---|---|---|---|
| 8 | 2026-10-09 | Travel & ID | Getting a Philippine passport | Higher score (8), but the human supplied this trigger. |
| 8 | 2026-10-09 | Taxes | Getting your TIN for the first time | Higher score (8), but the human supplied this trigger. |
| 8 | 2026-10-09 | Property | Transferring a land title | Higher score (8), but the human supplied this trigger. |
| 7 | 2026-10-09 | Taxes | Filing your Annual ITR (BIR Form 1700) | Higher score (7), but the human supplied this trigger. |

## Human gate 1 — report review

- Approve: `./run.sh report approve 2026-12-27-requesting-a-psa-birth-certificate`
- Reject: `./run.sh report reject 2026-12-27-requesting-a-psa-birth-certificate --note "reason"`
