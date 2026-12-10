# Product Backlog and Sprint Plans

**Module:** UFCFTR-30-3 Distributed and Enterprise Software Development (Task 1)
**Case study:** Bristol Regional Food Network - Digital Marketplace
**Chosen use case:** Use Case 1 - Producer Product Listing and Inventory Management

> Exported from the group's Notion board on 09/12/2026. Notion remains the working copy; update this file when the backlog changes.

## Sprint plans

### Sprint 1 plan (12 Oct - 29 Oct 2026)

Goal: Strategic BPMN, identified and scoped functionalities, a product backlog and an active repo.

| Week | Focus |
|---|---|
| 1 | Stakeholder analysis, set out roles for the current sprint, created the GitHub repo and Notion board |
| 2 | Analysis of the case study and use cases (mostly assessment analysis) |
| 3 | Went through each use case and decided, completed the strategic BPMN, identified the scope of the 2 major functionalities, and analysed major business processes and organisational responsibilities |

### Sprint 2 plan (29 Oct - 19 Nov 2026)

Goal: Complete the i\* SD and SR models with two detailed operational BPMN models for both agreed major functionalities, with clear traceability between BPMN models and i\*. Complete an initial executable Camunda process with Camunda user tasks and forms.

| Week | Dates | Focus |
|---|---|---|
| 1 | 29 Oct - 5 Nov | Allocate tasks to each member, confirm the two functionalities with the module team, and complete the i\* models, with an initial start on the operational BPMN models |
| 2 | 5 Nov - 12 Nov | Complete the 2 detailed BPMN models and the traceability table; start the Camunda build in parallel (forms, initial service task implementation where appropriate: validation service task, mock certification service) |
| 3 | 12 Nov - 19 Nov | Complete the executable Camunda process (gateways, process variables, business logic), run a consistency check across i\*, strategic BPMN, operational BPMN and Camunda, check repo history and rehearse the demo |

**Throughout:** commit and push work regularly so GitHub shows continued iterative development from every member.

**Sprint review:** 19 Nov

### Sprint 3 plan (24 Nov - 10 Dec 2026)

Goal: Both major functionalities (F1: product listing, validation and publication; F2: inventory and seasonal availability) run end to end in Camunda with forms, service tasks, process variables, business decisions and exception paths. The components are integrated, the i\*, strategic BPMN, operational BPMN and implementation are consistent, legal, ethical, social and professional (LESP) considerations are evaluated, and the repo is complete and ready for Task 2.

| Week | Dates | Focus |
|---|---|---|
| 1 | 24 Nov - 30 Nov | Allocate Sprint 3 tasks, fix the F1 BPMN (job types, form, verification pool), set up the database and the Python workers, build the F1 workers and the certification retry path |
| 2 | 1 Dec - 7 Dec | Build the F2 workers and daily availability check, the manual review task; integrate F1 and F2; test every path; update the i\* and BPMN models to match; draft the LESP evaluation. Feature freeze 5 Dec |
| 3 | 8 Dec - 10 Dec | No new features. End-to-end testing of both processes including failure paths, bug fixes, finish the LESP evaluation with UWE Harvard references, README and run instructions, Task 2 readiness, AI-use log, signed Contribution Matrix, repo audit, and demo rehearsal with Q&A preparation for every member |

**Sprint review / final demo:** 10 Dec (final submission before 14:00)

### Sprint 3 progress (9 Dec)

**Done:** F1 operational BPMN made executable (job types, forms, External Verification pool, error boundary event, retry loop and admin review); F1 Python workers on the official Camunda SDK; mock certificate service with an outage switch; TiDB/MySQL schema with LESP CHECK constraints and an audit log; shared `database/db.py` with business logic for every F1 and F2 job type; F2 forms; F2 worker project (config, connection test, `load-products-for-review` tested 8 Dec); LESP evaluation drafted (`docs/LESP.md`); F1 run guide with 9 scenarios (`F1-workers/README.md`).

**Still open:** items 51-58 below, plus the remaining F2 workers, README, Contribution Matrix, UWE Harvard references, final traceability matrix and recorded test results.

## Product backlog

Priority: High / Medium / Low. Status: `[x]` done, `[ ]` open. The Sprint column matches the Sprint column on the Notion board. "All members" means Eddie Main, Lonique Mayoua, Htet Oo Wai, Samuel St Clair and Shivam Puri.

### Sprint 1

| ID | Item | Priority | Sprint | Owner(s) | Status |
|---|---|---|---|---|---|
| 1 | Create GitHub repo + Notion | Medium | 1 | Eddie Main | [x] |
| 2 | Set up Notion structure | Medium | 1 | Eddie Main | [x] |
| 3 | Stakeholder analysis | Medium | 1 | All members | [x] |
| 4 | Requirements set out | Medium | 1 | Eddie Main, Shivam Puri | [x] |
| 5 | Use cases analysis | High | 1 | All members | [x] |
| 6 | Pick use case | High | 1 | All members | [x] |
| 7 | Strategic BPMN model created covering Use Case 1 | High | 1 | Lonique Mayoua | [x] |
| 8 | Analysis of major business processes and organisational responsibilities | High | 1 | Htet Oo Wai, Samuel St Clair | [x] |
| 9 | Identification and scoping of the two candidate major functionalities | High | 1 | Shivam Puri, Eddie Main | [x] |
| 11 | Initial backlog and sprint plan | Medium | 1 | Eddie Main | [x] |

### Sprint 2

| ID | Item | Priority | Sprint | Owner(s) | Status |
|---|---|---|---|---|---|
| 15 | i\* Strategic Dependency (SD) model | High | 2 | Shivam Puri | [x] |
| 16 | i\* Strategic Rationale (SR) model | High | 2 | Eddie Main | [x] |
| 17 | Operational BPMN: Functionality A - product listing, validation and publication | High | 2 | Lonique Mayoua, Htet Oo Wai, Samuel St Clair | [x] |
| 18 | Operational BPMN: Functionality F2 - inventory management | High | 2 | Htet Oo Wai | [x] |
| 19 | Traceability table: i\* to strategic BPMN to operational BPMN | High | 2 | Htet Oo Wai | [x] |
| 35 | Operational BPMN: Functionality F1 - product listing | High | 2 | Lonique Mayoua | [x] |

### Sprint 2 - 3 (carried over)

| ID | Item | Priority | Sprint | Owner(s) | Status |
|---|---|---|---|---|---|
| 20 | F1 product submission Camunda Form (all Use Case 1 fields, helper text, validation); rename the F1 certificate form. F2 forms already built | High | 2-3 | Htet Oo Wai | [x] |
| 21 | F1 validation (mandatory fields, price, dates, quantity), built as a FEEL script task | High | 2-3 | Shivam Puri | [x] |
| 22 | Mock organic certification service with a switch to simulate failure | High | 2-3 | Samuel St Clair | [x] |

### Sprint 3

| ID | Item | Priority | Sprint | Owner(s) | Status |
|---|---|---|---|---|---|
| 23 | F1 error boundary event + retry loop when the certification service is unavailable, then route to admin manual review | Medium | 3 | Lonique Mayoua | [x] |
| 24 | F1 administrator manual review user task + Camunda Form (approve / reject listing) - built, approval value bug open (see 52) | Medium | 3 | Htet Oo Wai | [ ] |
| 25 | DMN decision table for product availability (stock and season dates) | High | 3 | Lonique Mayoua | [ ] |
| 27 | End-to-end testing of both processes including failure paths | High | 3 | Shivam Puri | [ ] |
| 28 | LESP evaluation: legal (food information and allergen law, organic claims, UK GDPR) with UWE Harvard references | High | 3 | Htet Oo Wai | [ ] |
| 32 | Sprint 3 plan | Medium | 3 | Eddie Main | [x] |
| 33 | Demo rehearsal and Q&A preparation for every member | High | 3 | All members | [ ] |
| 34 | Task 2 integration readiness: F1/F2 interface contract (stock decrement from orders), folder structure, extension notes | Medium | 3 | Samuel St Clair | [ ] |
| 36 | Fix F1 operational BPMN: job types on every service task, user task + form for product submission, Verification Service as its own pool with message flows | High | 3 | Lonique Mayoua | [x] |
| 37 | Add F1 (listing/verification) and F2 (inventory/availability) to the strategic BPMN so the traceability matrix no longer shows "no direct match" | High | 3 | Lonique Mayoua | [ ] |
| 38 | Test plan: happy path, alternative and exception test cases for F1 and F2, with results and screenshots | High | 3 | Lonique Mayoua | [ ] |
| 39 | Update i\* SD/SR for Use Case 1 (listing and inventory dependencies, producer ease-of-use vs verification tension) and re-export piStar files | High | 3 | Htet Oo Wai | [ ] |
| 40 | Final traceability matrix: i\* goal > strategic BPMN > operational BPMN > job type / form / code file | High | 3 | Htet Oo Wai | [ ] |
| 41 | Product database (TiDB/MySQL): schema (products, availability, certification status, audit), setup script and seed data | High | 3 | Samuel St Clair | [x] |
| 42 | Python worker project: Camunda connection config, .env.example (no secrets in repo), shared DB helper, run instructions | High | 3 | Samuel St Clair | [x] |
| 43 | Process variables and data flow document (per process: inputs, outputs, variable names, DB reads/writes) | Medium | 3 | Samuel St Clair | [x] |
| 44 | F1 workers: create product record and publish listing (plus update catalogue and notify producer) | High | 3 | Shivam Puri | [x] |
| 45 | Demo script and Q&A preparation: who shows what, questions per member, LESP talking points | High | 3 | Shivam Puri | [ ] |
| 46 | LESP evaluation: ethical, social and professional (accessibility for low-tech producers, fairness of verification, audit trail, honesty of claims) | High | 3 | Shivam Puri | [x] |
| 47 | F2 workers: validate inventory update, save inventory and availability, determine availability (zero stock / restock in season), send confirmation | High | 3 | Eddie Main | [ ] |
| 48 | F2 daily availability check: recalculate and save seasonal availability workers, timer start event tested | High | 3 | Eddie Main | [ ] |
| 49 | Exception and error handling: BPMN errors, incidents, save-failure form, user-facing failure messages for both processes | High | 3 | Eddie Main | [ ] |
| 50 | README setup and run steps, board link, correct sprint dates, repo audit (duplicates, folder names, commit evidence from every member) | High | 3 | Eddie Main | [ ] |
| 51 | Export the F2 operational BPMN (`Process_0byk59e`) from Web Modeler into `Camunda/F2 - Operational BPMN/` | High | 3 | Unassigned | [ ] |
| 52 | Fix F1 manual review: gateway checks `certificateDecision = "approved"` but the form sends `"verified"`; give `more_info` its own path; pre-fill the read-only fields the form expects | High | 3 | Unassigned | [ ] |
| 53 | Fix `DB-SaveListing` on the admin path: set `organic_verified` from `certificateDecision` (add it to `LISTING_VARIABLES`) so `chk_organic` passes | High | 3 | Unassigned | [ ] |
| 54 | Align F2 variable names (form sends `availabilityStart/End`, `db.py` reads `seasonStartDate/EndDate`); generate `updateRequestId` for each submission | High | 3 | Unassigned | [ ] |
| 55 | Make the Retry Loop timer consistent across the F1 BPMN (`PT5S`), F1 README (`PT10S`) and LESP P1 (10 minutes) | Medium | 3 | Unassigned | [ ] |
| 56 | Save product description, farm origin, selling unit, harvest date and allergen lists to the Product Database (schema + `db_save_listing`) so LESP L1 holds | Medium | 3 | Unassigned | [ ] |
| 57 | Add i\* SD/SR SVG exports to the repo, rename `docs/Assests` to `docs/Assets` and fix links | Medium | 3 | Unassigned | [ ] |
| 58 | Refresh repo doc exports (Product Backlog, Strategic BPMN traceability, LESP) and fix stale paths in the F1 and F2 READMEs | Medium | 3 | Unassigned | [ ] |

### Ongoing (Sprints 1-3)

| ID | Item | Priority | Sprint | Owner(s) | Status |
|---|---|---|---|---|---|
| 29 | Contribution Matrix: tailor template to this project, agree as a group, sign (repo file) | High | 1-3 | Eddie Main | [ ] |
| 30 | Log any AI use on code and be able to explain the logic | Medium | 1-3 | All members | [ ] |

### Summary

| Sprint | Items | Done | Open |
|---|---|---|---|
| 1 | 10 | 10 | 0 |
| 2 | 6 | 6 | 0 |
| 2-3 (carried over) | 3 | 3 | 0 |
| 3 | 31 | 8 | 23 |
| Ongoing | 2 | 0 | 2 |
| **Total** | **52** | **27** | **25** |

IDs 10, 12, 13, 14, 26 and 31 do not appear because they were removed from the Notion board.
