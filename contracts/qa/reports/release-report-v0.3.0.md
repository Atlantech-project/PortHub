# Combined Release Test Report: v0.3.0 (Sprint 2 + Sprint 3)

- **Release:** v0.3.0 (Combined Sprint 2 + Sprint 3 / FRR 2 + FRR 3)
- **Task IDs:** QA-RT2 + QA-RT3 (supersedes standalone v0.2.0 report in PR #55 per combined release policy)
- **Test Date:** 2026-12-09 (Refreshed audit after Backend PR #96 v0.3.0 release merge and Frontend PR #64)
- **Tested On Branch:** release (Backend, Frontend) / develop (Mobile, AI) across all 5 repositories
- **QA Lead:** Ma7moudWageeh

---

## 1. Repositories and Commits Audited

| Repository | `origin/release` SHA | `origin/develop` (or `main`) SHA | `develop` vs `release` | Merged / Open `base=release` PRs | Release Readiness Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `project-backend` | `53d092aa` (`53d092aa713e72f63e3601bde4d027e7fe1b97a6`) | `141b4714` (`141b471479e9d4039d5d8c9991d1bf8c7918ca42`) | 83 commits ahead (Sprint 4 work on `develop`) | Merged: PR #96 (`release v0.3.0: develop into release (Sprint 2 and Sprint 3)`), PR #95 (`P3-G3`); Open: 0 | **READY ON RELEASE (v0.3.0)** (129 routes verified on `origin/release`) |
| `project-frontend` | `07259359` (`07259359a4f799e20e8686ab6e90a020637edfe5`) | `7b4aada6` (`7b4aada63e7ebc7b63810af4a7e615ce3954a3f4`) | 0 ahead, 9 behind (`origin/main` at `b57f75ac` PR #65) | Merged: PR #45 (Sprints 2+3), PR #48, PR #59 (Sprint 4), PR #64 (UI polish); Open: 0 | **READY ON RELEASE (v0.3.0 + v0.4.0)** |
| `project-mobile` | `4beababb` (`4beababb0c79dc31aa86c1b8a39e74c82bbbed7f`) | `c4ecda48` (`c4ecda48586f289a5ebb52c686a4683d4e7b1077`) | 38 commits ahead (0 behind) | Merged: 0; Open: 0 | **PENDING RELEASE MERGE** (needs `develop -> release` PR; QA PR #9 open on `develop`) |
| `project-ai` | `eb74c850` (`eb74c850392a845913003cac6db3fffa9fe6c86d`) | `8287b4ed` (`8287b4edb3e26a614015bdbed48f0ceb5d220451`) | 235 commits ahead (0 behind) | Merged: 0; Open: 0 | **PENDING RELEASE MERGE** (needs `develop -> release` PR) |
| `PortHub` | N/A (`main` base) | `50a546e8` (`50a546e800b6d752e804e128065129ff96428dca`) | N/A | N/A | **CONTRACTS & QA READY** (OpenAPI 1.24.0, PR #56 synced to `85cb124`) |

---

## 2. Features Tested (Combined FRR 2 + FRR 3 Scope: 113 Acceptance Test Cases)

Features covered: `FT-01`, `FT-02`, `FT-03`, `QA-AI2`, `FT-04`, `FT-05`.

| Suite ID | Feature / Component | Total TCs | Blocker | Major | Minor | Verification Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `FT-01` | AI Subsystem Runtime Contracts and Isolation | 15 | 6 | 8 | 1 | VERIFIED (Contract + Live Redis FIFO; `project-ai` release merge pending) |
| `FT-02` | Sign-in and Session Management (Web and Mobile) | 20 | 10 | 9 | 1 | VERIFIED (Backend & Frontend `origin/release` audited; Mobile release merge pending) |
| `FT-03` | Access Control, RBAC, OCC, and Tenant Isolation | 22 | 10 | 12 | 0 | VERIFIED (Backend & Frontend `origin/release` audited + Offline Contract Spec) |
| `QA-AI2` | BAPLIE D.95B Corpus and CT-12 Version Gate | 7 | 3 | 3 | 1 | VERIFIED (6 EDI Files + Hashes; CT-12 v1.2 IMO fix in PR #93) |
| `FT-04` | Port Master Data and Safety Limits | 24 | 15 | 9 | 0 | VERIFIED (Backend & Frontend `origin/release` + Schema + OpenAPI 1.24.0) |
| `FT-05` | Department and Terminal Master Data | 25 | 18 | 7 | 0 | VERIFIED (Backend `origin/release` + Schema + OpenAPI 1.24.0) |
| **Total** | **Combined Sprint 2 + Sprint 3 Baseline** | **113** | **62** | **48** | **3** | **113 / 113 VERIFIED** |

---

## 3. Combined Automated and Code-Level Execution Evidence

Command executed:
`python -B PortHub/contracts/qa/automation/run_combined_release_s2_s3.py`

### 3.1 Automated Runner Results (2026-12-09)
- **1. Sprint 2 API Suite (`test_api_sprint2.py`):** 7 executed, 7 passed, 0 failed, 0 skipped (Offline contract mode; local backend server at `http://localhost:8000` offline). Verified `CT-01`, `CT-02`, `CT-03`, `CT-04`, `CT-07`, `CT-11`, `CT-22`.
- **2. AI Runtime Contracts Suite (`test_ai_runtime_contracts.py`):** 6 executed, 5 passed, 0 failed, 1 skipped (`TC-01-004` Redis FIFO queue check passed live against `127.0.0.1:6379` in 19.0ms; `TC-01-001`, `TC-01-002`, `TC-01-005`, `TC-01-006` passed; `TC-01-003` skipped because background AI worker daemons were inactive).
- **3. Sprint 3 API Suite (`test_api_sprint3.py`):** 7 executed, 7 passed, 0 failed, 0 skipped (Offline schema and contract verification mode). Verified `V-SC-01` (all 21 FT-04/FT-05 tables), `V-SC-02` (5 integrity constraints), `V-SC-03` (Tug Master 1-to-1 unique binding), `V-SC-04` (`berth_terminals` DEC-51), `V-CT-05` (`error-codes.md` incl. `CONFLICT`, `VERSION_CONFLICT`, `LICENSE_READ_ONLY`, `PLAN_LIMIT_EXCEEDED`), `V-CT-06` (`role-matrix.md`), and `V-DEC-07` (`DEC-06`, `DEC-32`, `DEC-38`, `DEC-51`, `DEC-59`).
- **4. QA-AI2 BAPLIE Corpus Check:** 6 EDI files verified (`01` through `06`), confirming `BAPLIE:D:95B:UN:SMDG22` compliance, byte-for-byte duplicate match between files `01` and `05`, and D.17A rejection file `06` (`BAPLIE:D:17A:UN:SMDG20`). Note: PR #93 updates the valid IMO check digit (`9234563` / `9123453`) and adds `CALL_SIGN_MISMATCH` (`WARNING`, `CT-12 v1.2`).
- **5. Overall Automated Totals:** 20 executed, 19 passed, 0 failed, 1 skipped. Acceptance test case inventory verified: 113 / 113.

### 3.2 Code-Level Verification Against `origin/release`
- **`project-backend` (`53d092aa`, PR #96 `v0.3.0`):** Verified 129 active API routes in `ATLANTECH/routes/api.php` covering `system/info`, web & mobile auth, users/roles/devices, audit logs, port profile, navigation channels & waypoints, terminals, berths (shared berths + maintenance), equipment & capabilities, container yards/zones/blocks/slots, tugboats, tug masters & schedules, pilots & rank limits & schedules, port shifts, productivity profiles, safety constraints, tide constituent sets, vessels, and berthing request creation. Verified `EnsureLicenseAllowsWrite` (HTTP 423 `LICENSE_READ_ONLY`), `version.token` middleware (HTTP 409 `VERSION_CONFLICT`), `EnsureTerminalScope` (HTTP 403 cross-terminal isolation), and `ATLANTECH/database/grants/workers.sql`.
- **`project-frontend` (`07259359`, PR #45/#48/#59/#64):** Verified presence of all Sprint 2 and Sprint 3 screens (`PortLoginPage`, `ChangePasswordPage`, `AccessDeniedPage`, `UsersPage`, `UserDetailsPage`, `DevicesPage`, `AuditPage`) plus Sprint 4 master-data pages on `origin/release`.

### 3.3 QA-TC3 Contract Alignment Updates Applied (PR #56)
Synced `FT-04.md`, `FT-05.md`, `test_api_sprint3.py`, and `sprint3-manual-testing-runbook.md` with `PortHub/origin/main` (`50a546e`, OpenAPI `1.24.0`, `contracts/readiness/FT-04.md`, `contracts/readiness/FT-05.md`) and `project-backend` `origin/release` (`53d092aa`):
- Aligned berth and terminal status actions to `POST /api/v1/berths/{berth}/deactivate` and `POST /api/v1/berths/{berth}/activate` (`FT-04.md`: `TC-04-008`, `TC-04-010`).
- Aligned user deactivation to `POST /api/v1/users/{user}/deactivate` (`FT-05.md`: `TC-05-010`).
- Aligned cross-terminal tenant isolation expectation to HTTP `403 FORBIDDEN` per `role-matrix.md` and `EnsureTerminalScope` (`FT-05.md`: `TC-05-004`).
- Aligned `FT-05.md` resource routes to OpenAPI `1.24.0` / `origin/release`: `PATCH /api/v1/tugboats/{tugboat}`, `PUT /api/v1/tug-masters/{tugMaster}/tugboat`, `POST /api/v1/pilots`, `PATCH /api/v1/pilot-rank-limits/{pilotRankLimit}`, `GET /api/v1/pilot-schedules`, and `POST /api/v1/terminals/1/yards/{containerYard}/zones` (0 unmatched endpoints).

---

## 4. Blocking Defects and Release Blockers

- **Code Defects on `origin/release`:** None logged in Backend (`53d092aa`) or Frontend (`07259359`) for Sprint 2 + Sprint 3 scope (0 open `severity:blocker` issues).
- **Release Gate Blockers (Remaining Pending `develop -> release` Merges):**
  Two of the four implementation repositories have STILL not opened or merged their `develop -> release` Pull Requests for `v0.3.0`:
  1. `project-mobile`: `origin/develop` (`c4ecda48`) is 38 commits ahead of `origin/release` (`4beababb`), with 0 PRs targeting `release`. QA Sprint 1 PR #9 (`CT-26`) is also still open on `develop`.
  2. `project-ai`: `origin/develop` (`8287b4ed`) is 235 commits ahead of `origin/release` (`eb74c850`), with 0 PRs targeting `release`.
  - **Resolved since 2026-12-04:** `project-backend` merged PR #96 (`develop -> release`, `53d092aa`) on 2026-12-04, joining `project-frontend` (`07259359`) on `release`.
  - **Runtime Environment Note:** Local Docker API (`http://localhost:8000`) and background AI worker daemons were not running during this verification pass; final end-to-end live integration execution requires Docker Compose running the merged `release` branches of all 4 repos.

---

## 5. Result

**PENDING RELEASE MERGE (BACKEND & FRONTEND RELEASE VERIFIED; MOBILE & AI RELEASE MERGE PENDING)**

Notes:
1. All automated contract, schema, AI runtime envelope, Redis FIFO, BAPLIE corpus, and code-level checks passed with 0 failures (`run_combined_release_s2_s3.py`: 20 executed, 19 passed, 0 failed, 1 skipped).
2. `project-backend` (`53d092aa`) and `project-frontend` (`07259359`) are verified READY ON RELEASE for `v0.3.0`.
3. Standalone `v0.2.0` release report ([release-report-v0.2.0.md](release-report-v0.2.0.md), PR #55) is formally superseded by this unified `v0.3.0` report under the combined Sprint 2 + Sprint 3 release policy.
4. Full `PASS` sign-off on `v0.3.0` requires `project-mobile` and `project-ai` to merge `develop -> release`, followed by live Docker Compose integration execution (`run_combined_release_s2_s3.py --base-url http://localhost:8000`).

---

## 6. Sign-off

QA Team (Ma7moudWageeh), 2026-12-09
