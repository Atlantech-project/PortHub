# Sprint 4 Manual Testing Runbook (FRR 4 / QA-RT4 Readiness)

- Document ID: RB-SP4-001
- Target Milestone: Sprint 4 (FRR 4 Release Handover / QA-RT4)
- Target Release Version: v0.4.0
- Target Environments: Local Docker Compose (`http://localhost:8000`, `http://localhost:3000`), Redis (`127.0.0.1:6379`)
- Governing Contracts: CT-01, CT-02, CT-05 (SSE), CT-08, CT-09, CT-12, CT-13, CT-14, CT-15, CT-18, CT-19, CT-20, CT-25, SM-4

---

## 1. Environment Setup and Test Accounts

1. Start Backend, MySQL, Redis, and Web Frontend services (`docker compose up -d` and `npm run dev`).
2. Seed database with reference data (`php artisan migrate:fresh --seed`).
3. Start AI workers (or CT-19 stand-in mock workers in non-production: `php artisan ai:mock-workers`).
4. Test Accounts:
   - Port Authority Staff (`PORT_STAFF`): `port.staff` / `PortPass123!`
   - Port General Manager (`PORT_GM`): `port.gm` / `PortPass123!`
   - Marine Safety Officer (`MARINE_SAFETY_OFFICER`): `safety.officer` / `PortPass123!`
   - Terminal Officer Terminal 1 (`TERMINAL_OFFICER`): `terminal.officer` / `PortPass123!`

---

## 2. Web Screen Manual Test Procedures

### 2.1 Procedure W4-01: Berthing Request Creation and Review Workflow (FT-06)
- Objective: Verify creation, edit, return for revision, resubmit, preliminary approval, and cancel constraints.
- Steps:
  1. Sign in as `PORT_STAFF` and create a manual berthing request for container vessel IMO `9234567`.
  2. Verify request appears at the top of the berthing requests table with status `SUBMITTED`.
  3. Click Return for Revision with an empty reason -> verify inline validation blocks submission.
  4. Enter reason "Verify draft depth" and submit -> confirm status changes to `NEEDS_REVISION`.
  5. Edit arrival draft and click Resubmit -> confirm status returns to `SUBMITTED`.
  6. Click Preliminary Approval while vessel lacks `net_tonnage` / `moulded_depth` -> verify 422 prompt guiding to Vessel Edit.
  7. Populate vessel `net_tonnage` and `moulded_depth`, save, and re-run Preliminary Approval -> verify status becomes `PRELIMINARY_APPROVED`.
  8. Attempt to Cancel or Edit the `PRELIMINARY_APPROVED` request -> verify action is disabled / refused with conflict banner.

### 2.2 Procedure W4-02: BAPLIE Upload, Quarantine Correction, and Completeness Gate (FT-06)
- Objective: Verify BAPLIE `.edi` upload, auto-match, quarantine correction, and completeness blocking.
- Steps:
  1. Upload `contracts/qa/baplie-corpus/04_semantic_quarantine_missing_iso.edi` -> confirm parse status `QUARANTINED` and diagnostics displayed.
  2. Sign in as Terminal 2 `TERMINAL_OFFICER` -> verify Terminal 1 `staged_payload` and manifest entries are blocked (`403 FORBIDDEN`).
  3. As `PORT_STAFF`, correct invalid ISO code in Quarantine screen to `42G1` and click Re-validate (`STAGED_PAYLOAD`) -> confirm file becomes `PARSED` and `ACTIVE`.
  4. Upload duplicate `05_duplicate_payload_sample.edi` for same request -> verify `409 Conflict` duplicate notice.
  5. Upload `06_unsupported_version_d17a.edi` -> confirm `FAILED` with `UNH` version diagnostic, keeping existing `ACTIVE` file intact.

### 2.3 Procedure W4-03: Customs Approval and AI Part 1 Entry Window Review (FT-07)
- Objective: Verify Customs Approval queue trigger, `WINDOWS_FOUND` / `NO_FEASIBLE_WINDOW` / `ENV_DATA_UNAVAILABLE`, manual window validation, and SSE notifications.
- Steps:
  1. Open `PRELIMINARY_APPROVED` request with complete BAPLIE manifest.
  2. Record Customs Approval -> confirm status changes immediately to `CUSTOMS_APPROVED` and Part 1 status shows `QUEUED` / `RUNNING`.
  3. Within 5 seconds of worker completion (without manual browser reload), confirm SSE `ENTRY_WINDOW_READY` updates the screen and lists proposed feasible windows and blocked storm intervals.
  4. Attempt a manual window adjustment overlapping a blocked period -> verify synchronous safety validation rejects with explicit limit violation (`MAX_WIND_KN` / `MIN_UKC_M`).
  5. Confirm a valid feasible window -> verify status advances to `ENTRY_WINDOW_CONFIRMED`.
  6. Click Reopen Entry Window (while no plan is confirmed) with mandatory reason -> confirm status reverts to `CUSTOMS_APPROVED` and triggers `REOPEN` run.

### 2.4 Procedure W4-04: Mock Scenarios & Manual Weather Entry (FT-07)
- Objective: Verify `NO_FEASIBLE_WINDOW` and `ENV_DATA_UNAVAILABLE` do not mark requests failed, and verify manual weather recovery.
- Steps:
  1. Submit a call for vessel `"MSC Storm [MOCK:NO_FEASIBLE_WINDOW]"` and complete Customs Approval -> verify Part 1 finishes `NO_FEASIBLE_WINDOW` while request stays `CUSTOMS_APPROVED`.
  2. Repeat with `"MSC Fog [MOCK:ENV_DATA_UNAVAILABLE]"` -> verify Part 1 finishes `ENV_DATA_UNAVAILABLE` with stale/missing data warning.
  3. Enter manual marine weather observations (`PORT_STAFF`) -> verify Part 1 automatically re-runs (`MANUAL_DATA`) and produces feasible windows.

---

## 3. Release Sign-off Checklist for QA-RT4 (`release-report-v0.4.0.md`)

| Verification Area | Method | Status | Auditor Notes |
| :--- | :--- | :--- | :--- |
| QA-AI3: CT-25 Reference Data (15 CSVs, 103 rows) | Automated (`validate_reference_data_ct25.py`) | [ ] PASS / [ ] FAIL | Provenance & FK verified |
| FT-06: Berthing Request SM-4 Transitions & History | Manual UI (W4-01) + API Suite | [ ] PASS / [ ] FAIL | History & audit atomic |
| FT-06: Vessel Particulars Edit & Approval Gate | Manual UI (W4-01) + API Suite | [ ] PASS / [ ] FAIL | Net tonnage / depth enforced |
| FT-06: BAPLIE Upload, CT-12 Version Gate & Quarantine | Manual UI (W4-02) + EDI Corpus | [ ] PASS / [ ] FAIL | D.95B/D.13B pass, D.17A rejected |
| FT-06: SHA-256 Duplicate & Plan Withdrawal Guard | Automated API + DB Check | [ ] PASS / [ ] FAIL | 409 Conflict verified |
| FT-07: Customs Approval -> `queue:part1` Post-Commit | Integration + Redis Inspection | [ ] PASS / [ ] FAIL | Sweeper & atomic claim verified |
| FT-07: Zero Allocation & Zero Margin Safety Rules | AI Unit / Contract Verification | [ ] PASS / [ ] FAIL | DEC-25 & CT-15 enforced |
| FT-07: Human Window Confirm, Manual Safety Gate & Reopen | Manual UI (W4-03) + CT-13 Check | [ ] PASS / [ ] FAIL | Confirmed plan reopen blocked |
| FT-07: Filtered SSE (`GET /api/v1/events`) <= 5s | Browser Network / SSE Check | [ ] PASS / [ ] FAIL | Role & terminal scope verified |
| Overall Sprint 4 Readiness Verdict | QA Lead Sign-off | [ ] PASS / [ ] FAIL | Target v0.4.0 |

---

**Auditor Sign-off:**
- QA Lead Auditor: Ma7moudWageeh
- Date: 2026-12-04
- Status: QA-TC4 TEST SUITES & QA-AI3 REFERENCE DATA READY FOR QA-RT4
