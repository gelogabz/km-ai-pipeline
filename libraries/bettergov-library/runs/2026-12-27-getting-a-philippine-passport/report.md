# Topic discovery report — 2026-12-27-getting-a-philippine-passport

- Generated: 2026-12-27T01:16:31+00:00
- Status: awaiting Gate 1 (report review)

## Trigger guide

**Getting a Philippine passport**

- Category: Travel & ID
- Agency: DFA
- Reviewed: 2026-10-09
- Source: https://bettergov.ph/guides/passport

Appointments, requirements, fees and release times for first applications, renewals, children, and lost or damaged passports.

## AI pipeline trace

1. Discovery: read the bettergov.ph guides snapshot and selected the trigger guide.
2. Snap/diff: compared the guide against bettergov.ph services, offices, and agency records.
3. Mediation: scored guide depth, step coverage, service coverage, and freshness.
4. Report: prepared rationale, alternatives, and proposed products for Gate 1.

## Score and routing

| Factor | Points | Why |
|---|---|---|
| Guide depth | 3/3 | Guide is 5 minutes to read. |
| Step coverage | 2/2 | Guide lists 10 steps across its routes. |
| Service coverage | 2/2 | 4 related services or agencies support the path. |
| Freshness | 1/1 | Guide last reviewed 2026-10-09. |

**Total: 8/8 — recommend**

Selected “Getting a Philippine passport” (Travel & ID, bettergov.ph). Its score is 8/8, routing it as recommend. 4 related services or agencies support a custom learning path for this topic. Gate 1 must approve this report before any draft is generated.

## Writing plan (applied after Gate 1 approval)

- Content type: How-to guide
- Persona: First-time or renewing applicant
- UX audience: Public
- Writing guide: `km-ai-pipeline-proj/poc-2/style/writing-guide.md`
- UX outline: `km-ai-pipeline-proj/poc-2/style/ux-outline.md`

## Related services and agencies

- **Schedule Passport Application Appointment** — Schedule Passport Application Appointment is a Passport and Travel service under Travel listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://www.passport.gov.ph/appointment))
- **Apply Travel Clearance for Minors** — Apply Travel Clearance for Minors is a Passport and Travel service under Travel listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://ncr.dswd.gov.ph/faqs/travel-clearance-for-minors/))
- **Department of Foreign Affairs** — Government agency: Department of Foreign Affairs. Address: 2330 Roxas Boulevard, Pasay City. Website: www.dfa.gov.ph. Email: osec@dfa.gov.ph. ([source](https://www.dfa.gov.ph))
- **Apply for Recognition as Filipino Citizen** — Apply for Recognition as Filipino Citizen is a Passport and Travel service under Visa and Citizenship listed in the bettergov.ph directory. Open the official service page to check requirements and apply. ([source](https://immigration.gov.ph/services/recognition-as-filipino-citizen/))

## Proposed draft products (generated only after Gate 1 approval)

- **Instructional material:** Getting a Philippine passport: what the guide covers
  - Markdown lesson using writing guide + UX outline
- **Learning path:** Learning path — Getting a Philippine passport
  - Custom lesson sequence generated for this topic; no reused LMS lessons
  - Terms: Schedule Passport Application Appointment, Apply Travel Clearance for Minors, Department of Foreign Affairs, Apply for Recognition as Filipino Citizen
- **Quiz:** Knowledge check — Getting a Philippine passport — 5 questions

## Alternatives considered

| Score | Reviewed | Category | Title | Why not selected |
|---|---|---|---|---|
| 8 | 2026-10-09 | Taxes | Getting your TIN for the first time | Tied on score; lost the date/id tie-break. |
| 8 | 2026-10-09 | Property | Transferring a land title | Tied on score; lost the date/id tie-break. |
| 7 | 2026-10-09 | Taxes | Filing your Annual ITR (BIR Form 1700) | Lower score (7 vs 8). |
| 7 | 2026-10-09 | Civil Registry | Getting married in the Philippines | Lower score (7 vs 8). |

## Human gate 1 — report review

- Approve: `./run.sh report approve 2026-12-27-getting-a-philippine-passport`
- Reject: `./run.sh report reject 2026-12-27-getting-a-philippine-passport --note "reason"`
