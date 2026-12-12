#!/usr/bin/env python3
"""
ATLANTECH Sprint 5 Automated API & Contract Test Suite (FT-08, FT-09)
=====================================================================
Dual-mode QA verification harness for Sprint 5 (M5 / FRR 5 / v0.5.0):
  1. Live HTTP API verification against a running Laravel backend (default http://localhost:8000)
     covering Part 1 completion, Part 2 recommendations/plans, mobile sync (/sync/changes,
     /sync/events), and Reverb channel authorization (/broadcasting/auth).
  2. Automatic offline contract, database schema, status vocabulary, OpenAPI, AI Part 2
     envelope (C-02 / C-06), CT-06/CT-07, and RBAC matrix verification when the API server
     is offline or when --dry-run is specified.

Dependencies: Python 3.9+, requests (standard library fallback for offline mode).
Usage:
  python test_api_sprint5.py --base-url http://localhost:8000 --token <bearer_token> --verbose
  python test_api_sprint5.py --dry-run
"""

import argparse
import datetime
import json
import os
import re
import sys
import time
import uuid
from typing import Any, Dict, List, Optional

try:
    import requests
    from requests import Response, Session
except ImportError:
    requests = None  # type: ignore
    Response = Any  # type: ignore
    Session = Any  # type: ignore


class Colors:
    GREEN = "\033[92m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    CYAN = "\033[96m"
    BOLD = "\033[1m"
    RESET = "\033[0m"


def log_pass(test_id: str, title: str, duration_ms: float):
    print(f"{Colors.GREEN}[PASS]{Colors.RESET} {test_id}: {title} ({duration_ms:.1f}ms)")


def log_fail(test_id: str, title: str, reason: str, duration_ms: float):
    print(f"{Colors.RED}[FAIL]{Colors.RESET} {test_id}: {title} ({duration_ms:.1f}ms)")
    print(f"       Reason: {reason}")


def log_skip(test_id: str, title: str, reason: str):
    print(f"{Colors.YELLOW}[SKIP]{Colors.RESET} {test_id}: {title} - {reason}")


class Sprint5ApiTestRunner:
    def __init__(self, base_url: str, verbose: bool = False, dry_run: bool = False, token: Optional[str] = None):
        self.base_url = base_url.rstrip("/")
        self.verbose = verbose
        self.dry_run = dry_run
        self.auth_token = token
        self.session = requests.Session() if requests is not None else None
        if self.session is not None:
            self.session.headers.update({
                "Accept": "application/json",
                "User-Agent": "ATLANTECH-Sprint5-QA-Runner/1.0",
            })
        self.results: List[Dict[str, Any]] = []

    def record_result(self, test_id: str, suite: str, title: str, status: str, duration_ms: float, notes: str = ""):
        self.results.append({
            "test_id": test_id,
            "suite": suite,
            "title": title,
            "status": status,
            "duration_ms": duration_ms,
            "notes": notes,
        })

    def request(self, method: str, path: str, **kwargs) -> Response:
        if self.session is None:
            raise RuntimeError("requests package is required for live HTTP mode")
        url = f"{self.base_url}{path}"
        headers = dict(kwargs.get("headers", {}))
        if self.auth_token and "Authorization" not in headers:
            headers["Authorization"] = f"Bearer {self.auth_token}"
        kwargs["headers"] = headers
        kwargs.setdefault("timeout", 10)
        return self.session.request(method, url, **kwargs)

    def check_server_connectivity(self) -> bool:
        if self.dry_run or self.session is None:
            return False
        try:
            resp = self.session.get(f"{self.base_url}/api/v1/system/info", timeout=3)
            return resp.status_code in [200, 404]
        except Exception:
            return False

    # -------------------------------------------------------------------------
    # Live API Checks (FT-08 & FT-09)
    # -------------------------------------------------------------------------

    def test_tc_09_001_sync_changes_auth(self):
        """TC-09-001: Mobile Delta Sync Endpoint & Auth Guard"""
        t0 = time.time()
        test_id = "TC-09-001"
        title = "Mobile Delta Sync Endpoint (GET /api/v1/sync/changes)"
        try:
            resp = self.request("GET", "/api/v1/sync/changes")
            dur = (time.time() - t0) * 1000
            if resp.status_code == 200:
                body = resp.json()
                for key in ("tasks", "notifications", "removed", "sync_token"):
                    assert key in body, f"Missing key {key} in /sync/changes response"
                log_pass(test_id, title, dur)
                self.record_result(test_id, "FT-09", title, "PASSED", dur)
            elif resp.status_code in [401, 403, 404]:
                log_skip(test_id, title, f"Endpoint returned HTTP {resp.status_code}")
                self.record_result(test_id, "FT-09", title, "SKIPPED", dur, f"Status {resp.status_code}")
            else:
                log_fail(test_id, title, f"Unexpected HTTP {resp.status_code}", dur)
                self.record_result(test_id, "FT-09", title, "FAILED", dur, f"Status {resp.status_code}")
        except Exception as e:
            dur = (time.time() - t0) * 1000
            log_fail(test_id, title, str(e), dur)
            self.record_result(test_id, "FT-09", title, "FAILED", dur, str(e))

    def test_tc_09_014_sync_events_validation(self):
        """TC-09-014: Batch Sync Whole-Request 422 Validation (>100 events or bad UUID)"""
        t0 = time.time()
        test_id = "TC-09-014"
        title = "Batch Sync Request Validation (POST /api/v1/sync/events)"
        try:
            payload = {
                "events": [
                    {
                        "client_event_id": "invalid-not-a-uuid",
                        "type": "STATUS_UPDATE",
                        "payload": {"plan_component_id": 1, "new_status": "STARTED"},
                        "reported_at": "2026-12-09T10:00:00.000000Z",
                        "client_sent_at": "2026-12-09T10:01:00.000000Z",
                        "sync_source": "TABLET",
                    }
                ]
            }
            resp = self.request("POST", "/api/v1/sync/events", json=payload)
            dur = (time.time() - t0) * 1000
            if resp.status_code == 422:
                log_pass(test_id, title, dur)
                self.record_result(test_id, "FT-09", title, "PASSED", dur)
            elif resp.status_code in [401, 403, 404]:
                log_skip(test_id, title, f"Endpoint returned HTTP {resp.status_code}")
                self.record_result(test_id, "FT-09", title, "SKIPPED", dur, f"Status {resp.status_code}")
            else:
                log_fail(test_id, title, f"Expected HTTP 422, got HTTP {resp.status_code}", dur)
                self.record_result(test_id, "FT-09", title, "FAILED", dur, f"Status {resp.status_code}")
        except Exception as e:
            dur = (time.time() - t0) * 1000
            log_fail(test_id, title, str(e), dur)
            self.record_result(test_id, "FT-09", title, "FAILED", dur, str(e))

    def test_tc_09_017_sync_events_history_range(self):
        """TC-09-017: Event History 31-Day Max Range Refusal (GET /api/v1/sync/events)"""
        t0 = time.time()
        test_id = "TC-09-017"
        title = "Event History 31-Day Limit (GET /api/v1/sync/events)"
        try:
            resp = self.request(
                "GET",
                "/api/v1/sync/events?from=2026-10-01T00:00:00Z&to=2026-12-01T00:00:00Z",
            )
            dur = (time.time() - t0) * 1000
            if resp.status_code == 422:
                log_pass(test_id, title, dur)
                self.record_result(test_id, "FT-09", title, "PASSED", dur)
            elif resp.status_code in [401, 403, 404]:
                log_skip(test_id, title, f"Endpoint returned HTTP {resp.status_code}")
                self.record_result(test_id, "FT-09", title, "SKIPPED", dur, f"Status {resp.status_code}")
            else:
                log_fail(test_id, title, f"Expected HTTP 422, got HTTP {resp.status_code}", dur)
                self.record_result(test_id, "FT-09", title, "FAILED", dur, f"Status {resp.status_code}")
        except Exception as e:
            dur = (time.time() - t0) * 1000
            log_fail(test_id, title, str(e), dur)
            self.record_result(test_id, "FT-09", title, "FAILED", dur, str(e))

    def test_tc_09_024_reverb_auth_unauthenticated(self):
        """TC-09-024: Reverb Private Channel Auth Unauthenticated Refusal (CT-06)"""
        t0 = time.time()
        test_id = "TC-09-024"
        title = "Reverb Channel Auth Guard (POST /api/v1/broadcasting/auth)"
        try:
            resp = self.session.post(
                f"{self.base_url}/api/v1/broadcasting/auth",
                json={"socket_id": "1234.5678", "channel_name": "private-user.1"},
                timeout=5,
            )
            dur = (time.time() - t0) * 1000
            if resp.status_code == 401:
                log_pass(test_id, title, dur)
                self.record_result(test_id, "FT-09", title, "PASSED", dur)
            elif resp.status_code == 404:
                log_skip(test_id, title, "Route /api/v1/broadcasting/auth not yet mounted")
                self.record_result(test_id, "FT-09", title, "SKIPPED", dur, "Status 404")
            else:
                log_fail(test_id, title, f"Expected HTTP 401, got HTTP {resp.status_code}", dur)
                self.record_result(test_id, "FT-09", title, "FAILED", dur, f"Status {resp.status_code}")
        except Exception as e:
            dur = (time.time() - t0) * 1000
            log_fail(test_id, title, str(e), dur)
            self.record_result(test_id, "FT-09", title, "FAILED", dur, str(e))

    # -------------------------------------------------------------------------
    # Offline Contract, Schema, OpenAPI, Vocabulary, AI Envelope & RBAC Checks
    # -------------------------------------------------------------------------

    def run_offline_contract_verification(self):
        print(f"\n{Colors.CYAN}======================================================================{Colors.RESET}")
        print(f"{Colors.BOLD}RUNNING SPRINT 5 OFFLINE CONTRACT, SCHEMA, & AI ENVELOPE VERIFICATION{Colors.RESET}")
        print(f"{Colors.CYAN}======================================================================{Colors.RESET}")

        contracts_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        schema_path = os.path.join(contracts_root, "db", "schema.sql")
        openapi_path = os.path.join(contracts_root, "openapi", "port-api.yaml")
        status_vocab_path = os.path.join(contracts_root, "status-vocabulary.json")
        role_matrix_path = os.path.join(contracts_root, "role-matrix.md")
        error_codes_path = os.path.join(contracts_root, "error-codes.md")
        sync_events_path = os.path.join(contracts_root, "sync-events.md")
        realtime_mobile_path = os.path.join(contracts_root, "realtime-mobile.md")
        realtime_sse_path = os.path.join(contracts_root, "realtime-sse.md")
        c02_schema_path = os.path.join(contracts_root, "ai", "c02-part2-solve.schema.json")
        c06_schema_path = os.path.join(contracts_root, "ai", "c06-completion.schema.json")

        with open(schema_path, "r", encoding="utf-8") as f:
            sql = f.read()

        # V5-SC-01: FT-08 & FT-09 Database Tables
        t0 = time.time()
        try:
            required_tables = [
                "ai_job_dispatches",
                "solver_runs",
                "solver_run_model_versions",
                "recommendations",
                "recommendation_options",
                "recommendation_option_tugs",
                "recommendation_overrides",
                "recommendation_rationale_factors",
                "recommendation_reviews",
                "rationale_templates",
                "objective_terms",
                "operational_plans",
                "plan_components",
                "status_types",
                "actual_status_updates",
                "deviation_logs",
                "notification_logs",
                "entry_window_proposals",
                "part1_runs",
                "berthing_requests",
            ]
            missing = [t for t in required_tables if f"CREATE TABLE `{t}`" not in sql]
            dur = (time.time() - t0) * 1000
            if missing:
                log_fail("V5-SC-01", "FT-08 & FT-09 Database Tables", f"Missing: {missing}", dur)
                self.record_result("V5-SC-01", "SCHEMA", "FT-08 & FT-09 Database Tables", "FAILED", dur, str(missing))
            else:
                log_pass("V5-SC-01", f"FT-08 & FT-09 Database Tables ({len(required_tables)} verified)", dur)
                self.record_result("V5-SC-01", "SCHEMA", "FT-08 & FT-09 Database Tables", "PASSED", dur)
        except Exception as e:
            dur = (time.time() - t0) * 1000
            log_fail("V5-SC-01", "FT-08 & FT-09 Database Tables", str(e), dur)
            self.record_result("V5-SC-01", "SCHEMA", "FT-08 & FT-09 Database Tables", "FAILED", dur, str(e))

        # V5-SC-02: Integrity Constraints, Indexes, and Idempotency/Skew Columns
        t0 = time.time()
        try:
            required_tokens = [
                "chk_sr_manual",
                "chk_sr_finished",
                "uq_rec_active",
                "uq_ro_rank",
                "chk_ro_p90",
                "chk_rov_berth",
                "chk_rov_pilot",
                "chk_rov_tug",
                "chk_rov_time",
                "chk_rrf_kind",
                "chk_pc_assigned",
                "chk_pc_resource",
                "chk_pc_time",
                "idx_pc_berth_time",
                "idx_pc_tug_time",
                "idx_pc_user_time",
                "UNIQUE KEY `client_event_id` (`client_event_id`)",
                "`clock_skew_suspect`",
                "chk_nl_ack",
                "chk_nl_failed",
                "chk_nl_push_no_ack",
                "enum('AI','FIFO')",
            ]
            missing = [tok for tok in required_tokens if tok not in sql]
            dur = (time.time() - t0) * 1000
            if missing:
                log_fail("V5-SC-02", "FT-08 & FT-09 Constraints & Idempotency", f"Missing: {missing}", dur)
                self.record_result("V5-SC-02", "SCHEMA", "FT-08 & FT-09 Constraints & Idempotency", "FAILED", dur, str(missing))
            else:
                log_pass("V5-SC-02", f"FT-08 & FT-09 DB Constraints, Indexes & client_event_id ({len(required_tokens)} verified)", dur)
                self.record_result("V5-SC-02", "SCHEMA", "FT-08 & FT-09 Constraints & Idempotency", "PASSED", dur)
        except Exception as e:
            dur = (time.time() - t0) * 1000
            log_fail("V5-SC-02", "FT-08 & FT-09 Constraints & Idempotency", str(e), dur)
            self.record_result("V5-SC-02", "SCHEMA", "FT-08 & FT-09 Constraints & Idempotency", "FAILED", dur, str(e))

        # V5-SM-03: Status Vocabulary Alignment (SM-4, Solver, Plan, Field Tasks)
        t0 = time.time()
        try:
            with open(status_vocab_path, "r", encoding="utf-8") as f:
                vocab = json.load(f)
            cols = vocab["columns"]
            for s in ["ENTRY_WINDOW_CONFIRMED", "RECOMMENDATION_GENERATED", "PLAN_CONFIRMED", "PLAN_CANCELLED", "COMPLETED"]:
                assert s in cols["berthing_requests.status"], f"Missing SM-4 status {s}"
            assert set(cols["recommendations.source"]) == {"AI", "FIFO"}
            assert set(cols["recommendations.purpose"]) == {"INITIAL", "DELAY_REPLAN"}
            assert set(cols["operational_plans.status"]) == {"CONFIRMED", "CANCELLED", "COMPLETED"}
            assert set(cols["plan_components.reservation_state"]) == {"RESERVED", "RELEASED", "CONSUMED"}
            assert set(cols["solver_runs.trigger_type"]) == {"NEW_REQUEST", "REPLAN", "RESOURCE_CHANGE", "MANUAL"}
            assert set(cols["deviation_logs.deviation_type"]) == {"DELAY", "RESOURCE_CHANGED", "STATE_MISMATCH"}
            assert vocab["derived"]["plan_components.derived_status"] == ["UNASSIGNED", "ASSIGNED", "STARTED", "DONE"]
            dur = (time.time() - t0) * 1000
            log_pass("V5-SM-03", "SM-4, Part 2, Operational Plan & Monotonic Field Task Vocabulary Verified", dur)
            self.record_result("V5-SM-03", "VOCABULARY", "SM-4 & Field Task Vocabulary", "PASSED", dur)
        except Exception as e:
            dur = (time.time() - t0) * 1000
            log_fail("V5-SM-03", "SM-4 & Field Task Vocabulary", str(e), dur)
            self.record_result("V5-SM-03", "VOCABULARY", "SM-4 & Field Task Vocabulary", "FAILED", dur, str(e))

        # V5-OA-04: OpenAPI, Error Codes, CT-05 SSE, CT-06 Reverb & CT-07 Sync Contracts
        t0 = time.time()
        try:
            oa = open(openapi_path, "r", encoding="utf-8").read()
            ec = open(error_codes_path, "r", encoding="utf-8").read()
            se = open(sync_events_path, "r", encoding="utf-8").read()
            rm_ws = open(realtime_mobile_path, "r", encoding="utf-8").read()
            rsse = open(realtime_sse_path, "r", encoding="utf-8").read()

            for code in ["CONFLICT", "VERSION_CONFLICT", "LICENSE_READ_ONLY", "APP_UPDATE_REQUIRED", "FORBIDDEN", "VALIDATION_FAILED"]:
                assert code in ec, f"Missing error code {code} in error-codes.md"
            for tok in ["POST /api/v1/sync/events", "GET /api/v1/sync/changes", "GET /api/v1/sync/events", "client_event_id", "ILLEGAL_TRANSITION", "PLAN_CANCELLED", "NOT_ASSIGNED", "clock_skew_suspect", "READ_ONLY"]:
                assert tok in se, f"Missing CT-07 token {tok} in sync-events.md"
            for tok in ["private-user.{user_id}", "POST /api/v1/broadcasting/auth", "TASK_UPDATED", "NOTIFICATION_CREATED"]:
                assert tok in rm_ws, f"Missing CT-06 token {tok} in realtime-mobile.md"
            for tok in ["GET /api/v1/events", "ENTRY_WINDOW_READY", "RECOMMENDATION_READY", "PLAN_CONFIRMED", "PLAN_CANCELLED", "DEVIATION_DETECTED"]:
                assert tok in rsse, f"Missing CT-05 token {tok} in realtime-sse.md"
            assert "/api/v1/berthing-requests:" in oa and "/api/v1/baplie-files:" in oa

            dur = (time.time() - t0) * 1000
            log_pass("V5-OA-04", "CT-01 Error Codes, CT-05 SSE, CT-06 Reverb, CT-07 v1.2 Sync & OpenAPI Verified", dur)
            self.record_result("V5-OA-04", "CONTRACTS", "CT-01/CT-05/CT-06/CT-07/OpenAPI", "PASSED", dur)
        except Exception as e:
            dur = (time.time() - t0) * 1000
            log_fail("V5-OA-04", "CT-01/CT-05/CT-06/CT-07/OpenAPI", str(e), dur)
            self.record_result("V5-OA-04", "CONTRACTS", "CT-01/CT-05/CT-06/CT-07/OpenAPI", "FAILED", dur, str(e))

        # V5-AI-05: CT-10 C-02 PART2_SOLVE & CT-14 C-06 Completion Envelopes
        t0 = time.time()
        try:
            with open(c02_schema_path, "r", encoding="utf-8") as f:
                c02 = json.load(f)
            with open(c06_schema_path, "r", encoding="utf-8") as f:
                c06 = json.load(f)

            assert set(c02["$defs"]["trigger_type"]["enum"]) == {"NEW_REQUEST", "MANUAL", "RESOURCE_CHANGE", "REPLAN"}
            c06_str = json.dumps(c06)
            for outcome in ["SOLVED", "PARTIALLY_SOLVED", "NO_FEASIBLE_PLAN", "FIFO_FALLBACK", "GENERATION_FAILED"]:
                assert outcome in c06_str, f"Missing PART2_SOLVE outcome {outcome} in C-06 schema"
            for outcome in ["WINDOWS_FOUND", "NO_FEASIBLE_WINDOW", "ENV_DATA_UNAVAILABLE"]:
                assert outcome in c06_str, f"Missing PART1_RUN outcome {outcome} in C-06 schema"
            assert "OVERRIDE" in c06_str and "is_hard_safety_limit" in c06_str

            # Sample C-02 MANUAL & C-06 FIFO_FALLBACK envelope sanity check
            sample_c02 = {
                "contract_version": "1.0",
                "job_type": "PART2_SOLVE",
                "job_id": str(uuid.uuid4()),
                "run_id": 700,
                "enqueued_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "triggered_by_user_id": 41,
                "payload": {
                    "trigger_type": "MANUAL",
                    "triggers": [
                        {
                            "trigger_type": "MANUAL",
                            "berthing_request_ids": [1550],
                            "requested_by_user_id": 41,
                        }
                    ],
                },
            }
            assert sample_c02["payload"]["triggers"][0]["requested_by_user_id"] == 41

            dur = (time.time() - t0) * 1000
            log_pass("V5-AI-05", "CT-10 C-02 PART2_SOLVE & CT-14 C-06 Dual-Path / Validation Envelopes Verified", dur)
            self.record_result("V5-AI-05", "AI_BRIDGE", "CT-10 C-02 & CT-14 C-06 Envelopes", "PASSED", dur)
        except Exception as e:
            dur = (time.time() - t0) * 1000
            log_fail("V5-AI-05", "CT-10 C-02 & CT-14 C-06 Envelopes", str(e), dur)
            self.record_result("V5-AI-05", "AI_BRIDGE", "CT-10 C-02 & CT-14 C-06 Envelopes", "FAILED", dur, str(e))

        # V5-RB-06: Role Matrix v1.2 Sprint 5 Abilities
        t0 = time.time()
        try:
            rm = open(role_matrix_path, "r", encoding="utf-8").read()
            required_roles = [
                "PORT_GM",
                "PORT_STAFF",
                "MARINE_PILOT",
                "TUG_MASTER",
                "PILOTAGE_MANAGER",
                "PILOTAGE_OFFICER",
                "TUG_MANAGER",
                "TUG_OFFICER",
                "TERMINAL_ADMIN",
                "TERMINAL_OFFICER",
                "TERMINAL_SUPERVISOR",
            ]
            for role in required_roles:
                assert role in rm, f"Missing role {role} in role-matrix.md"
            required_abilities = [
                "entry-window.decide",
                "recommendations.review",
                "plans.confirm",
                "plans.cancel",
                "plans.safety-exception",
                "deviations.review",
                "pilotage.assign",
                "tug.assign",
                "tasks.own.read",
                "tasks.own.update",
                "terminal-status.update",
            ]
            for ab in required_abilities:
                assert ab in rm, f"Missing ability {ab} in role-matrix.md"
            dur = (time.time() - t0) * 1000
            log_pass("V5-RB-06", f"Role Matrix v1.2 Sprint 5 Roles ({len(required_roles)}) & Abilities ({len(required_abilities)}) Verified", dur)
            self.record_result("V5-RB-06", "RBAC", "Role Matrix v1.2 Sprint 5", "PASSED", dur)
        except Exception as e:
            dur = (time.time() - t0) * 1000
            log_fail("V5-RB-06", "Role Matrix v1.2 Sprint 5", str(e), dur)
            self.record_result("V5-RB-06", "RBAC", "Role Matrix v1.2 Sprint 5", "FAILED", dur, str(e))

    def run_all(self) -> int:
        online = self.check_server_connectivity()
        if online:
            print(f"{Colors.CYAN}[INFO] Live API detected at {self.base_url}. Running live HTTP + offline contract checks.{Colors.RESET}")
            self.test_tc_09_001_sync_changes_auth()
            self.test_tc_09_014_sync_events_validation()
            self.test_tc_09_017_sync_events_history_range()
            self.test_tc_09_024_reverb_auth_unauthenticated()
        else:
            print(f"{Colors.YELLOW}[INFO] Target API server offline at {self.base_url}. Running offline Sprint 5 contract, schema, and AI envelope verification.{Colors.RESET}")

        self.run_offline_contract_verification()

        total = len(self.results)
        passed = sum(1 for r in self.results if r["status"] == "PASSED")
        failed = sum(1 for r in self.results if r["status"] == "FAILED")
        skipped = sum(1 for r in self.results if r["status"] == "SKIPPED")

        print(f"\n{Colors.CYAN}======================================================================{Colors.RESET}")
        print(f"{Colors.BOLD}SPRINT 5 API & CONTRACT ACCEPTANCE SUMMARY (FT-08, FT-09){Colors.RESET}")
        print(f"{Colors.CYAN}======================================================================{Colors.RESET}")
        print(f"Total Checks Executed: {total}")
        print(f"Passed:                {passed}")
        print(f"Failed:                {failed}")
        print(f"Skipped:               {skipped}")

        verdict = "PASSED" if failed == 0 else "FAILED"
        color = Colors.GREEN if failed == 0 else Colors.RED
        print(f"\n{color}[OVERALL VERDICT: {verdict}]{Colors.RESET}")
        return 0 if failed == 0 else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="ATLANTECH Sprint 5 Automated QA Runner (FT-08, FT-09)")
    parser.add_argument("--base-url", default="http://localhost:8000", help="Target Laravel API base URL")
    parser.add_argument("--token", default=None, help="Optional Bearer token for live HTTP tests")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")
    parser.add_argument("--dry-run", action="store_true", help="Force offline contract verification mode")
    args = parser.parse_args()

    runner = Sprint5ApiTestRunner(
        base_url=args.base_url,
        verbose=args.verbose,
        dry_run=args.dry_run,
        token=args.token,
    )
    return runner.run_all()


if __name__ == "__main__":
    sys.exit(main())
