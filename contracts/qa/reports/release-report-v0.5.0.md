# Release test report: v0.5.0

- **Release:** v0.5.0
- **Sprint:** 5 (M5 / FRR 5: The core loop: entry window to confirmed plan)
- **Task ID:** QA-RT5
- **Test date:** 2026-12-09
- **Tested on branch:** release (with develop comparison audit across all 5 repositories)
- **QA Lead:** Ma7moudWageeh

---

## Repositories and commits tested

| Repository | `origin/release` Commit | `origin/develop` (or `main`) Commit | `develop` vs `release` | Merged / Open `base=release` PRs | Sprint 5 Release Readiness |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `project-backend` | `53d092aa` (`53d092aa713e72f63e3601bde4d027e7fe1b97a6`) | `141b4714` (`141b471479e9d4039d5d8c9991d1bf8c7918ca42`) | 83 commits ahead | Merged: PR #96 (`v0.3.0`), PR #95 (`P3-G3`); Open: 0 | **BLOCKED FOR v0.5.0** (`origin/release` is still `v0.3.0`; `P4-J1..J4`, `P4-K1..K3`, `P4-L1`, `P5-O1`, `P5-O2`, `P5-O4`, `P5-N2` not yet merged on `develop` or `release`) |
| `project-frontend` | `07259359` (`07259359a4f799e20e8686ab6e90a020637edfe5`) | `7b4aada6` (`7b4aada63e7ebc7b63810af4a7e615ce3954a3f4`; `origin/main` `b57f75ac`) | 0 ahead, 9 behind | Merged: PR #59 (Sprint 4), PR #64 (UI polish); Open: 0 | **BLOCKED FOR v0.5.0** (`PortShiftsPanel.vue` present; `FE-033`, `FE-052..FE-056`, `FE-068`, `FE-069`, `FE-071..FE-073` not yet merged on `develop` or `release`) |
| `project-mobile` | `4beababb` (`4beababb0c79dc31aa86c1b8a39e74c82bbbed7f`) | `c4ecda48` (`c4ecda48586f289a5ebb52c686a4683d4e7b1077`) | 38 commits ahead | Merged: 0; Open: 0 | **BLOCKED FOR v0.5.0** (`MB-F4A` sync engine core + `sync_outbox_screen.dart` exist on `develop`; live `P5-O2` wiring & `develop -> release` merge pending) |
| `project-ai` | `eb74c850` (`eb74c850392a845913003cac6db3fffa9fe6c86d`) | `8287b4ed` (`8287b4edb3e26a614015bdbed48f0ceb5d220451`) | 235 commits ahead | Merged: 0; Open: 0 | **BLOCKED ON RELEASE MERGE** (`AI-040..043`, `AI-056..058`, `AI-074`, `DEC-07` merged on `develop`; `AI-070` open in PR #97; 0 commits merged to `origin/release`) |
| `PortHub` | N/A (`main` base) | `50a546e8` (`50a546e800b6d752e804e128065129ff96428dca`) | N/A | N/A | **CONTRACTS & QA READY** (OpenAPI 1.24.0, `CT-05` v1.0, `CT-06` v1.0, `CT-07` v1.2, `CT-10`, `CT-14`, `schema.sql` 102 tables; `QA-TC5` in PR #95) |

---

## Features tested (from the FRR)

- **Sprint 5 Primary Scope (`QA-TC5`, PR #95):**
  - `FT-08`: Part 1 Completion (`P4-J1..J4`) and Part 2 Recommendation Review, Overrides, Regeneration, Atomic Operational Plan Confirmation, and Cancellation (`P4-K1..K3`, `P4-L1`, `AI-056..058`, `AI-070`, `AI-074`, `DEC-07`) - **26 Acceptance Test Cases** (`TC-08-001`..`TC-08-026`: 19 Blocker, 7 Major, 0 Minor).
  - `FT-09`: Field Dispatch, Mobile Delta Sync, Batch Offline Outbox Sync, Monotonic Status Progression, Event History, and Reverb Realtime (`P5-O1`, `P5-O2`, `P5-O4`, `P5-N2`, `MB-F4A`, `MB-P56`, `FE-033`) - **26 Acceptance Test Cases** (`TC-09-001`..`TC-09-026`: 18 Blocker, 6 Major, 2 Minor).
  - FRR 5 Web UI & Core Loop Manual Verification Procedures (`sprint5-manual-testing-runbook.md`, 13 procedures: `W5-01`..`W5-06`, `C5-01`..`C5-03`, `M5-01`..`M5-04`).
- **Cumulative Regression Baseline (`FT-01`..`FT-07`, `QA-AI2`, `QA-AI3`):**
  - Sprint 2 + Sprint 3 (`FT-01`: 15, `FT-02`: 20, `FT-03`: 22, `QA-AI2`: 7, `FT-04`: 24, `FT-05`: 25 = 113 TCs).
  - Sprint 4 (`FT-06`: 25, `FT-07`: 24 = 49 TCs, plus `QA-AI3`: 15 CT-25 CSV datasets / 103 rows).
- **Total Cumulative Acceptance Coverage:** 214 acceptance test cases (52 Sprint 5 + 49 Sprint 4 + 113 Sprint 2/3) + 15 CT-25 reference datasets.

| Suite ID | Feature / Deliverable | Total TCs / Items | Blocker | Major | Minor | Verification Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `FT-08` | Part 1 Completion, Part 2 Recommendations & Operational Plans (`QA-TC5`, PR #95) | 26 TCs | 19 | 7 | 0 | Offline Contract/Schema/AI-Envelope PASS; Backend & AI `origin/release` BLOCKED |
| `FT-09` | Field Dispatch, Mobile Offline Outbox, Batch Sync & Reverb (`QA-TC5`, PR #95) | 26 TCs | 18 | 6 | 2 | Offline Contract/Schema/CT-06/CT-07 PASS; Backend & Mobile `origin/release` BLOCKED |
| `FE-S5` | FRR 5 Web UI (`FE-033`, `FE-052..FE-056`, `FE-068..FE-078`) | 12 FE tasks | - | - | - | BLOCKED (`PortShiftsPanel.vue` present; 11 of 12 Sprint 5 FE tasks not yet merged) |
| `AI-S5` | Part 1 Ingestion/Tide/Surge (`AI-040..043`), Part 2 Outcomes/Rationale/Persist (`AI-056..058`), `AI-070`, `AI-074`, `DEC-07` | 10 AI tasks | - | - | - | 9 of 10 merged on `origin/develop` (`AI-070` open in PR #97); BLOCKED on `origin/release` (0 merges) |
| `REG-S2/S3/S4` | Regression Baseline (`FT-01`..`FT-07`, `QA-AI2`, `QA-AI3`) | 162 TCs + 15 CSVs | 96 | 62 | 4 | Offline Contract/Schema/CT-25 + Live Redis FIFO **PASS** |

---

## Automated and Code-Level Execution Evidence

Executed on `2026-12-09` with live Redis reachable at `127.0.0.1:6379` and local HTTP API at `http://localhost:8000` offline (automatic offline contract, schema, vocabulary, CT-05/CT-06/CT-07, C-02/C-06 envelope, and live Redis FIFO verification):

### 1. Sprint 5 Automation Suite (`test_api_sprint5.py`)
- **Command:** `python -B PortHub/contracts/qa/automation/test_api_sprint5.py`
- **Result:** **PASS** (6 executed, 6 passed, 0 failed, 0 skipped; offline verification mode because `http://localhost:8000` was offline)
- **Checks Verified:**
  - `V5-SC-01`: All 20 `FT-08` and `FT-09` tables verified in `contracts/db/schema.sql` (`ai_job_dispatches`, `solver_runs`, `solver_run_model_versions`, `recommendations`, `recommendation_options`, `recommendation_option_tugs`, `recommendation_overrides`, `recommendation_rationale_factors`, `recommendation_reviews`, `rationale_templates`, `objective_terms`, `operational_plans`, `plan_components`, `status_types`, `actual_status_updates`, `deviation_logs`, `notification_logs`, `entry_window_proposals`, `part1_runs`, `berthing_requests`).
  - `V5-SC-02`: 22 DB constraints, indexes, and columns verified (`chk_sr_manual`, `chk_sr_finished`, `uq_rec_active`, `uq_ro_rank`, `chk_ro_p90`, `chk_rov_berth`, `chk_rov_pilot`, `chk_rov_tug`, `chk_rov_time`, `chk_rrf_kind`, `chk_pc_assigned`, `chk_pc_resource`, `chk_pc_time`, `idx_pc_berth_time`, `idx_pc_tug_time`, `idx_pc_user_time`, `UNIQUE KEY client_event_id`, `clock_skew_suspect`, `chk_nl_ack`, `chk_nl_failed`, `chk_nl_push_no_ack`, `enum('AI','FIFO')`).
  - `V5-SM-03`: SM-4 states, `recommendations.source` (`AI`/`FIFO`), `operational_plans.status`, `plan_components.reservation_state`, `solver_runs.trigger_type`, `deviation_logs.deviation_type`, and derived monotonic field task states (`UNASSIGNED`, `ASSIGNED`, `STARTED`, `DONE`) verified against `status-vocabulary.json`.
  - `V5-OA-04`: `CT-01` error codes (`CONFLICT`, `VERSION_CONFLICT`, `LICENSE_READ_ONLY`, `APP_UPDATE_REQUIRED`, `FORBIDDEN`, `VALIDATION_FAILED`), `CT-05` SSE events, `CT-06` Reverb channel/events, `CT-07` v1.2 sync endpoints/reason codes, and OpenAPI `1.24.0` baseline verified.
  - `V5-AI-05`: `CT-10` `c02-part2-solve.schema.json` triggers and `CT-14` `c06-completion.schema.json` outcomes (`SOLVED`, `PARTIALLY_SOLVED`, `NO_FEASIBLE_PLAN`, `FIFO_FALLBACK`, `GENERATION_FAILED`, `OVERRIDE` validation) verified.
  - `V5-RB-06`: `role-matrix.md` v1.2 Sprint 5 roles (11 verified) and abilities (11 verified, including `plans.safety-exception` exclusive to `PORT_GM`, `tasks.own.read`/`tasks.own.update` exclusive to field roles).

### 2. AI Subsystem Runtime Contracts Suite (`test_ai_runtime_contracts.py`)
- **Command:** `python -B PortHub/contracts/qa/automation/test_ai_runtime_contracts.py`
- **Result:** **PASS** (6 executed, 5 passed, 0 failed, 1 skipped)
- **Checks:** `TC-01-001`, `TC-01-002`, `TC-01-004` (live Redis FIFO on `127.0.0.1:6379` in 14.2ms), `TC-01-005` (CT-15 zero write boundary overlaps), `TC-01-006` (7 domain invariants) PASSED; `TC-01-003` skipped because AI worker daemons were inactive locally.

### 3. Direct Code-Level Release Audit Across All 4 Implementation Repositories
- **`project-ai` (`origin/develop` `8287b4ed` vs `origin/release` `eb74c850`):**
  - On `develop`: Verified `AI-040` (PR #91), `AI-041` (PR #92), `AI-042` (PR #93), `AI-043` (PR #94), `AI-056` (PR #49), `AI-057` (PR #64), `AI-058` (PR #68 & #71), `AI-074` (PR #50), and `DEC-07` (PR #90) are implemented (`part1/`, `part2/`, `part3/`, 465 total files). `AI-070` is open in PR #97.
  - On `release`: 0 Sprint 2-5 commits merged (`eb74c850`, 7 files only).
- **`project-backend` (`origin/develop` `141b4714` vs `origin/release` `53d092aa`):**
  - On `release` (`53d092aa`): 129 routes (`v0.3.0`); models/enums exist for `Recommendation`, `Plan`, `Dispatch`, `Execution`, but zero Sprint 5 HTTP routes/controllers.
  - On `develop` (`141b4714`): 137 routes (adds Sprint 4 `P3-G3`, `P3-H1`/`P3-H5`, `P3-I2` run queues including `Part1RunQueue` & `SolverRunQueue`), but zero Sprint 5 HTTP routes (`P4-J1..J4`, `P4-K1..K3`, `P4-L1`, `P5-O1`, `P5-O2`, `P5-O4`, `P5-N2`).
- **`project-frontend` (`origin/release` `07259359` / `origin/develop` `7b4aada6`):**
  - Verified `src/features/settings/PortShiftsPanel.vue` exists (covers `P-62` shifts tab). None of the remaining 11 Sprint 5 FE tasks (`FE-033`, `FE-052..FE-056`, `FE-068`, `FE-069`, `FE-071..FE-073`) exist on `origin/develop` or `origin/release`.
- **`project-mobile` (`origin/develop` `c4ecda48` vs `origin/release` `4beababb`):**
  - On `develop`: Verified `MB-F4A` (`sync_engine.dart`, `outbox_store.dart`, `outbox_counters.dart`, `sync_outbox_screen.dart` for `P-56`) is merged in PR #16; live `POST /api/v1/sync/events` / `GET /api/v1/sync/changes` integration (`MB-P56`) and Reverb WebSocket client await backend `P5-O2` / `P5-N2`.
  - On `release`: 0 Sprint 2-5 commits merged (`4beababb`, 0 Dart files).

---

## Result

**FAIL (BLOCKED ON SPRINT 5 IMPLEMENTATION COMPLETION AND RELEASE BRANCH MERGES)**

Notes (required for FAIL verdict per CT-26):
1. All QA-owned Sprint 5 deliverables (`QA-TC5` PR #95: `FT-08.md` 26 TCs, `FT-09.md` 26 TCs, `test_api_sprint5.py`, `sprint5-manual-testing-runbook.md`) PASSED 100% in automated offline contract + live Redis mode (0 failures).
2. `project-ai` has completed 9 of 10 Sprint 5 tasks on `origin/develop` (`8287b4ed`, with `AI-070` open in PR #97), and `project-mobile` has delivered the `MB-F4A` Outbox sync engine core and `P-56` UI scaffold on `origin/develop` (`c4ecda48`).
3. Release `v0.5.0` cannot be signed off as `PASS` because: (a) `project-backend` has not yet merged Sprint 5 endpoints (`P4-J1..J4`, `P4-K1..K3`, `P4-L1`, `P5-O1`, `P5-O2`, `P5-O4`, `P5-N2`) to `develop` or `release`, (b) `project-frontend` has not yet merged 11 of 12 Sprint 5 UI tasks (`FE-033`, `FE-052..FE-056`, `FE-068..FE-073`), (c) `project-backend`, `project-ai`, and `project-mobile` have not merged Sprint 4/5 `develop -> release` PRs, and (d) live Docker Compose end-to-end verification against `origin/release` has not yet run.

---

## Blocking defects

- **BLK-REL5-01 (`severity:blocker`, `project-backend`):** None of the Sprint 5 backend endpoints or handlers (`P4-J1..J4` Part 1 results/confirm/reopen, `P4-K1..K3` Part 2 completion/recommendations/regenerate, `P4-L1` atomic plan confirmation, `P5-O1`/`P5-O2`/`P5-O4` mobile sync & completion, `P5-N2` Reverb WebSocket channel) are merged into `origin/develop` (`141b4714`) or `origin/release` (`53d092aa`), and `origin/release` remains on `v0.3.0`.
- **BLK-REL5-02 (`severity:blocker`, `project-frontend`):** 11 of 12 Sprint 5 web deliverables (`FE-033` SSE client, `FE-052` P-31 BAPLIE, `FE-053` P-33 Vessel & Cargo, `FE-054` P-34 Requests list, `FE-055` P-35 Request Form, `FE-056` P-36 Request Details, `FE-068` P-45 Tugs, `FE-069` P-46 Tug Masters, `FE-071` P-48 Equipment, `FE-072` P-49 Yard, `FE-073` Productivity profile) are not yet merged on `origin/develop` (`7b4aada6`) or `origin/release` (`07259359`).
- **BLK-REL5-03 (`severity:blocker`, `project-ai`):** `origin/release` (`eb74c850`) has 0 Sprint 2-5 merges (235 commits behind `origin/develop` `8287b4ed`); `AI-070` remains open in PR #97 on `develop`.
- **BLK-REL5-04 (`severity:blocker`, `project-mobile`):** `origin/release` (`4beababb`) has 0 Sprint 2-5 merges (38 commits behind `origin/develop` `c4ecda48`); `MB-P56` live sync API wiring awaits backend `P5-O2`.
- **ENV-REL5-05 (`severity:major`, Runtime Environment):** Local Docker Compose API (`http://localhost:8000`), Reverb WebSocket server, and AI worker daemons were inactive during this verification pass; live end-to-end execution of `test_api_sprint5.py --base-url http://localhost:8000` and manual runbook procedures (`W5-01`..`M5-04`) is required after `develop -> release` merges land.

---

## Sign-off

QA Team (Ma7moudWageeh), 2026-12-09
