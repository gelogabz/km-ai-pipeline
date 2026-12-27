# Library review log

Internal admin log for published library content and source provenance. Not rendered on library sites.

- Rows are appended automatically on Gate 2 approval when this file exists.
- Record the human approver with `./run.sh products approve <run-id> --reviewer "Name"`. Rows without that flag use `not recorded`.
- Libraries ignored by the root `.gitignore` are skipped.
- Source snapshot refreshes update vault data but do not publish learner pages; published changes are logged below.

## Library sources

| Library | Source | Refresh path |
|---|---|---|
| `libraries/bettergov-library` | bettergov.ph guides and services directory | `libraries/bettergov-library/scripts/refresh.py` (daily workflow) |
| `libraries/dailydev-library` | daily.dev public sitemap and markdown posts | `libraries/dailydev-library/scripts/refresh.py` (daily workflow) |

## Admin changes

- 2026-12-27 — Removed relevancy dots from product metadata and existing library content. Library hubs now order published runs newest-first by source date and paginate at 10 entries per page. Source: shared `pipeline/sourcegen.py`, `pipeline/flow.py`, `sitegen/static/site.js`, and `sitegen/static/site.css`.
- 2026-12-27 — Daily.dev refresh now rewrites `workspace.json` topic-concept mapping from the current `source.json`; refresh workflow includes `workspace.json` in commits. Source: `libraries/dailydev-library/scripts/refresh.py` and `.github/workflows/refresh-libraries.yml`.

## Published changes

| Date | Library | Run | Source | Source date | Changed | Reviewer |
|---|---|---|---|---|---|---|
| 2026-12-27 | dailydev-library | `2026-12-27-angular-tutorial-for-beginners-build-modern-web-` | [Angular Tutorial for Beginners: Build Modern Web Apps with Angular \| Complete Guide #fullstack #web](https://daily.dev/posts/angular-tutorial-for-beginners-build-modern-web-apps-with-angular-complete-guide-fullstack-web-09nin8ls4) | 2026-09-29 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | dailydev-library | `2026-12-27-building-an-ai-agent-is-easy-the-last-20-is-wher` | [Building an AI Agent Is Easy. The Last 20% Is Where It Gets Hard.](https://daily.dev/posts/building-an-ai-agent-is-easy-the-last-20-is-where-it-gets-hard--jny5of6tc) | 2026-10-01 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | dailydev-library | `2026-12-27-context-api-zustand-or-redux-which-one-actually-` | [Context API, Zustand, or Redux — which one actually deserves a spot in your app?](https://daily.dev/posts/context-api-zustand-or-redux-which-one-actually-deserves-a-spot-in-your-app--iyhqpw5fk) | 2026-09-30 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | dailydev-library | `2026-12-27-dashboard-maps-without-the-api-key-headache-74-s` | [Dashboard maps without the API key headache: 74 shadcn-style Vue examples](https://daily.dev/posts/dashboard-maps-without-the-api-key-headache-74-shadcn-style-vue-examples-otxuzeyyw) | 2026-09-28 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | dailydev-library | `2026-12-27-keep-the-test-when-you-change-the-agent` | [Keep the Test When You Change the Agent](https://daily.dev/posts/keep-the-test-when-you-change-the-agent-7elk0d54a) | 2026-09-29 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | dailydev-library | `2026-12-27-linear-ditches-css-in-js-for-stylex-github-s-mig` | [Linear ditches CSS-in-JS for StyleX, GitHub's migration pays off](https://daily.dev/posts/linear-ditches-css-in-js-for-stylex-github-s-migration-pays-off-elu0kdbw9) | 2026-10-01 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | dailydev-library | `2026-12-27-mcp-crash-course-model-context-protocol-explaine` | [MCP Crash Course: Model Context Protocol Explained (Simply)](https://daily.dev/posts/mcp-crash-course-model-context-protocol-explained-simply--h1xmldlfb) | 2026-09-28 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | dailydev-library | `2026-12-27-rag-s-dirty-secret-your-retrieval-isn-t-the-prob` | [RAG's dirty secret: your retrieval isn't the problem, your prompt is.](https://daily.dev/posts/rag-s-dirty-secret-your-retrieval-isn-t-the-problem-your-prompt-is--wuhmq5xaw) | 2026-09-29 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | dailydev-library | `2026-12-27-react-and-vue-s-compilers-converge-linear-finish` | [React and Vue's compilers converge, Linear finishes its 1,000-PR CSS migration](https://daily.dev/posts/react-and-vue-s-compilers-converge-linear-finishes-its-1-000-pr-css-migration-mktc1autl) | 2026-09-29 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | dailydev-library | `2026-12-27-your-ai-agent-works-but-is-it-actually-ready-for` | [Your AI Agent Works. But Is It Actually Ready for Production?](https://daily.dev/posts/your-ai-agent-works-but-is-it-actually-ready-for-production--shtmreqv9) | 2026-10-02 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | bettergov-library | `2026-12-27-apply-for-nbi-clearance-online` | [Apply for NBI Clearance online](https://bettergov.ph/guides/nbi) | 2026-10-09 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | bettergov-library | `2026-12-27-claiming-your-sss-pension` | [Claiming your SSS pension](https://bettergov.ph/guides/sss-claim) | 2026-10-09 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | bettergov-library | `2026-12-27-getting-a-philippine-passport` | [Getting a Philippine passport](https://bettergov.ph/guides/passport) | 2026-10-09 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | bettergov-library | `2026-12-27-getting-your-tin-for-the-first-time` | [Getting your TIN for the first time](https://bettergov.ph/guides/tin) | 2026-10-09 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | bettergov-library | `2026-12-27-pag-ibig-fund-membership` | [Pag-IBIG Fund Membership](https://bettergov.ph/guides/pagibig) | 2026-10-09 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | bettergov-library | `2026-12-27-philhealth-member-registration` | [PhilHealth Member Registration](https://bettergov.ph/guides/philhealth) | 2026-10-09 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | bettergov-library | `2026-12-27-registering-a-sole-proprietorship-dti` | [Registering a sole proprietorship (DTI)](https://bettergov.ph/guides/dti) | 2026-10-09 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | bettergov-library | `2026-12-27-renewing-your-driver-s-license` | [Renewing your driver's license](https://bettergov.ph/guides/drivers) | 2026-10-09 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | bettergov-library | `2026-12-27-requesting-a-psa-birth-certificate` | [Requesting a PSA Birth Certificate](https://bettergov.ph/guides/psa) | 2026-10-09 | instructional material, learning path, knowledge check | not recorded |
| 2026-12-27 | bettergov-library | `2026-12-27-getting-your-mayor-s-permit` | [Getting your Mayor's Permit](https://bettergov.ph/guides/mayors) | 2026-10-09 | instructional material, learning path, knowledge check | not recorded |
