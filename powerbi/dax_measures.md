# Power BI Data Model & DAX Measures — Project 1 (BGMI Esports Analytics)

## 1. Star Schema Relationships
Import all 5 CSV files from `data_clean/` into Power BI Desktop (`Get Data -> Text/CSV`):
- `dim_tournaments[tournament_id]` (1) → `fact_team_tournament_results[tournament_id]` (*)
- `dim_teams[team_id]` (1) → `fact_team_tournament_results[team_id]` (*)
- `dim_teams[team_id]` (1) → `dim_players[team_id]` (*)
- `dim_players[player_id]` (1) → `fact_player_match_stats[player_id]` (*)
- `dim_tournaments[tournament_id]` (1) → `fact_player_match_stats[tournament_id]` (*)

## 2. Core DAX Measures

```dax
Total Overall Points =
SUM(fact_team_tournament_results[position_points])
    + SUM(fact_team_tournament_results[finish_points])

Total Finish Points =
SUM(fact_team_tournament_results[finish_points])

Total Position Points =
SUM(fact_team_tournament_results[position_points])

KIE Decayed Global Points =
SUM(fact_team_tournament_results[decayed_global_points])

Finish Points Share % =
DIVIDE([Total Finish Points], [Total Overall Points], 0)

Total WWCD =
SUM(fact_team_tournament_results[wwcd])

Finishes Per Match =
DIVIDE(
    SUM(fact_player_match_stats[finishes]),
    SUM(fact_player_match_stats[matches_played]),
    0
)

Avg Damage Per Match =
DIVIDE(
    SUM(fact_player_match_stats[damage]),
    SUM(fact_player_match_stats[matches_played]),
    0
)

Zero Elim Rate % =
DIVIDE(
    SUM(fact_player_match_stats[zero_elim_matches]),
    SUM(fact_player_match_stats[matches_played]),
    0
)

Five Plus Elim Rate % =
DIVIDE(
    SUM(fact_player_match_stats[five_plus_elim_matches]),
    SUM(fact_player_match_stats[matches_played]),
    0
)

Finals Qualification Rate % =
DIVIDE(
    SUM(dim_tournaments[finals_teams]),
    SUM(dim_tournaments[total_registered_teams]),
    0
)
```

## 3. Recommended Report Pages (Power BI Desktop)
1. **Page 1 — Executive KIE Rankings & Audit Reconciliation:** KPI cards (`Total Overall Points`, `KIE Decayed Global Points`, `Total WWCD`), stacked bar chart (`Position Points` vs `Finish Points` by Team), slicer on `Tier` & `Region`.
2. **Page 2 — Player Consistency & Map Meta:** Scatter plot (`Zero Elim Rate %` vs `Finishes Per Match`, bubble size = `Avg Damage Per Match`), bar chart by `map_name` (`Erangel`, `Miramar`, `Rondo`), role slicer (`IGL`, `Assaulter`, `Support`, `Sniper`, `Flex`).
3. **Page 3 — Grassroots-to-Pro Funnel:** Funnel chart (`Total Entrants` → `Grand Finals Slots`) by `tier` + Rising Star athlete table.
