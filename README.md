# Project 1: BGMI Esports Data Quality Audit & Team Efficiency Analytics

**Stack:** Python (`Pandas`, `NumPy`, `Matplotlib`, `Seaborn`) | SQL (SQLite, CTEs, Window Functions) | Power BI (Star Schema & DAX)

---

## 1. What This Project Is About
An end-to-end **data quality engineering and competitive esports analytics pipeline** across **8 BGMI tournaments**, **20 canonical teams**, **80 players**, and **1,536 player-map match logs** (`Erangel`, `Miramar`, `Rondo`). It audits unreliable tournament spreadsheets, reconciles broken KPIs, models clean Star Schema tables for SQL and Power BI, and generates time-decayed global team rankings alongside grassroots-to-finals conversion and player consistency leaderboards.

---

## 2. Problems in This Situation
Esports ranking sites and tournament broadcasts often consolidate match results from third-party organizers manually, creating serious reliability blind spots:
1. **Entity Spelling Drift:** The same squad appears under inconsistent aliases across sheets (`Team SouL`, `iQOO Soul`, `iQOOSOUL`, `iQOO SOUL`), splitting team points across duplicate names (`81` variant entries).
2. **Broken KPI Math:** `22` tournament records reported finish points (or miscalculated totals) in the `reported_total_points` column instead of true `position_points + finish_points`.
3. **Missing Athlete Roles & Metadata:** `22` player records lacked `Support`, `Sniper`, or `Flex` tags, hiding role-level scouting metrics; `1` tournament (`Gully Wars 2026`) also had a missing `0` prize pool allocation.
4. **Duplicate Logs & Inconsistent Dates:** `4` duplicate `record_id` rows inflated team scores, and `12` tournament date fields mixed ISO dates (`2025-03-10`), ordinal strings (`30th Oct 2026`), and text dates (`14 Aug 2025`).
5. **Unfair Static Rankings & Missing Funnel Visibility:** Raw point sums rewarded older tournaments equally with recent events and hid how sharply `3,640` registered grassroots/pro entrants narrow down to `128` Grand Finals seats.

---

## 3. Solution Implemented in That Situation
Built a reproducible Python + SQL + Power BI solution that turns raw messy match sheets into an audited **5-table Star Schema** (`dim_tournaments`, `dim_teams`, `dim_players`, `fact_team_tournament_results`, `fact_player_match_stats`) and answers four decision-grade questions:
- **Audited Data Integrity:** Reconciled all `132` raw team result rows into `128` deduplicated, canonical rows (`81` aliases unified, `22` KPI total-point bugs fixed, `22` player roles backfilled, `12` dates standardized, `1` prize pool restored).
- **Time-Decayed KIE Global Rankings:** Applied a 3-tier recency multiplier (`100%` for `<= 6` months, `50%` for `7–12` months, `10%` for `> 12` months); **Team SouL** leads with **1,050.7** decayed global points (**1,632** raw overall points, **51.0%** finish share).
- **Grassroots-to-Pro Funnel:** Quantified an overall **3.52%** Grand Finals qualification rate (`128` slots out of `3,640` total entrants across `8` tournaments — **1.56%** in Open grassroots qualifiers vs **12.50%** in Campus).
- **Player Consistency & Map Meta:** Ranked athletes by `finishes_per_match` alongside `zero_elim_rate_pct` (`SOUL_Player2`: **2.06** finishes/match, **29.2%** zero-elim rate) and quantified cross-tournament map damage (`Rondo` **358.2**, `Erangel` **342.4**, `Miramar` **314.1**).

---

## 4. Step-by-Step Path Taken to Solve It
1. **Raw Data Audit (`scripts/run_pipeline.py`):** Profiled `raw_tournaments.csv`, `raw_players.csv`, `raw_team_results.csv`, and `raw_player_match_stats.csv` to quantify exact anomaly counts before cleaning (`duplicate_records_removed`, `team_spelling_variants_normalized`, `kpi_total_points_bugs_fixed`, `non_iso_date_strings_standardized`, `missing_player_roles_backfilled`).
2. **Canonical Normalization & Deduplication:** Built a case-insensitive canonical `CANONICAL_TEAMS` lookup dictionary to resolve team aliases to `TM01–TM20`, removed duplicate `record_id` entries, stripped ordinal suffixes (`st`/`nd`/`rd`/`th`) to parse all dates into `YYYY-MM-DD`, and restored missing role/prize metadata.
3. **Deterministic KPI Recalculation & Decay Scoring:** Recomputed `total_points = position_points + finish_points` directly from base columns and engineered `decay_multiplier` + `decayed_global_points` columns.
4. **Star Schema Modeling & SQL Analytics (`sql/analytics_queries.sql`):** Exported clean dimension and fact CSVs into `data_clean/`, loaded them into SQLite (`outputs/esports_analytics.db`), and executed 5 CTE + Window Function (`DENSE_RANK()`, `RANK()`) queries saved to `outputs/query_results.txt`.
5. **Visualization & BI Layer (`powerbi/BGMI_Esports_Analytics.pbip`, `powerbi/dax_measures.md` & `outputs/dashboard_preview.png`):** Built a 4-page custom-themed (**Obsidian & Esports Gold**) Power BI Project (`.pbip` + TMDL + PBIR) with a Star Schema semantic model, 23 DAX measures, custom curved header/dock UI, left filter rail, and 4 interactive pages (**KIE Rankings**, **Player & Map Meta**, **Grassroots Funnel**, **Leaderboard & Audit**).

---

## 5. Project Structure & Dashboard Preview
```text
01_esports_data_audit_and_analytics/
├── data_raw/                    # Uncleaned source tournament, player & match logs
├── data_clean/                  # Audited Star Schema CSVs (3 dims, 2 facts)
├── scripts/run_pipeline.py      # Deterministic ETL, audit logger & visual builder
├── sql/analytics_queries.sql    # 5 CTE + Window Function analytical queries
├── powerbi/
│   ├── BGMI_Esports_Analytics.pbip           # Power BI Desktop Project (4-page custom theme)
│   ├── BGMI_Esports_Analytics.Report/        # PBIR report definition, theme & background assets
│   ├── BGMI_Esports_Analytics.SemanticModel/ # TMDL Star Schema, 23 DAX measures & Calendar
│   └── dax_measures.md                       # Power BI Star Schema model & DAX reference
└── outputs/
    ├── dashboard_preview.png    # High-res Power BI executive dashboard preview
    ├── esports_analytics.db     # SQLite database built from clean tables
    ├── query_results.txt        # Verified SQL query outputs
    └── summary_metrics.json     # Machine-readable audit & KPI summary
```

![Dashboard Preview](outputs/dashboard_preview.png)

## How to Run
```bash
python scripts/run_pipeline.py
```
Open [BGMI_Esports_Analytics.pbip](powerbi/BGMI_Esports_Analytics.pbip) directly in **Power BI Desktop** (if cloned to a different path, update the `DataFolderPath` Power Query parameter under **Transform data → Edit parameters** to point to your `data_clean/` folder, then save as `.pbix` if desired).
