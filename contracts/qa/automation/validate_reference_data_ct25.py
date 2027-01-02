#!/usr/bin/env python3
"""
ATLANTECH QA-AI3 Reference Data Validator (CT-25 Compliance)
Programmatically validates all CSV datasets under PortHub/contracts/ai/reference-data/
for provenance metadata, referential integrity, domain bounds, and topology scales.
"""

import csv
import hashlib
import os
import re
import sys
from typing import Dict, List, Tuple


class Colors:
    GREEN = "\033[92m"
    RED = "\033[91m"
    CYAN = "\033[96m"
    BOLD = "\033[1m"
    RESET = "\033[0m"


def get_reference_data_dir() -> str:
    # PortHub/contracts/qa/automation/validate_reference_data_ct25.py -> PortHub/contracts/ai/reference-data
    contracts_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(contracts_root, "ai", "reference-data")


def load_csv(path: str) -> Tuple[List[str], List[Dict[str, str]]]:
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        rows = list(reader)
    return headers, rows


def validate_all(ref_dir: str) -> Tuple[bool, List[Dict[str, object]], List[str]]:
    errors: List[str] = []
    summaries: List[Dict[str, object]] = []

    if not os.path.isdir(ref_dir):
        return False, [], [f"Reference data directory not found: {ref_dir}"]

    csv_files = sorted(f for f in os.listdir(ref_dir) if f.endswith(".csv"))
    expected_csvs = {
        "terminals-minimum.csv",
        "terminals-reference.csv",
        "berths-minimum.csv",
        "berths-reference.csv",
        "channels-minimum.csv",
        "channels-reference.csv",
        "channel-waypoints-minimum.csv",
        "channel-waypoints-reference.csv",
        "tugboats-minimum.csv",
        "tugboats-reference.csv",
        "pilot-rank-limits-minimum.csv",
        "pilot-rank-limits-reference.csv",
        "tide-constituents-minimum.csv",
        "tide-constituents-reference.csv",
        "safety-thresholds.csv",
    }
    missing = sorted(expected_csvs - set(csv_files))
    if missing:
        errors.append(f"Missing expected CT-25 CSV files: {missing}")

    dash_re = re.compile(r"[\u2013\u2014]")
    loaded: Dict[str, List[Dict[str, str]]] = {}

    for fn in csv_files:
        fp = os.path.join(ref_dir, fn)
        raw_bytes = open(fp, "rb").read()
        sha256 = hashlib.sha256(raw_bytes).hexdigest()
        text = raw_bytes.decode("utf-8", errors="replace")
        if dash_re.search(text):
            errors.append(f"{fn}: contains forbidden em/en dash character")

        headers, rows = load_csv(fp)
        loaded[fn] = rows

        if "source" not in headers or "is_synthetic" not in headers:
            errors.append(f"{fn}: missing mandatory CT-25 columns ('source', 'is_synthetic')")
            continue

        if len(rows) == 0:
            errors.append(f"{fn}: dataset must not be empty")

        pub_count = 0
        syn_count = 0
        for idx, row in enumerate(rows, start=2):
            src = (row.get("source") or "").strip()
            syn = (row.get("is_synthetic") or "").strip()
            if not src:
                errors.append(f"{fn} line {idx}: empty 'source' provenance")
            if syn not in ("true", "false"):
                errors.append(f"{fn} line {idx}: 'is_synthetic' must be lowercase 'true' or 'false', got '{syn}'")
            elif syn == "false":
                pub_count += 1
            else:
                syn_count += 1

        summaries.append({
            "file": fn,
            "rows": len(rows),
            "published": pub_count,
            "synthetic": syn_count,
            "sha256": sha256,
        })

    # Referential Integrity and Topology Checks
    def check_berth_pair(term_file: str, berth_file: str, exp_terms: int, exp_berths: int, label: str):
        terms = loaded.get(term_file, [])
        berths = loaded.get(berth_file, [])
        if len(terms) != exp_terms:
            errors.append(f"{label}: expected {exp_terms} terminals in {term_file}, found {len(terms)}")
        if len(berths) != exp_berths:
            errors.append(f"{label}: expected {exp_berths} berths in {berth_file}, found {len(berths)}")

        term_map = {t["terminal_code"]: t for t in terms}
        berth_counts_by_term: Dict[str, int] = {k: 0 for k in term_map}
        seen_berths = set()
        for idx, b in enumerate(berths, start=2):
            code = b["berth_code"]
            tc = b["terminal_code"]
            if code in seen_berths:
                errors.append(f"{berth_file} line {idx}: duplicate berth_code '{code}'")
            seen_berths.add(code)
            if tc not in term_map:
                errors.append(f"{berth_file} line {idx}: FK error - terminal_code '{tc}' missing in {term_file}")
            else:
                berth_counts_by_term[tc] += 1

            length_m = float(b["length_m"])
            depth_m = float(b["depth_m"])
            max_loa_m = float(b["max_loa_m"])
            max_draft_m = float(b["max_draft_m"])
            if length_m <= 0 or depth_m <= 0 or max_loa_m <= 0 or max_draft_m <= 0:
                errors.append(f"{berth_file} line {idx}: dimensions must be positive")
            if max_loa_m > length_m:
                errors.append(f"{berth_file} line {idx}: max_loa_m ({max_loa_m}) > length_m ({length_m}) violates chk_berth_loa_fits")
            if max_draft_m > depth_m:
                errors.append(f"{berth_file} line {idx}: max_draft_m ({max_draft_m}) > depth_m ({depth_m})")

        for tc, t_row in term_map.items():
            declared = int(t_row["berth_count"])
            actual = berth_counts_by_term.get(tc, 0)
            if declared != actual:
                errors.append(f"{term_file}: terminal '{tc}' declares berth_count={declared}, actual={actual}")

    check_berth_pair("terminals-minimum.csv", "berths-minimum.csv", 1, 5, "Minimum Scale")
    check_berth_pair("terminals-reference.csv", "berths-reference.csv", 8, 36, "Reference Scale (Damietta)")

    # Verify DCHC and Tahya Misr presence in reference terminals
    ref_term_text = " ".join(t.get("terminal_name", "") for t in loaded.get("terminals-reference.csv", []))
    if "DCHC" not in ref_term_text or "Tahya Misr" not in ref_term_text:
        errors.append("terminals-reference.csv: expected DCHC and Tahya Misr terminals")

    # Channel & Waypoint FK checks
    for ch_f, wp_f in [("channels-minimum.csv", "channel-waypoints-minimum.csv"), ("channels-reference.csv", "channel-waypoints-reference.csv")]:
        chs = loaded.get(ch_f, [])
        wps = loaded.get(wp_f, [])
        ch_codes = {c["channel_code"] for c in chs}
        for idx, c in enumerate(chs, start=2):
            if float(c["depth_m"]) <= 0 or float(c["width_m"]) <= 0 or float(c["speed_limit_knots"]) <= 0:
                errors.append(f"{ch_f} line {idx}: non-positive channel dimension")
            if c["depth_datum"] != "LAT":
                errors.append(f"{ch_f} line {idx}: depth_datum must be LAT")
        for idx, w in enumerate(wps, start=2):
            if w["channel_code"] not in ch_codes:
                errors.append(f"{wp_f} line {idx}: unknown channel_code '{w['channel_code']}'")
            lat = float(w["latitude"])
            lon = float(w["longitude"])
            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                errors.append(f"{wp_f} line {idx}: coordinate out of bounds")

    # Tugboats check
    for tug_f in ["tugboats-minimum.csv", "tugboats-reference.csv"]:
        for idx, row in enumerate(loaded.get(tug_f, []), start=2):
            if float(row["tug_power"]) <= 0:
                errors.append(f"{tug_f} line {idx}: chk_tugboat_power requires tug_power > 0")

    # Pilot rank limits check
    for pr_f in ["pilot-rank-limits-minimum.csv", "pilot-rank-limits-reference.csv"]:
        ranks = {r["pilot_rank"]: r["max_vessel_loa_m"] for r in loaded.get(pr_f, [])}
        for req in ("FIRST", "SECOND", "THIRD"):
            if req not in ranks:
                errors.append(f"{pr_f}: missing rank {req}")
        if ranks.get("THIRD") and ranks.get("SECOND"):
            if float(ranks["SECOND"]) < float(ranks["THIRD"]):
                errors.append(f"{pr_f}: SECOND rank LOA must be >= THIRD rank LOA")

    # Tide constituents check
    for tc_f in ["tide-constituents-minimum.csv", "tide-constituents-reference.csv"]:
        for idx, row in enumerate(loaded.get(tc_f, []), start=2):
            if float(row["amplitude_m"]) < 0 or not (0 <= float(row["phase_lag_deg"]) < 360) or float(row["speed_deg_per_hour"]) <= 0:
                errors.append(f"{tc_f} line {idx}: invalid harmonic values (chk_tc_values)")
            if row["datum_reference"] != "LAT":
                errors.append(f"{tc_f} line {idx}: datum_reference must match LAT")

    # Safety thresholds check
    for idx, row in enumerate(loaded.get("safety-thresholds.csv", []), start=2):
        if float(row["threshold_value"]) <= 0:
            errors.append(f"safety-thresholds.csv line {idx}: threshold_value must be positive")

    return len(errors) == 0, summaries, errors


def main() -> int:
    ref_dir = get_reference_data_dir()
    ok, summaries, errors = validate_all(ref_dir)

    print(f"{Colors.CYAN}======================================================================{Colors.RESET}")
    print(f"{Colors.BOLD}ATLANTECH QA-AI3 REFERENCE DATA VALIDATION (CT-25){Colors.RESET}")
    print(f"{Colors.CYAN}======================================================================{Colors.RESET}")
    print(f"Directory: {ref_dir}\n")

    tot_rows = tot_pub = tot_syn = 0
    for s in summaries:
        tot_rows += s["rows"]
        tot_pub += s["published"]
        tot_syn += s["synthetic"]
        print(
            f"  [OK] {s['file']:32s} | rows={s['rows']:2d} | "
            f"published={s['published']:2d} | synthetic={s['synthetic']:2d} | sha256={s['sha256'][:12]}..."
        )

    print(f"\nTotals: files={len(summaries)}, rows={tot_rows}, published={tot_pub}, synthetic={tot_syn}")

    if not ok:
        print(f"\n{Colors.RED}[FAIL] Validation failed with {len(errors)} error(s):{Colors.RESET}")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"\n{Colors.GREEN}[PASS] All {len(summaries)} CSV datasets pass CT-25 provenance, FK, and topology checks.{Colors.RESET}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
