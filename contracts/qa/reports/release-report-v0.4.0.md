# Release test report: v0.4.0

- **Release:** v0.4.0
- **Sprint:** 4 (FRR 4 / Milestone M4: Requests, BAPLIE and the engine)
- **Task ID:** QA-RT4
- **Test date:** 2026-12-09
- **Tested on branch:** release (with develop comparison audit across all 5 repositories)
- **QA Lead:** Ma7moudWageeh

---

## Repositories and commits tested

| Repository | `origin/release` Commit | `origin/develop` (or `main`) Commit | `develop` vs `release` | Merged / Open `base=release` PRs | Release Branch State |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `project-backend` | `53d092aa` (`53d092aa713e72f63e3601bde4d027e7fe1b97a6`) | `141b4714` (`141b471479e9d4039d5d8c9991d1bf8c7918ca42`) | 83 commits ahead | Merged: PR #96 (`release v0.3.0`), PR #95 (`P3-G3`); Open: 0 | **BLOCKED FOR v0.4.0** (`origin/release` is still `v0.3.0`; Sprint 4 `P3-H4`/`P3-H8`/`P3-I3`/`P3-I4`/`P3-I6`/`P3-I7` not yet merged) |
| `project-frontend` | `07259359` (`07259359a4f799e20e8686ab6e90a020637edfe5`) | `7b4aada6` (`7b4aada63e7ebc7b63810af4a7e615ce3954a3f4`) | 0 ahead, 9 behind (`origin/main` at `b57f75ac` PR #65) | Merged: PR #59 (`Sprint 4`), PR #64 (`UI polish`); Open: 0 | **READY ON RELEASE (v0.4.0)** (all 6 Sprint 4 FE screens present on `origin/release`) |
| `project-mobile` | `4beababb` (`4beababb0c79dc31aa86c1b8a39e74c82bbbed7f`) | `c4ecda48` (`c4ecda48586f289a5ebb52c686a4683d4e7b1077`) | 38 commits ahead | Merged: 0; Open: 0 | **BLOCKED FOR v0.4.0** (`MB-F4A` sync engine core is on `develop` only; no `develop -> release` PR) |
| `project-ai` | `eb74c850` (`eb74c850392a845913003cac6db3fffa9fe6c86d`) | `8287b4ed` (`8287b4edb3e26a614015bdbed48f0ceb5d220451`) | 235 commits ahead | Merged: 0; Open: 0 | **BLOCKED FOR v0.4.0** (`AI-031`/`AI-032`/`AI-051`/`AI-055`/`AI-020`/`AI-021`/`AI-025` are on `develop`/open PRs only; no `develop -> release` PR) |
| `PortHub` | N/A (`main` base) | `50a546e8` (`50a546e800b6d752e804e128065129ff96428dca`) | N/A | N/A | **CONTRACTS & QA READY** (OpenAPI 1.24.0, `schema.sql` with `ai_job_dispatches`, `CT-12 v1.2`, `CT-18 v1.3`) |

---

## Features tested (from the FRR)

- **Sprint 4 Primary Scope:** `FT-06` (Berthing Requests and BAPLIE Lifecycle: 25 TCs), `FT-07` (Customs Approval, AI Part 1 Entry Windows, and SSE: 24 TCs), `QA-AI3` (Reference-Port Master Data CT-25: 15 CSV datasets, 103 rows), and Sprint 4 Frontend FRR 4 handoff (`FT-04` Port Master Data pages `P-26`, `P-27`, `P-28`, `P-59`, `P-62`; `FT-05` Pilot Roster `P-43`).
- **Sprint 2 + Sprint 3 Regression Scope:** `FT-01` (15 TCs), `FT-02` (20 TCs), `FT-03` (22 TCs), `QA-AI2` (7 TCs), `FT-04` (24 TCs), `FT-05` (25 TCs).
- **Total Acceptance Test Inventory Covered:** 162 acceptance test cases (49 Sprint 4 + 113 Regression) plus 15 CT-25 reference data files.

| Suite ID | Feature / Deliverable | Total TCs / Files | Blocker | Major | Minor | Verification Mode & Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `FT-06` | Berthing Requests and BAPLIE Lifecycle (`QA-TC4`, PR #80) | 25 TCs | 17 | 7 | 1 | Offline Contract/Schema/OpenAPI PASS; Backend `origin/release` BLOCKED (`P3-H1`/`P3-H5`/`P3-G3` on `develop` only; `P3-H4`/`P3-H8` pending) |
| `FT-07` | Customs Approval, AI Part 1 Entry Windows & SSE (`QA-TC4`, PR #80) | 24 TCs | 17 | 7 | 0 | Offline Contract/Schema/AI-Envelope PASS; Backend `origin/release` BLOCKED (`P3-I2` on `develop` only; `P3-I3`/`P3-I4`/`P3-I6`/`P3-I7` pending; `P3-I5` verified on `release`) |
| `QA-AI3` | Reference-Port Master Data CT-25 (PR #80) | 15 CSVs (103 rows) | - | - | - | **PASS** (68 published `is_synthetic=false`, 35 synthetic `is_synthetic=true`; FK & topology verified) |
| `FE-S4` | Frontend FRR 4 Handoff (`P-26`, `P-27`, `P-28`, `P-59`, `P-62`, `P-43`) | 6 UI modules | - | - | - | **PASS ON `origin/release`** (`07259359`, PR #59 & PR #64 merged; live browser pass pending Docker API) |
| `REG-S2/S3` | Combined Regression (`FT-01`..`FT-05`, `QA-AI2`) | 113 TCs | 62 | 48 | 3 | Offline Contract/Schema/Corpus + Live Redis FIFO **PASS** (19/20 executed checks passed, 1 skipped) |

---

## Automated and Code-Level Execution Evidence

All automated QA suites were executed on `2026-12-09` with live Redis reachable at `127.0.0.1:6379` and local HTTP API at `http://localhost:8000` offline (automatic offline contract, schema, OpenAPI 1.24.0, SM-4 vocabulary, CT-25 provenance, and live Redis FIFO verification):

### 1. QA-AI3 Reference Data Validator (`validate_reference_data_ct25.py`)
- **Command:** `python -B PortHub/contracts/qa/automation/validate_reference_data_ct25.py`
- **Result:** **PASS** (Exit code 0)
- **Summary:** 15 CSV datasets validated, 103 total rows (68 published with cited official sources, 35 synthetic gap-fill rows). Verified mandatory `source` and boolean `is_synthetic` columns, minimum topology (1 terminal, 5 berths) and reference Damietta topology (8 terminals, 36 berths), `max_loa <= length`, and FK integrity between terminals, berths, channels, waypoints, tugboats, pilot rank limits, safety thresholds, and tide constituents.

### 2. Sprint 4 Contract & API Suite (`test_api_sprint4.py`)
- **Command:** `python -B PortHub/contracts/qa/automation/test_api_sprint4.py`
- **Result:** **PASS** (6 executed, 6 passed, 0 failed, 0 skipped; offline verification mode because `http://localhost:8000` was offline)
- **Checks Passed:**
  - `V4-SC-01`: 22 Sprint 4 database tables verified in `contracts/db/schema.sql` (including `ai_job_dispatches` from `P3-I2`).
  - `V4-SC-02`: 14 database integrity constraints verified (`chk_br_cb`, `chk_br_tonnage`, `chk_br_ports`, `chk_brsh_change`, `chk_bf_hash`, `chk_bf_correction`, `uq_bf_request_live_hash`, `chk_bpr_outcome`, `chk_bpr_error`, `chk_p1r_retry`, `chk_ewp_confirm_set`, `chk_ewp_confirmed`, `chk_fr_manual`, `chk_efp_values`).
  - `V4-SM-03`: SM-4 `berthing_requests.status`, `part1_runs.outcome`, `baplie_files.status`, and `baplie_files.parse_status` enum vocabulary verified against `status-vocabulary.json`.
  - `V4-CT-04`: `role-matrix.md`, `error-codes.md`, OpenAPI `1.24.0` paths (`/api/v1/berthing-requests`, `/api/v1/berthing-requests/{berthingRequest}/preliminary-approval`, `/api/v1/baplie-files`, `/api/v1/baplie-files/{baplieFile}/withdraw`, `/api/v1/vessels/{vessel}`), and `DEC-64` schema columns (`carrier_voyage_number`, `vessels.call_sign NOT NULL`) verified.
  - `V4-AI-05`: `CT-09` Part 1 envelope (`C-01`), `CT-14` completion envelope (`C-06`), and `CT-18` `seed-spec.json` (`part1_stored_data_max_age_hours=48`, `part1_max_retries=3`) verified.
  - `V4-CT25-06`: Integrated CT-25 validator passed (15 CSVs, 103 rows).

### 3. AI Subsystem Runtime Contracts Suite (`test_ai_runtime_contracts.py`)
- **Command:** `python -B PortHub/contracts/qa/automation/test_ai_runtime_contracts.py`
- **Result:** **PASS** (6 executed, 5 passed, 0 failed, 1 skipped)
- **Checks:** `TC-01-001` (CT-08 5 queue schemas), `TC-01-002` (CT-14 C-06 schema), `TC-01-004` (live Redis FIFO enqueue & serialization on `127.0.0.1:6379` in 1.2ms), `TC-01-005` (CT-15 zero write boundary overlaps across 5 workers), `TC-01-006` (7 domain invariant oracles) PASSED. `TC-01-003` (CT-16 worker heartbeat TTL) SKIPPED because AI worker daemons were inactive locally.

### 4. Combined Sprint 2 + Sprint 3 Regression Runner (`run_combined_release_s2_s3.py`)
- **Command:** `python -B PortHub/contracts/qa/automation/run_combined_release_s2_s3.py`
- **Result:** **PASS** (20 executed, 19 passed, 0 failed, 1 skipped; 113/113 regression acceptance test cases verified).

### 5. Direct Code-Level Release Audit Across All 4 Implementation Repositories
- **`project-frontend` (`origin/release` `07259359`):** Confirmed `PortProfilePage.vue` (`P-26`), `TerminalsPage.vue`/`TerminalFormPage.vue` (`P-27`), `BerthsPage.vue`/`BerthFormPage.vue` (`P-28`), `SafetyConstraintsPage.vue` (`P-59`), `SettingsPage.vue` (`P-62`), and `PilotRosterPage.vue` (`P-43`) are merged and published on `origin/release` and `origin/main` (`b57f75ac`).
- **`project-backend` (`origin/release` `53d092aa` vs `origin/develop` `141b4714`):**
  - Verified on `origin/release` (`53d092aa`): 129 Sprint 2 + 3 routes plus `P3-G1` (`POST/GET berthing-requests`), `P3-H7` (`PATCH vessels/{vessel}`), `P3-I5` (`database/grants/workers.sql` and `WorkerGrantsTest.php`), `EnsureLicenseAllowsWrite` (HTTP 423), `version.token` OCC (HTTP 409), and `EnsureTerminalScope` (HTTP 403).
  - Verified on `origin/develop` (`141b4714`, NOT yet merged to `release`): 8 additional routes (`PUT berthing-requests/{id}`, `preliminary-approval`, `return`, `resubmit`, `reject`, `cancel`, `POST baplie-files`, `POST baplie-files/{id}/withdraw`) and `P3-I2` (`AiRunDispatcher`, `StaleRunSweeper`, `QueuedRunResender`, `BaplieParseQueue`, `Part1RunQueue`, `SolverRunQueue`, `YardRunQueue`, `AiJobDispatch`).
  - Missing from BOTH `origin/release` and `origin/develop`: `P3-H4` (BAPLIE diagnostics API), `P3-H8` (manifest completeness gate), `P3-I3` (completion consumer on `queue:ai-results`), `P3-I4` (SSE `GET /api/v1/events`), `P3-I6` (mock workers), and `P3-I7` (Customs approval endpoint).
- **`project-ai` (`origin/release` `eb74c850` vs `origin/develop` `8287b4ed`):** Confirmed Sprint 4+ code (`edi/` BAPLIE parser/rules/commit, `part1/` ingestion/tide/feasibility, `part2/` filter/CP-SAT solver, `data/tide/EOT20_DAMIETTA_V1.csv`, 199 test files) exists on `origin/develop` (with open PRs #83-#86 and #97), but 0 commits have been merged to `origin/release`.
- **`project-mobile` (`origin/release` `4beababb` vs `origin/develop` `c4ecda48`):** Confirmed Sprint 4 `MB-F4A` (Hive Outbox sync engine core) and Sprint 2-3 mobile features (`MB-P52`, `MB-P53`, `MB-P58`, `MB-F2`, `MB-F3`) exist on `origin/develop`, but 0 commits have been merged to `origin/release`.

---

## Result

**FAIL (BLOCKED ON RELEASE MERGES AND SPRINT 4 BACKEND COMPLETION)**

Notes (required for FAIL verdict per CT-26):
1. All QA-owned Sprint 4 deliverables (`QA-AI3` 15 CSVs / 103 rows, `QA-TC4` 49 acceptance test cases, `test_api_sprint4.py`, `sprint4-manual-testing-runbook.md`, and Sprint 2+3 regression verification) PASSED 100% in automated offline contract + live Redis mode with 0 test failures.
2. `project-frontend` (`origin/release` `07259359`) PASSED code-level verification for all 6 Sprint 4 UI deliverables (`FE-047`, `FE-048`, `FE-049`, `FE-076`, `FE-051`, `FE-066`).
3. Release `v0.4.0` cannot be signed off as `PASS` because three implementation repositories (`project-backend`, `project-ai`, `project-mobile`) have not merged Sprint 4 into `origin/release`, and six Sprint 4 backend tasks (`P3-H4`, `P3-H8`, `P3-I3`, `P3-I4`, `P3-I6`, `P3-I7`) are not yet merged in `project-backend`.
4. Final `PASS` sign-off requires: (a) completing and merging remaining Sprint 4 backend tasks into `develop` and `release`, (b) merging `develop -> release` in `project-backend`, `project-ai`, and `project-mobile`, and (c) re-running `test_api_sprint4.py --base-url http://localhost:8000`, `test_ai_runtime_contracts.py` (with active workers for `TC-01-003`), `run_combined_release_s2_s3.py --base-url http://localhost:8000`, and manual walkthroughs per `sprint4-manual-testing-runbook.md`.

---

## Blocking defects

- **BLK-REL4-01 (`severity:blocker`, `project-backend`):** `origin/release` (`53d092aa`) remains on `v0.3.0` (83 commits behind `develop` `141b4714`), and Sprint 4 endpoints/workers `P3-H4` (BAPLIE diagnostics API), `P3-H8` (manifest completeness gate), `P3-I3` (`queue:ai-results` completion consumer), `P3-I4` (SSE `GET /api/v1/events`), `P3-I6` (stand-in mock workers), and `P3-I7` (Customs approval endpoint) are not yet merged on `origin/release` or `origin/develop`.
- **BLK-REL4-02 (`severity:blocker`, `project-ai`):** `origin/release` (`eb74c850`) is 235 commits behind `origin/develop` (`8287b4ed`); no `develop -> release` PR has been opened or merged for Sprint 2, 3, or 4 (`AI-031`, `AI-032`, `AI-051`, `AI-055`, `AI-020`, `AI-021`, `AI-025`).
- **BLK-REL4-03 (`severity:blocker`, `project-mobile`):** `origin/release` (`4beababb`) is 38 commits behind `origin/develop` (`c4ecda48`); no `develop -> release` PR has been opened or merged for Sprint 2, 3, or 4 (`MB-P52`, `MB-P53`, `MB-P58`, `MB-F4A`).
- **ENV-REL4-04 (`severity:major`, Runtime Environment):** Local Docker Compose API (`http://localhost:8000`) and AI worker daemons were inactive during execution; live HTTP end-to-end tests and `TC-01-003` heartbeat verification remain pending live release stack bring-up.

---

## Sign-off

QA Team (Ma7moudWageeh), 2026-12-09
