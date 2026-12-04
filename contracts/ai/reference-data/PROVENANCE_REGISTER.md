# QA-AI3 Reference-Port Master Data Provenance Register (CT-25)

- **Task ID:** QA-AI3 (FT-07 / CT-25)
- **Maintainer:** QA Team (`Ma7moudWageeh`)
- **Last Verified:** 2026-12-04
- **Validation Command:** `python PortHub/contracts/qa/automation/validate_reference_data_ct25.py`
- **Total Datasets:** 15 CSV files (103 rows total: 68 published `is_synthetic=false`, 35 synthetic `is_synthetic=true`)

---

## 1. Provenance and Topology Summary

| Dataset File | Topology Scope | Rows | Published (`false`) | Synthetic (`true`) | SHA-256 Checksum |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `terminals-minimum.csv` | Minimum Scale (1 terminal) | 1 | 0 | 1 | `6d0bf3091280ea150563f0b695120707e26a800c8be491fe1a15133cc8e45aa0` |
| `berths-minimum.csv` | Minimum Scale (5 berths) | 5 | 0 | 5 | `b08362af4a77faff83681ce2e352c2336506dd6a3c3a05ed9967d411189a38e1` |
| `channels-minimum.csv` | Minimum Scale (1 channel) | 1 | 0 | 1 | `4360ade89bf20c4ddd1cb2d27e52c08ed4e128caed7e062c43896e216b980f57` |
| `channel-waypoints-minimum.csv` | Minimum Scale (4 waypoints) | 4 | 0 | 4 | `8310395e6a66805021bf216448482c811b35fd4f2c2adb092a7aed7245d44528` |
| `tugboats-minimum.csv` | Minimum Scale (3 tugboats) | 3 | 0 | 3 | `5188822bc473028080819bf35a6ee194c60607ab158483aaf63c318782f4b3ff` |
| `pilot-rank-limits-minimum.csv` | Minimum Scale (3 ranks) | 3 | 0 | 3 | `902cf629ab3ab6a54f2249c8de137bb0587382a4f1e0f031a786b12a13585832` |
| `tide-constituents-minimum.csv` | Minimum Scale (5 harmonics) | 5 | 0 | 5 | `00457b2b3eeb566724df61bbd88c018fb45e6908f9b464df196104b00a2c86f9` |
| `terminals-reference.csv` | Damietta Reference (8 terminals: incl. DCHC & Tahya Misr) | 8 | 8 | 0 | `8a35aad1d39c0ff9cf2cff918e23f2cbc67c468c94dd40c20d865103c277d1d5` |
| `berths-reference.csv` | Damietta Reference (36 berths) | 36 | 36 | 0 | `3c729d235226e324f7e3ecb4b69a14dafc1f5101c8a47d878c70409947b933cd` |
| `channels-reference.csv` | Damietta Reference (1 entrance channel) | 1 | 1 | 0 | `351376e0e87991064cb6aaadd5f330146d7d69e5e1d071d8ace1fd1e1bb25113` |
| `channel-waypoints-reference.csv` | Damietta Reference (4 waypoints) | 4 | 3 | 1 | `1788e44adf1096882b6f2bdd83c6e0cc38331585b28bd59de0e10aabaa2749ee` |
| `tugboats-reference.csv` | Damietta Reference (12 tugboats) | 12 | 8 | 4 | `4f9814a5de042e2c05a035c60bfd6665e4792b2f2986ba3e555f7396edd02e97` |
| `pilot-rank-limits-reference.csv` | Damietta Reference (3 ranks) | 3 | 0 | 3 | `5833a89617d54efe2d124b65a79ee8814d198bd1467074b6b430ce8972299db3` |
| `tide-constituents-reference.csv` | Damietta Reference (5 harmonics) | 5 | 4 | 1 | `2e82bdeb5e12870900a0e39328fced5d2d2621df88274ed7eb9a5d4dfbf36d43` |
| `safety-thresholds.csv` | Port-Wide Marine Limits | 12 | 8 | 4 | `9475dcec430918bfb21999669010fc3ff0eb23ad285cf7c6a8167e4f110458b0` |
| **Total** | **Combined CT-25 Package** | **103** | **68** | **35** | **15 / 15 Verified** |

---

## 2. Official Published Sources vs Synthetic Gap-Fill Policy

1. **Published Operational Sources (`is_synthetic = false` - 68 rows):**
   - **Damietta Port Authority Official Directory (`dpa.gov.eg`):** Terminal classifications (DCT / DCHC, DGT, DBT, DLT, DRT, DGT3), 36 berth capacities/lengths/depths, entrance fairway geometry (15.0m controlling depth, 250m width, 8.0 knots limit), and harbor tugboat fleet (`Damietta 1..6`, `Port Said 7`, `Port Said 9`).
   - **Ministry of Transport Egypt Asset Registry:** Multipurpose terminal `DMT` (Tahya Misr Multipurpose Terminal) and expansion general cargo terminal `DGC2`.
   - **Damietta Port Marine Safety Regulations:** Wind speed, gust speed, significant wave height, and visibility operational limits.
   - **Eastern Mediterranean Hydrographic Baseline:** Major tidal harmonic constituents (`M2`, `S2`, `K1`, `O1`) referenced to `LAT`.
2. **Synthetic Gap-Fill Records (`is_synthetic = true` - 35 rows):**
   - Complete minimum-scale topology (`T1`, `B01..B05`, `CH-MIN-01`, 3 tugs, 3 rank limits, 5 tide constituents) used for isolated unit and CI testing.
   - Reference-scale operational supplements where public official sources do not publish numeric tables (`pilot-rank-limits-reference.csv`, `UKC_MIN_M` defaults per `DEC-30`, interpolated fairway waypoint 3, minor harmonic constituent `N2` pending `DEC-27`, and 4 fleet expansion tugs).
