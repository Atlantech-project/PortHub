# Sprint 5 Manual Testing Runbook (FRR 5 / M5 / v0.5.0)

- **Milestone / Release:** M5 / v0.5.0 (Core loop on mocks + FRR 5 Web & Mobile handoffs)
- **Task IDs Covered:** QA-TC5, QA-RT5, FE-033, FE-052..FE-056, FE-068, FE-069, FE-071..FE-073, FE-078, P4-J1..J4, P4-K1..K3, P4-L1, P5-O1, P5-O2, P5-O4, P5-N2, MB-P56
- **Governing Contracts:** CT-01 (v1.6), CT-05 (v1.0), CT-06 (v1.0), CT-07 (v1.2), CT-10, CT-12 (v1.2), CT-14, CT-17, CT-22, role-matrix.md (v1.2)
- **Target Suites:** `FT-08.md` (26 TCs), `FT-09.md` (26 TCs), plus Sprint 2-4 regression suites (`FT-01`..`FT-07`, `QA-AI2`, `QA-AI3`)

---

## 1. Pre-Execution Environment Checklist

1. Docker Compose stack running on target `release` branches: Laravel API (`http://localhost:8000`), MySQL 8, Redis (`127.0.0.1:6379`), Laravel Reverb WebSocket server, Vue 3 Web Frontend, and Stand-in / Real AI Workers (`queue:part1`, `queue:part2`, `queue:baplie`, `queue:validation`, `queue:ai-results`).
2. Seeded Damietta reference data (`QA-AI3` / `reference-seed.json` v1.2) and active test accounts for:
   - `PORT_GM` (Port General Manager / Admin)
   - `PORT_STAFF` (Harbour Operations Officer)
   - `TUG_MANAGER`, `TUG_OFFICER`, `TUG_MASTER`
   - `PILOTAGE_MANAGER`, `PILOTAGE_OFFICER`, `MARINE_PILOT`
   - `TERMINAL_ADMIN` (Terminal 1 & Terminal 2), `TERMINAL_OFFICER` (Terminal 1 & Terminal 2), `TERMINAL_SUPERVISOR` (Terminal 1)
3. Automated pre-check executed:
   - `python -B PortHub/contracts/qa/automation/test_api_sprint5.py --base-url http://localhost:8000`
   - `python -B PortHub/contracts/qa/automation/test_ai_runtime_contracts.py`

---

## 2. Part A: FRR 5 Web UI Verification (Master Data, Requests, BAPLIE & Live SSE)

### Procedure W5-01: Tugboat Fleet & Tug Master Management (`P-45` FE-068, `P-46` FE-069)
- **Role:** `TUG_MANAGER`
- **Steps:**
  1. Open `P-45` Tugboat Fleet; create a tugboat with valid bollard pull and transition status `AVAILABLE -> MAINTENANCE -> AVAILABLE`.
  2. Open `P-46` Tug Master Management; assign a `TUG_MASTER` to the tugboat (1-to-1 binding) and attempt assigning a second `TUG_MASTER` to the same tugboat.
  3. Add shift schedule entries and verify past-date rejection (`errors.schedules.past_date`).
- **Pass Criteria:** Status updates succeed with OCC version handling; double-assignment refused cleanly (`errors.tug_masters.tug_taken`); setting tug to `MAINTENANCE` atomically unbinds the assigned tug master.
- **Required Evidence:** Screenshots of `P-45` table, `P-46` assignment conflict message, and shift schedule view.

### Procedure W5-02: Container Terminal Equipment, Productivity Profile & Yard Structure (`P-48` FE-071/FE-073, `P-49` FE-072)
- **Role:** `TERMINAL_ADMIN` (Terminal 1) and `TERMINAL_ADMIN` (Terminal 2)
- **Steps:**
  1. Open `P-48` CT Equipment and Cranes; add a quay crane with `TWIN_LIFT` capability.
  2. Switch to the **Terminal Productivity Profile** tab (`FE-073`) on `P-48`; create a valid profile and verify overlapping effective dates are rejected with inline validation error.
  3. Open `P-49` Container Yard Structure; create a Reefer zone and a Dangerous Goods zone (allowed IMDG classes), then block/unblock a yard slot.
  4. Sign in as Terminal 2 `TERMINAL_ADMIN` and attempt to open Terminal 1 equipment/yard URLs directly.
- **Pass Criteria:** All Terminal 1 mutations persist; Terminal 2 user receives HTTP 403 / access-denied banner with zero Terminal 1 data leakage.
- **Required Evidence:** Screenshots of `P-48` (equipment + productivity tab), `P-49` yard block/slot layout, and cross-terminal 403 block.

### Procedure W5-03: Port Shifts Settings Tab (`P-62` FE-078)
- **Role:** `PORT_GM`
- **Steps:**
  1. Open `P-62` Operational Settings -> **Port Shifts** tab (`FE-078`).
  2. Add a back-to-back shift (allowed) and attempt to add an overlapping active shift (rejected with `errors.port_shifts.overlap`).
  3. Attempt to edit or deactivate a shift referenced by a future schedule (`errors.port_shifts.in_use` 409).
- **Pass Criteria:** Back-to-back shift saved; overlapping shift blocked with 422; in-use shift protected with 409.
- **Required Evidence:** Screenshots of saved shift list and validation/conflict alerts.

### Procedure W5-04: Berthing Requests List, Create/Edit & Review Decisions (`P-34` FE-054, `P-35` FE-055, `P-36` FE-056)
- **Role:** `PORT_STAFF`
- **Steps:**
  1. Open `P-35` Berthing Request Form; create a request for container vessel IMO `9234563` with valid `call_sign`, `carrier_voyage_number`, ETA, and arrival draft.
  2. Verify request appears on `P-34` Berthing Requests list and test filters by status, vessel, terminal, and ETA.
  3. Open `P-36` Request Details; execute `Return for Revision` (`NEEDS_REVISION`) with reason -> edit and `Resubmit` -> execute `Preliminary Approval` (`PRELIMINARY_APPROVED`).
  4. Verify `Cancel` is available before Preliminary Approval and hidden/refused after.
  5. Record `Customs Approval` (`CUSTOMS_APPROVED`) once a valid ACTIVE BAPLIE manifest is linked (`P3-H8` gate).
- **Pass Criteria:** All SM-4 transitions persist with status history entries and OCC refresh; Customs Approval blocked if container vessel lacks an ACTIVE parsed BAPLIE manifest.
- **Required Evidence:** Screenshots of `P-34` filtered list, `P-35` form, and `P-36` timeline reaching `CUSTOMS_APPROVED`.

### Procedure W5-05: BAPLIE Files Lifecycle & Vessel Particulars Edit (`P-31` FE-052, `P-33` FE-053)
- **Role:** `PORT_STAFF`
- **Steps:**
  1. Open `P-31` BAPLIE Files; upload `01_valid_standard_discharge.edi` (D.95B) -> verify `PARSED` / `ACTIVE`.
  2. Re-upload `05_duplicate_payload_sample.edi` (identical SHA-256) -> verify HTTP 409 duplicate alert.
  3. Upload `04_semantic_quarantine_missing_iso.edi` -> verify `QUARANTINED` badge and field-level diagnostics; apply staged correction and re-validate.
  4. Upload `06_unsupported_version_d17a.edi` -> verify `FAILED` with CT-12 UNH unsupported version error.
  5. Withdraw an unused `ACTIVE` file (`WITHDRAWN`) and confirm withdrawal of a file used by a confirmed plan is blocked with HTTP 409.
  6. Open `P-33` Vessel and Cargo Data; edit vessel particulars (e.g. `net_tonnage`, `moulded_depth`) and verify persistence.
- **Pass Criteria:** Every parse outcome (`PARSED`, `QUARANTINED`, `FAILED`) and file state (`STAGED`, `ACTIVE`, `REPLACED`, `WITHDRAWN`) renders accurately; `P-33` edits save with OCC check.
- **Required Evidence:** Screenshots of `P-31` diagnostics panel, 409 duplicate toast, and `P-33` vessel details.

### Procedure W5-06: Live SSE Client & Event Map (`FE-033` / `GET /api/v1/events`)
- **Roles:** `PORT_STAFF` (Tab 1), `TERMINAL_OFFICER` Terminal 1 (Tab 2), `TERMINAL_OFFICER` Terminal 2 (Tab 3)
- **Steps:**
  1. Open DevTools Network tab (`EventStream`) in all 3 browser sessions.
  2. Trigger a BAPLIE parse completion, Entry Window completion, Recommendation generation, and Plan Confirmation for a Terminal 1 request.
  3. Disconnect network briefly (> 5s) and reconnect -> verify automatic `EventSource` reconnect with `Last-Event-ID` (and `RESYNC` handling on stale ID).
- **Pass Criteria:** Events arrive within 5 seconds post-commit; `BAPLIE_PARSED`, `ENTRY_WINDOW_READY`, `RECOMMENDATION_READY` appear ONLY in Tab 1 (`PORT_STAFF`); `PLAN_CONFIRMED` appears in Tab 1 and Tab 2 and NEVER in Tab 3 (Terminal 2 isolation).
- **Required Evidence:** DevTools EventStream frame captures from all 3 sessions.

---

## 3. Part B: Core Loop Verification (Part 1 Completion & Part 2 Operational Plans)

### Procedure C5-01: Entry Window Review, Reject/Recompute, Confirm & Reopen (`P4-J1`..`P4-J4`)
- **Role:** `PORT_STAFF`
- **Steps:**
  1. Inspect Part 1 result (`P4-J1`): confirm feasible windows, blocked periods, forecast source, and data age display.
  2. Reject all windows and trigger manual recompute (`P4-J4`); verify request stays `CUSTOMS_APPROVED`.
  3. Confirm a feasible window (`P4-J3`) -> verify `ENTRY_WINDOW_CONFIRMED` and `C-02` job enqueued in `queue:part2`.
  4. Reopen the entry window before plan confirmation -> verify return to `CUSTOMS_APPROVED` and pending recommendation `INVALIDATED`.
- **Pass Criteria:** All transitions obey SM-4; reopening after `PLAN_CONFIRMED` is refused with HTTP 409 `CONFLICT`.
- **Required Evidence:** API responses / UI timeline screenshots and Redis `queue:part2` envelope log.

### Procedure C5-02: Part 2 Recommendation Review, FIFO Fallback Flag, Override & Regeneration (`P4-K1`..`P4-K3`)
- **Role:** `PORT_STAFF` (and negative check with `PILOTAGE_MANAGER`)
- **Steps:**
  1. Open generated recommendation (`P4-K2`): verify ranked options, berth/pilot/tug schedule, P50/P90 service time, template rationale, and `recommendation_reviews` record.
  2. Trigger a simulated solver timeout to verify `FIFO_FALLBACK` (`source = FIFO`) clearly displays a fallback/suboptimal warning while still requiring human confirmation.
  3. Trigger an infeasible scenario to verify `NO_FEASIBLE_PLAN` keeps request in `ENTRY_WINDOW_CONFIRMED` and lists binding constraints.
  4. Test manual override with an unsafe berth (LOA exceeded) -> verify HTTP 422 structured violation; test manual regenerate (`C-02 MANUAL`) before confirmation -> verify prior recommendation marked `REPLACED`.
- **Pass Criteria:** No recommendation is ever auto-confirmed; unsafe overrides rejected; unauthorized role receives HTTP 403.
- **Required Evidence:** Screenshots of ranked options, FIFO warning badge, 422 violation message, and DB `recommendations` versions.

### Procedure C5-03: Atomic Plan Confirmation, Concurrent 409 Clash & Plan Cancellation (`P4-L1`)
- **Roles:** Two concurrent `PORT_STAFF` sessions + `PORT_GM`
- **Steps:**
  1. Open two requests whose Option 1 recommendations overlap on Berth B-05; click Confirm simultaneously in both sessions.
  2. Verify exactly ONE session confirms (`PLAN_CONFIRMED`, all `plan_components` `RESERVED`) and the other receives HTTP 409 `CONFLICT` with zero partial DB reservations.
  3. Cancel an unstarted confirmed plan as `PORT_STAFF` -> verify `PLAN_CANCELLED` and all `plan_components` become `RELEASED`.
  4. Start one execution component on another confirmed plan; verify `PORT_STAFF` cancellation is blocked (409), while `PORT_GM` (`plans.safety-exception`) succeeds with mandatory reason and `SAFETY_EXCEPTION` audit log.
  5. Switch `license_states.mode = READ_ONLY` -> verify plan confirmation returns HTTP 423 `LICENSE_READ_ONLY`.
- **Pass Criteria:** Zero double-bookings, zero orphaned overrides, atomic reservation release, and strict `PORT_GM` safety-exception boundary.
- **Required Evidence:** Concurrent HTTP status logs, DB `plan_components` reservation states, and `audit_logs` `SAFETY_EXCEPTION` row.

---

## 4. Part C: Mobile Tablet Offline Outbox, Batch Sync & Reverb Realtime (`P-56` MB-P56, P5-O1/O2/O4, P5-N2)

### Procedure M5-01: Offline Task Capture, Outbox Lifecycle & Crash Recovery (`P-56`)
- **Role:** `MARINE_PILOT` on Android/iOS tablet
- **Steps:**
  1. Sign in online (`P-52`), verify initial `GET /api/v1/sync/changes` populates assigned tasks and stores `sync_token`.
  2. Enable Airplane Mode; tap `Acknowledge` and mark task `In progress` (`STARTED`) -> open `P-56` Sync Status and verify 2 `PENDING` rows with UUID `client_event_id` values.
  3. Simulate force-kill mid-send (while a row is `SENDING`), relaunch tablet app -> verify cold-start recovery resets stale `SENDING` to `PENDING`.
  4. Restore connectivity -> verify automatic flush sends batch to `POST /api/v1/sync/events`, both events transition to `DONE`, and identical `client_event_id` is reused on any retry (`DUPLICATE -> DONE`).
- **Pass Criteria:** Zero lost events, zero stuck `SENDING` rows, zero duplicate server rows in `actual_status_updates`.
- **Required Evidence:** `P-56` screenshots (offline `PENDING`, post-sync `DONE`) and server `actual_status_updates` row.

### Procedure M5-02: Monotonic Rejection, Clock Skew > 5 min, READ_ONLY Exemption & HTTP 426 (`P-56`)
- **Role:** `MARINE_PILOT` / `TUG_MASTER` / `TERMINAL_SUPERVISOR`
- **Steps:**
  1. Submit a regressive transition (`DONE -> STARTED`) offline -> reconnect -> verify `P-56` marks row `REJECTED` with `ILLEGAL_TRANSITION` reason, stops retrying, and server logs `deviation_logs` (`STATE_MISMATCH`).
  2. Offset device clock by +8 minutes, submit valid `STARTED -> DONE` -> verify event returns `APPLIED` and DB sets `clock_skew_suspect = 1` (DEC-44).
  3. Set `license_states.mode = READ_ONLY` -> submit valid `STATUS_UPDATE` and `ACKNOWLEDGE` -> verify HTTP 200 `APPLIED` (NOT HTTP 423).
  4. Set `min_app_version` higher than installed build -> trigger sync -> verify HTTP 426 `APP_UPDATE_REQUIRED` locks sync while keeping Outbox `PENDING` rows intact.
  5. Complete the final component on a confirmed plan -> verify `operational_plans.status = COMPLETED` and `berthing_requests.status = COMPLETED`.
- **Pass Criteria:** All 5 edge rules enforce exact CT-07 v1.2 behavior.
- **Required Evidence:** `P-56` rejection screenshot, SQL `clock_skew_suspect = 1` and `COMPLETED` status proof, and HTTP 426 banner screenshot.

### Procedure M5-03: Multi-User Isolation, 30-Day Purge & Server Event History (`P-56`, `P-58`)
- **Roles:** Pilot A and Pilot B on the same tablet
- **Steps:**
  1. Queue 1 `PENDING` event as Pilot A, revoke Pilot A's token (`401`) -> verify sync pauses and event remains in Outbox.
  2. Sign in as Pilot B on the same device -> verify Pilot A's event is NOT shown on `P-56` and NOT sent under Pilot B's token.
  3. Sign back in as Pilot A -> verify pending event flushes immediately.
  4. Open historical period (> 30 days) on `P-56` -> verify `GET /api/v1/sync/events?from=&to=` fetches Pilot A's server history (<= 31-day window) with zero Pilot B events.
- **Pass Criteria:** Strict `(port_public_id, user_id)` isolation and CT-07 v1.2 event history scoping.
- **Required Evidence:** Network trace and `P-56` history screen capture.

### Procedure M5-04: Reverb Private WebSocket Channel & Reconnect Catch-Up (`P5-N2`, CT-06)
- **Role:** `MARINE_PILOT`
- **Steps:**
  1. Confirm tablet authorizes `private-user.{user_id}` via `POST /api/v1/broadcasting/auth` (HTTP 200).
  2. Attempt subscribing to another user's channel or using a revoked device -> verify HTTP 403 `FORBIDDEN`.
  3. Assign a new task from web -> verify tablet receives `TASK_UPDATED` and `NOTIFICATION_CREATED` post-commit and refreshes via `GET /api/v1/sync/changes`.
  4. Drop Wi-Fi for 30s while task time is edited on web, then restore Wi-Fi -> verify automatic `GET /api/v1/sync/changes` catch-up upon Reverb reconnect.
- **Pass Criteria:** Private channel isolation enforced; missed updates recovered cleanly on reconnect; notification stays unacknowledged until explicit `ACKNOWLEDGE`.
- **Required Evidence:** Reverb WebSocket frame capture and reconnect HTTP log.

---

## 5. QA-RT5 Release Sign-Off Matrix (Template)

| Check Area | Procedure / Script | Pass / Fail / Blocked | Blocker Count | Evidence Reference |
| :--- | :--- | :---: | :---: | :--- |
| Automated Sprint 5 Suite (`FT-08`, `FT-09`) | `test_api_sprint5.py` | [ ] | 0 | |
| Automated AI Runtime Contracts (`FT-01`) | `test_ai_runtime_contracts.py` | [ ] | 0 | |
| Regression Suite (`FT-01`..`FT-07`, `QA-AI2`, `QA-AI3`) | `run_combined_release_s2_s3.py` + `test_api_sprint4.py` | [ ] | 0 | |
| FRR 5 Web UI (`W5-01`..`W5-06`) | Manual Browser Walkthrough | [ ] | 0 | |
| Core Loop Part 1 & Part 2 (`C5-01`..`C5-03`) | API + Queue + Concurrency Check | [ ] | 0 | |
| Mobile Outbox, Sync & Reverb (`M5-01`..`M5-04`) | Tablet Walkthrough (`P-56`) | [ ] | 0 | |
| Final `v0.5.0` Release Report | `contracts/qa/reports/release-report-v0.5.0.md` | [ ] | 0 | |

- **QA Lead Sign-off:** Ma7moudWageeh
- **Date:** YYYY-MM-DD
- **Verdict:** PASS / PASS WITH NOTES / FAIL
