# Project 1: BGMI Esports Data Quality Audit & Interactive App Analytics

**Stack:** Python (`Pandas`, `NumPy`, `Pillow`, `Matplotlib`, `Seaborn`) | SQL (SQLite, CTEs, Window Functions) | Power BI (`PBIP` / `PBIR v2.0` / `TMDL`, 46 DAX Measures & Inline DAX SVGs) | Interactive HTML5 App | AI-Augmented Engineering & QA

> **Live Interactive Web Dashboard:** [Open BGMI Esports App Dashboard (GitHub Pages)](https://anshu1708.github.io/bgmi-esports-data-audit-analytics/)

---

## 1. What This Project Is About
An end-to-end **data quality engineering and competitive esports analytics system** across **8 BGMI tournaments** (`BGIS 2025` through `Rising Star Inv 2026`), **20 canonical organizations**, **80 athletes**, and **1,536 player-map match logs** (`Erangel`, `Miramar`, `Rondo`).

It combines:
1. **Deterministic Data Audit & Star Schema Pipeline (v1):** Audits messy tournament spreadsheets, reconciles broken KPIs, models clean Star Schema tables in SQLite and Power BI, and generates time-decayed KIE rankings.
2. **5-Screen Interactive App Experience (v2 — Web App + Power BI `.pbip`):** Transforms the audited Star Schema into a cohesive, app-style esports intelligence interface inspired by modern sports analytics UI—featuring **17 official org crests**, **4 tournament crests**, **51 mapped pro player portraits**, **2 custom 16:9 3D/tactical backdrops**, **Overview hub navigation**, and **4v4 Squad Duel comparisons**.

---

## 2. Problems in This Situation
Esports ranking sites and tournament broadcasts often consolidate match results from third-party organizers manually, creating serious reliability blind spots:
1. **Entity Spelling Drift:** The same squad appears under inconsistent aliases across sheets (`Team SouL`, `iQOO Soul`, `iQOOSOUL`, `iQOO SOUL`), splitting team points across duplicate names (`81` variant entries).
2. **Broken KPI Math:** `22` tournament records reported finish points (or miscalculated totals) in the `reported_total_points` column instead of true `position_points + finish_points`.
3. **Missing Athlete Roles & Metadata:** `22` player records lacked `Support`, `Sniper`, or `Flex` tags, hiding role-level scouting metrics; `1` tournament (`Gully Wars 2026`) also had a missing `0` prize pool allocation.
4. **Duplicate Logs & Inconsistent Dates:** `4` duplicate `record_id` rows inflated team scores, and `12` tournament date fields mixed ISO dates (`2025-03-10`), ordinal strings (`30th Oct 2026`), and text dates (`14 Aug 2025`).
5. **Unfair Static Rankings & Flat Reporting:** Raw point sums rewarded older tournaments equally with recent events, hid how sharply `3,640` registered entrants narrow down to `128` Grand Finals seats, and lacked an interactive squad-scouting interface across both web and Power BI.

---

## 3. Solution Implemented in That Situation
Built a reproducible Python + SQL + Power BI + Interactive HTML solution backed by an audited **Star Schema** (`dim_tournaments`, `dim_teams`, `dim_players`, `fact_team_tournament_results`, `fact_player_match_stats`, plus v2 helper dimensions for map drop zones, audit ledger, and `TREATAS` opponent comparisons):
- **Audited Data Integrity:** Reconciled all `132` raw team result rows into `128` deduplicated, canonical rows (`81` aliases unified, `22` KPI total-point bugs fixed, `22` player roles backfilled, `12` dates standardized, `4` duplicates removed, `1` prize pool restored).
- **Time-Decayed KIE Global Rankings:** Applied a 3-tier recency multiplier (`100%` for `<= 6` months, `50%` for `7–12` months, `10%` for `> 12` months); **Team SouL** leads with **1,050.7** decayed global points (**1,632** raw overall points, **51.0%** finish share, **28** WWCD, **₹3.09 Cr** prize won).
- **Grassroots-to-Pro Funnel:** Quantified an overall **3.52%** Grand Finals qualification rate (`128` slots out of `3,640` total entrants across `8` tournaments — **1.56%** in Open grassroots qualifiers vs **12.50%** in Campus).
- **Player Consistency & Map Meta:** Ranked athletes by `finishes_per_match` alongside `zero_elim_rate_pct` (**Goblin / PL002**: **2.06** finishes/match, `247` total finishes, `447.4` avg damage/match) and quantified cross-tournament map damage (`Rondo` **358.2**, `Erangel` **342.4**, `Miramar` **314.1**).

---

## 4. Dual-Delivery Interactive Dashboards (Live Web App + Power BI `.pbip`)

Both **[outputs/dashboard.html](outputs/dashboard.html)** (self-contained HTML5/CSS/JS app hosted via GitHub Pages) and **[powerbi/BGMI_Esports_App_Dashboard.pbip](powerbi/BGMI_Esports_App_Dashboard.pbip)** (native Power BI `PBIR v2.0` + `TMDL` project with zero third-party custom visuals) share the same **5-screen hub architecture**:

- **Screen 1 — `Overview` (Main Hub):** Top-5 featured org strip, cumulative circuit trajectory chart, KIE Global Standings with inline **Last-4 Form Badges** (`Form Badges SVG` in Power BI), top finisher & damage leaderboards, and clickable `PageNavigation` buttons routing to every category sub-page (`HiddenInViewMode` in Power BI Reading View).
- **Screen 2 — `LAN Arena` (Org Venue & Roster Spotlight):** Custom 16:9 3D isometric LAN arena stage (`outputs/assets/bgmi_arena_3d.jpg`), star MVP spotlight (`Goblin · Assaulter`), per-tournament/match benchmarks vs. circuit averages, 4-player active squad strip, and tournament-by-tournament stacked points breakdown (`team_name` drillthrough enabled in Power BI).
- **Screen 3 — `Map Combat` (Telemetry & Drop Sectors):** Custom top-down tactical battlegrounds backdrop (`outputs/assets/bgmi_tactical_map.jpg`), interactive drop-sector damage/finish bubbles across `Erangel`, `Miramar`, and `Rondo`, cumulative finishes vs. circuit expected curve, role meta (`Assaulter` `1.79` fin/m), and player finish bars (`Finish Bar SVG` in Power BI).
- **Screen 4 — `Prize & Audit` (Analytical Wallet Deck):** 5 interactive bookmark/card views (**Prize Earnings**, **Grassroots Funnel**, **Audit Integrity**, **KIE Time Decay**, **Scout Signals**) synced with tournament payout breakdowns and top-earning organizations.
- **Screen 5 — `Squad Duel` (4v4 Drop Lineup & H2H):** Independent Org A vs. Org B selectors (powered by DAX `TREATAS` disconnected opponent tables in Power BI), side-by-side 4v4 drop lineup cards, tournament form comparison, and **H2H Diverging Bar** matrix (`H2H Diverging Bar SVG` in Power BI).

### Interactive Web App Previews (`outputs/dashboard.html`)

| Overview Hub | LAN Arena Spotlight |
| :---: | :---: |
| ![HTML Overview](outputs/screenshots/html_01_overview.png) | ![HTML LAN Arena](outputs/screenshots/html_02_lan_arena.png) |

| Map Combat & Drop Sectors | Prize & Audit Wallet | Squad Duel (4v4 H2H) |
| :---: | :---: | :---: |
| ![HTML Map Combat](outputs/screenshots/html_03_map_combat.png) | ![HTML Prize Audit](outputs/screenshots/html_04_prize_audit.png) | ![HTML Squad Duel](outputs/screenshots/html_05_squad_duel.png) |

### Power BI Desktop Live Previews (`powerbi/BGMI_Esports_App_Dashboard.pbip`)

| Power BI Overview Hub | Power BI LAN Arena | Power BI Map Combat |
| :---: | :---: | :---: |
| ![Power BI Overview](outputs/screenshots/pbi_01_overview.png) | ![Power BI LAN Arena](outputs/screenshots/pbi_02_lan_arena.png) | ![Power BI Map Combat](outputs/screenshots/pbi_03_map_combat.png) |

| Power BI Prize & Audit | Power BI Squad Duel |
| :---: | :---: |
| ![Power BI Prize Audit](outputs/screenshots/pbi_04_prize_audit.png) | ![Power BI Squad Duel](outputs/screenshots/pbi_05_squad_duel.png) |

---

## 5. How I Used AI in This Project

This project was built using a **human-led analytics, AI-accelerated engineering & QA** workflow—keeping core analytical decisions deterministic and reproducible while using AI to accelerate UI engineering, visual asset production, and multi-layer testing:

### What I Owned (Analytical Design & Verification)
- **Data Modeling & Audit Logic:** Designed the 5-table Star Schema, defined the exact anomaly checks (`81` aliases, `22` KPI math bugs, `22` missing roles, `4` duplicates, `12` mixed date formats), and set the 3-tier KIE recency decay weights (`100%` / `50%` / `10%`).
- **Metric & UX Architecture:** Defined all business KPIs (`KIE Decayed Points`, `Finish Share %`, `Zero-Elim Rate %`, grassroots-to-finals conversion), specified the `Overview` hub-and-spoke navigation structure, and manually verified refreshed data and visuals inside Microsoft Power BI Desktop.

### Where AI Accelerated Execution & Quality Assurance
1. **Custom Visual & Media Asset Engineering:**
   - Used AI image generation (`Nano Banana`) to create the bespoke 16:9 dark-mode **3D isometric LAN arena stage** ([bgmi_arena_3d.jpg](outputs/assets/bgmi_arena_3d.jpg)) and **top-down tactical battlegrounds backdrop** ([bgmi_tactical_map.jpg](outputs/assets/bgmi_tactical_map.jpg)).
   - Used AI browser/research workflows to collect and map `21` official organization & tournament crests (`17` teams + `4` circuits) and `52` Liquipedia pro portrait files onto the audited `TM01–TM20` and `PL001–PL080` Star Schema keys, then palette-quantized base64 URIs in [scripts/prepare_powerbi_assets.py](scripts/prepare_powerbi_assets.py) for native Power BI table rendering.
2. **Programmatic Web App & Power BI (`PBIR` + `TMDL` + `DAX SVG`) Codegen:**
   - Partnered with AI coding agents to build [scripts/build_bgmi_app_dashboard.py](scripts/build_bgmi_app_dashboard.py) (generating the self-contained `577 KB` 5-screen HTML dashboard) and [scripts/build_powerbi_app_dashboard.py](scripts/build_powerbi_app_dashboard.py) (generating the complete Power BI `.pbip` project programmatically across `13` TMDL tables, `46` DAX measures, `5` wallet bookmarks, `PageNavigation` action buttons, and inline **DAX SVG** visuals like `Form Badges SVG`, `Finish Bar SVG`, and `H2H Diverging Bar SVG` without AppSource custom-visual dependencies).
3. **Automated Multi-Layer QA & Schema Validation:**
   - **Strict Microsoft Schema Check ([scripts/validate_pbir_strict.py](scripts/validate_pbir_strict.py)):** Validated every PBIP/PBIR/TMDL/Theme/Bookmark/Visual JSON artifact against `19` official Microsoft Fabric Draft-07 JSON schemas (`0` errors).
   - **Headless Browser DOM & Image Audit ([scripts/qa_dashboard.py](scripts/qa_dashboard.py)):** Ran Playwright + headless Google Chrome (`1440x900`) across all 5 screens and filter states (`0` console errors, `0` page errors, `0` broken `<img>` tags).
   - **Live Power BI Desktop Verification:** Automated Power BI Desktop refresh and multi-page screenshot capture to catch and fix overlapping headers, table widths, and chart formatting before final sign-off.

---

## 6. Step-by-Step Path Taken to Solve It
1. **Raw Data Audit (`scripts/run_pipeline.py`):** Profiled `raw_tournaments.csv`, `raw_players.csv`, `raw_team_results.csv`, and `raw_player_match_stats.csv` to quantify exact anomaly counts before cleaning.
2. **Canonical Normalization & Deduplication:** Resolved team aliases to `TM01–TM20` via `CANONICAL_TEAMS`, removed duplicate `record_id` entries, standardized mixed date formats into `YYYY-MM-DD`, and backfilled missing role/prize metadata.
3. **Deterministic KPI Recalculation & SQL Analytics (`sql/analytics_queries.sql`):** Recomputed `total_points = position_points + finish_points`, engineered `decayed_global_points`, loaded clean Star Schema tables into SQLite (`outputs/esports_analytics.db`), and executed 5 CTE + Window Function (`DENSE_RANK()`, `RANK()`) queries saved to `outputs/query_results.txt`.
4. **v1 Executive Power BI Model (`powerbi/BGMI_Esports_Analytics.pbip`):** Built the foundational 4-page Obsidian & Esports Gold Star Schema report (`23` DAX measures).
5. **v2 App-Style Web + Power BI Upgrade (`outputs/dashboard.html` & `powerbi/BGMI_Esports_App_Dashboard.pbip`):** Added official org/player media assets, 5-screen clickable hub architecture, `TREATAS` 4v4 Squad Duel modeling, inline DAX SVG measures, and strict automated schema + Playwright browser QA.

---

## 7. Project Structure & How to Run
```text
01_esports_data_audit_and_analytics/
├── index.html                                    # GitHub Pages entry redirect -> outputs/dashboard.html
├── .nojekyll                                     # Static asset serving config for GitHub Pages
├── data_raw/                                     # Uncleaned source tournament, player & match logs
├── data_clean/                                   # Audited Star Schema CSVs (3 dims, 2 facts)
├── scripts/
│   ├── run_pipeline.py                           # Deterministic ETL, audit logger & SQLite runner
│   ├── build_bgmi_app_dashboard.py               # Builds self-contained 5-screen HTML5 dashboard
│   ├── prepare_powerbi_assets.py                 # Quantizes base64 media CSVs & renders HUD backdrops
│   ├── build_powerbi_app_dashboard.py            # Generates Power BI .pbip (PBIR v2.0 + TMDL + DAX SVGs)
│   ├── validate_pbir_strict.py                   # Validates all JSON artifacts against 19 Fabric schemas
│   └── qa_dashboard.py                           # Headless Playwright + Chrome 5-screen DOM & image QA
├── sql/analytics_queries.sql                     # 5 CTE + Window Function analytical queries
├── powerbi/
│   ├── BGMI_Esports_App_Dashboard.pbip           # v2 5-screen App-Style Power BI Project (46 DAX measures)
│   ├── BGMI_Esports_App_Dashboard.Report/        # PBIR v2.0 report, bookmarks, HUD backdrops & theme
│   ├── BGMI_Esports_App_Dashboard.SemanticModel/ # TMDL Star Schema, TREATAS opponent tables & SVG DAX
│   ├── BGMI_Esports_App_Media/                   # Quantized base64 team/player media & helper CSVs
│   ├── BGMI_Esports_Analytics.pbip               # v1 4-page Power BI Project (23 DAX measures)
│   └── dax_measures.md                           # Power BI Star Schema model & DAX reference
└── outputs/
    ├── dashboard.html                            # v2 5-screen interactive HTML app (works offline too)
    ├── assets/                                   # Bundled JSON, 21 logos, 52 player portraits & 3D/map art
    ├── screenshots/                              # Verified HTML & Power BI Desktop 5-screen previews
    ├── dashboard_preview.png                     # v1 Power BI executive preview
    ├── esports_analytics.db                      # SQLite database built from clean tables
    ├── query_results.txt                         # Verified SQL query outputs
    └── summary_metrics.json                      # Machine-readable audit & KPI summary
```

### Run Locally
```bash
# 1. Run deterministic ETL audit, SQLite queries & baseline metrics
python scripts/run_pipeline.py

# 2. Rebuild the interactive 5-screen HTML dashboard
python scripts/build_bgmi_app_dashboard.py

# 3. Validate the Power BI PBIR JSON definitions strictly against Microsoft Fabric schemas
uv run --with jsonschema python scripts/validate_pbir_strict.py
```
- **Web App:** Open [outputs/dashboard.html](outputs/dashboard.html) directly in any browser (or use the [live GitHub Pages app](https://anshu1708.github.io/bgmi-esports-data-audit-analytics/)).
- **Power BI Desktop:** Open [powerbi/BGMI_Esports_App_Dashboard.pbip](powerbi/BGMI_Esports_App_Dashboard.pbip) in **Power BI Desktop**. If cloned to a different path, update both `DataFolderPath` (pointing to `data_clean/`) and `MediaFolderPath` (pointing to `powerbi/BGMI_Esports_App_Media/`) under **Transform data → Edit parameters**, then click **Refresh**.
