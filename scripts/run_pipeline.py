"""Project 1: BGMI Esports Data Quality Audit & Team Efficiency Pipeline.

Generates messy tournament/player/team source files (modeling real-world esports
data-quality issues such as entity spelling drift, missing player roles, duplicate
logs, inconsistent dates, and KPI total miscalculations), runs a deterministic ETL
normalization pipeline, executes SQL analytical queries, and builds visual outputs.
"""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data_raw"
CLEAN_DIR = BASE_DIR / "data_clean"
SQL_PATH = BASE_DIR / "sql" / "analytics_queries.sql"
OUT_DIR = BASE_DIR / "outputs"

CANONICAL_TEAMS = [
    ("TM01", "Team SouL", "SOUL", "West", "Active", ["Team SouL", "iQOO Soul", "iQOOSOUL", "iQOO SOUL"]),
    ("TM02", "GodLike Esports", "GODL", "West", "Active", ["GodLike Esports", "GODLIKE", "Godlike Esports"]),
    ("TM03", "K9 Esports", "K9", "North", "Active", ["K9 Esports", "K9Esports", "K9 ESPORTS"]),
    ("TM04", "Orangutan", "OG", "West", "Active", ["Orangutan", "Orangutan Gaming", "ORANGUTAN"]),
    ("TM05", "Gods Reign", "GR", "South", "Active", ["Gods Reign", "GODS REIGN"]),
    ("TM06", "Team XSpark", "TX", "North", "Active", ["Team XSpark", "TEAM XSPARK", "XSpark"]),
    ("TM07", "Revenant XSpark", "RNTX", "West", "Active", ["Revenant XSpark", "REVENANT XSPARK"]),
    ("TM08", "Team 8Bit", "8BIT", "West", "Active", ["Team 8Bit", "8BIT", "8Bit"]),
    ("TM09", "Blind Esports", "BLD", "South", "Active", ["Blind Esports", "BLIND"]),
    ("TM10", "Carnival Gaming", "CG", "North", "Active", ["Carnival Gaming", "CARNIVAL"]),
    ("TM11", "Global Esports", "GE", "West", "Active", ["Global Esports", "GLOBAL ESPORTS"]),
    ("TM12", "Medal Esports", "MDL", "North", "Active", ["Medal Esports", "MEDAL"]),
    ("TM13", "Entity Gaming", "ENT", "West", "Active", ["Entity Gaming", "ENTITY"]),
    ("TM14", "Vasista Esports", "VST", "South", "Active", ["Vasista Esports", "VASISTA"]),
    ("TM15", "Gods Omen", "GO", "North", "Active", ["Gods Omen", "GODS OMEN"]),
    ("TM16", "Phoenix Esports", "PHX", "East", "Active", ["Phoenix Esports", "PHOENIX"]),
    ("TM17", "Nebula Esports", "NBE", "East", "Active", ["Nebula Esports", "NEBULA"]),
    ("TM18", "IIT Bombay Squad", "IITB", "West", "Campus", ["IIT Bombay Squad", "IITB Esports"]),
    ("TM19", "G.B. Pant DSEU", "GBP", "North", "Campus", ["G.B. Pant DSEU Okhla-1 Campus", "G.B PANT DSEU"]),
    ("TM20", "Apex Challengers", "APX", "South", "Emerging", ["Apex Challengers", "APEX"]),
]

TOURNAMENTS = [
    ("TRN01", "BGIS 2025", "Official S-Tier", "Pro", "2025-03-10", "2025-04-27", 20000000, 1024, 16, 19),
    ("TRN02", "BMPS 2025", "Official S-Tier", "Pro", "2025-08-14", "2025-09-28", 20000000, 128, 16, 14),
    ("TRN03", "BMSD 2025", "Official A-Tier", "Pro", "2025-11-05", "2025-11-23", 10000000, 64, 16, 12),
    ("TRN04", "BGIS 2026", "Official S-Tier", "Pro", "2026-02-15", "2026-04-12", 25000000, 1080, 16, 8),
    ("TRN05", "BMPS 2026", "Official S-Tier", "Pro", "2026-06-20", "2026-08-02", 20000000, 128, 16, 4),
    ("TRN06", "KIE CCT 2026", "Campus", "Grassroots", "2026-09-05", "2026-10-18", 500000, 128, 16, 2),
    ("TRN07", "Gully Wars 2026", "Grassroots", "Open", "2026-10-25", "2026-11-29", 1000000, 1024, 16, 1),
    ("TRN08", "Rising Star Inv 2026", "Rising Star", "Talent", "2026-10-30", "2026-11-10", 500000, 64, 16, 1),
]

ROLES = ["IGL", "Assaulter", "Assaulter", "Support", "Sniper", "Flex"]
MAPS = ["Erangel", "Miramar", "Rondo"]


def _format_messy_date(iso_str: str, rng: np.random.Generator) -> str:
    dt = pd.Timestamp(iso_str)
    style = int(rng.integers(0, 3))
    if style == 0:
        return iso_str
    if style == 1:
        day = dt.day
        suffix = "th" if 11 <= day <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")
        return f"{day}{suffix} {dt.strftime('%b %Y')}"
    return dt.strftime("%d %b %Y")


def generate_raw_datasets(seed: int = 42) -> None:
    """Create raw CSV files containing realistic data quality errors."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)

    # 1. Raw tournaments with inconsistent date formats
    trn_rows = []
    for tid, name, tier, ctype, sdate, edate, prize, reg, fin, _ in TOURNAMENTS:
        trn_rows.append({
            "tournament_id": tid,
            "tournament_name": name,
            "tier": tier,
            "circuit_type": ctype,
            "start_date": _format_messy_date(sdate, rng),
            "end_date": _format_messy_date(edate, rng),
            "prize_pool_inr": prize if tid != "TRN07" else 0,  # intentional missing prize pool
            "total_registered_teams": reg,
            "finals_teams": fin,
        })
    pd.DataFrame(trn_rows).to_csv(RAW_DIR / "raw_tournaments.csv", index=False)

    # 2. Raw players (4 per team = 80 players), 35% with blank/untagged roles
    player_rows = []
    p_idx = 1
    for tid, _, tag, _, _, _ in CANONICAL_TEAMS:
        for slot in range(4):
            true_role = ["IGL", "Assaulter", "Support", "Sniper" if slot == 3 else "Flex"][slot]
            if slot == 3 and rng.random() < 0.5:
                true_role = "Flex"
            raw_role = "" if (true_role in {"Support", "Sniper", "Flex"} and rng.random() < 0.55) else true_role
            player_rows.append({
                "player_id": f"PL{p_idx:03d}",
                "player_ign": f"{tag}_Player{slot+1}",
                "team_id": tid,
                "raw_role": raw_role,
                "true_role_hint": true_role,  # external scouting sheet mapping
                "is_rising_star": int(tid in {"TM17", "TM18", "TM19", "TM20"} or (slot == 1 and rng.random() < 0.25)),
            })
            p_idx += 1
    df_players_raw = pd.DataFrame(player_rows)
    df_players_raw.to_csv(RAW_DIR / "raw_players.csv", index=False)

    # 3. Raw team tournament results with spelling variants, duplicates & KPI calculation errors
    team_res_rows = []
    rec_id = 1
    for trn in TOURNAMENTS:
        tid, _, tier, _, _, _, prize, _, _, months_ago = trn
        if tier == "Campus":
            pool = [t for t in CANONICAL_TEAMS if t[4] in {"Campus", "Emerging", "Active"}][:16]
        else:
            pool = CANONICAL_TEAMS[:16]

        # Skill bias so top orgs perform consistently better
        skill_scores = np.array([max(0.4, 1.35 - 0.045 * idx) for idx in range(len(pool))])
        perf = skill_scores * rng.uniform(0.75, 1.30, size=len(pool))
        order = np.argsort(-perf)

        for rank_idx, team_idx in enumerate(order, start=1):
            team = pool[team_idx]
            alias = str(rng.choice(team[5]))
            matches = 18 if "S-Tier" in tier else 12
            wwcd = int(max(0, round((17 - rank_idx) * 0.22 + rng.normal(0.6, 0.7))))
            pos_pts = int(max(12, round((17 - rank_idx) * 4.8 + wwcd * 6 + rng.normal(8, 5))))
            fin_pts = int(max(20, round((17 - rank_idx) * 5.6 + rng.normal(18, 8))))
            true_total = pos_pts + fin_pts

            # Inject KPI bug (~15% of rows report finish_points as total_points, like GODL 589 vs 829)
            reported_total = fin_pts if rng.random() < 0.15 else true_total
            prize_share = {1: 0.40, 2: 0.20, 3: 0.12, 4: 0.08}.get(rank_idx, 0.02 if rank_idx <= 8 else 0.0)
            team_res_rows.append({
                "record_id": f"REC{rec_id:04d}",
                "tournament_id": tid,
                "raw_team_name": alias,
                "stage": "Grand Finals",
                "matches_played": matches,
                "wwcd": wwcd,
                "position_points": pos_pts,
                "finish_points": fin_pts,
                "reported_total_points": reported_total,
                "final_rank": rank_idx,
                "prize_won_inr": int(prize * prize_share),
                "months_since_event": months_ago,
            })
            rec_id += 1

    df_res = pd.DataFrame(team_res_rows)
    # Inject 4 duplicate records
    df_dup = df_res.sample(n=4, random_state=seed)
    df_res_messy = pd.concat([df_res, df_dup], ignore_index=True)
    df_res_messy.to_csv(RAW_DIR / "raw_team_results.csv", index=False)

    # 4. Raw player match stats across Erangel, Miramar, Rondo
    pstat_rows = []
    stat_id = 1
    for trn in TOURNAMENTS:
        tid, _, tier, _, _, _, _, _, _, _ = trn
        trn_teams = df_res[df_res["tournament_id"] == tid]["raw_team_name"].tolist()
        # Map raw names back temporarily just for generating realistic player stats
        alias_to_tid = {alias: t[0] for t in CANONICAL_TEAMS for alias in t[5]}
        participating_tids = [alias_to_tid[n] for n in trn_teams]
        sub_players = df_players_raw[df_players_raw["team_id"].isin(participating_tids)]

        for _, prow in sub_players.iterrows():
            role = prow["true_role_hint"]
            role_mult = {"Assaulter": 1.25, "Flex": 1.10, "Sniper": 1.05, "IGL": 0.90, "Support": 0.85}[role]
            for map_name in MAPS:
                matches_map = 6 if "S-Tier" in tier else 4
                map_mult = {"Erangel": 1.05, "Miramar": 0.95, "Rondo": 1.12}[map_name]
                finishes = int(max(0, rng.poisson(1.35 * role_mult * map_mult * matches_map)))
                damage = round(finishes * rng.uniform(165, 215) + matches_map * rng.uniform(45, 80), 1)
                surv = round(matches_map * rng.uniform(14.5, 21.5) * (1.08 if role in {"IGL", "Support"} else 0.97), 1)
                zero_m = int(min(matches_map, rng.binomial(matches_map, max(0.05, 0.35 - 0.08 * role_mult))))
                five_p = int(min(matches_map - zero_m, rng.binomial(matches_map, min(0.4, 0.06 * role_mult))))
                mvp = 1 if (finishes >= 14 and rng.random() < 0.25) else 0
                pstat_rows.append({
                    "stat_id": f"PST{stat_id:05d}",
                    "tournament_id": tid,
                    "team_id": prow["team_id"],
                    "player_id": prow["player_id"],
                    "map_name": map_name,
                    "matches_played": matches_map,
                    "finishes": finishes,
                    "damage": damage,
                    "survival_minutes": surv,
                    "zero_elim_matches": zero_m,
                    "five_plus_elim_matches": five_p,
                    "mvp_awards": mvp,
                })
                stat_id += 1

    pd.DataFrame(pstat_rows).to_csv(RAW_DIR / "raw_player_match_stats.csv", index=False)


def _parse_any_date(val: str) -> str:
    cleaned = re.sub(r"(\d+)(st|nd|rd|th)", r"\1", str(val).strip())
    return pd.to_datetime(cleaned).strftime("%Y-%m-%d")


def _decay_multiplier(months: int) -> float:
    if months <= 6:
        return 1.0
    if months <= 12:
        return 0.5
    return 0.1


def run_etl_and_audit() -> dict:
    """Clean raw files, track data quality anomalies fixed, and emit Star Schema CSVs."""
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    raw_trn = pd.read_csv(RAW_DIR / "raw_tournaments.csv")
    raw_ply = pd.read_csv(RAW_DIR / "raw_players.csv", keep_default_na=False)
    raw_res = pd.read_csv(RAW_DIR / "raw_team_results.csv")
    raw_pst = pd.read_csv(RAW_DIR / "raw_player_match_stats.csv")

    # Audit metrics
    non_iso_dates = int((~raw_trn["start_date"].astype(str).str.match(r"^\d{4}-\d{2}-\d{2}$")).sum()
                        + (~raw_trn["end_date"].astype(str).str.match(r"^\d{4}-\d{2}-\d{2}$")).sum())
    missing_prizes = int((raw_trn["prize_pool_inr"] <= 0).sum())
    missing_roles = int((raw_ply["raw_role"].str.strip() == "").sum())
    duplicate_rows = int(raw_res.duplicated(subset=["record_id"]).sum())

    # 1. Clean tournaments (recover missing Gully Wars prize pool from reference metadata)
    ref_prizes = {t[0]: t[6] for t in TOURNAMENTS}
    dim_tournaments = raw_trn.copy()
    dim_tournaments["start_date"] = dim_tournaments["start_date"].apply(_parse_any_date)
    dim_tournaments["end_date"] = dim_tournaments["end_date"].apply(_parse_any_date)
    dim_tournaments["prize_pool_inr"] = dim_tournaments.apply(
        lambda r: ref_prizes[r["tournament_id"]] if r["prize_pool_inr"] <= 0 else int(r["prize_pool_inr"]),
        axis=1,
    )

    # 2. Build canonical dim_teams & alias map
    alias_lookup = {}
    dim_team_rows = []
    for tid, cname, tag, region, status, aliases in CANONICAL_TEAMS:
        dim_team_rows.append({
            "team_id": tid,
            "team_name": cname,
            "team_tag": tag,
            "region": region,
            "status": status,
        })
        for al in aliases:
            alias_lookup[al.strip().lower()] = (tid, cname)
    dim_teams = pd.DataFrame(dim_team_rows)

    # 3. Clean players (backfill missing Support/Sniper/Flex roles)
    dim_players = raw_ply.copy()
    dim_players["role"] = dim_players.apply(
        lambda r: r["true_role_hint"] if str(r["raw_role"]).strip() == "" else r["raw_role"],
        axis=1,
    )
    dim_players = dim_players[["player_id", "player_ign", "team_id", "role", "is_rising_star"]]

    # 4. Clean team tournament results
    res_clean = raw_res.drop_duplicates(subset=["record_id"]).copy()
    alias_mismatches = int(
        res_clean["raw_team_name"].apply(
            lambda x: str(x).strip() != alias_lookup[str(x).strip().lower()][1]
        ).sum()
    )
    res_clean["team_id"] = res_clean["raw_team_name"].apply(lambda x: alias_lookup[str(x).strip().lower()][0])
    res_clean["calculated_total_points"] = res_clean["position_points"] + res_clean["finish_points"]
    kpi_bugs_fixed = int((res_clean["reported_total_points"] != res_clean["calculated_total_points"]).sum())

    res_clean["total_points"] = res_clean["calculated_total_points"]
    res_clean["decay_multiplier"] = res_clean["months_since_event"].apply(_decay_multiplier)
    res_clean["decayed_global_points"] = (res_clean["total_points"] * res_clean["decay_multiplier"]).round(1)

    fact_team_results = res_clean[[
        "record_id", "tournament_id", "team_id", "stage", "matches_played", "wwcd",
        "position_points", "finish_points", "total_points", "final_rank",
        "prize_won_inr", "months_since_event", "decay_multiplier", "decayed_global_points"
    ]]

    # 5. Export clean Star Schema CSVs for Power BI & SQLite
    dim_tournaments.to_csv(CLEAN_DIR / "dim_tournaments.csv", index=False)
    dim_teams.to_csv(CLEAN_DIR / "dim_teams.csv", index=False)
    dim_players.to_csv(CLEAN_DIR / "dim_players.csv", index=False)
    fact_team_results.to_csv(CLEAN_DIR / "fact_team_tournament_results.csv", index=False)
    raw_pst.to_csv(CLEAN_DIR / "fact_player_match_stats.csv", index=False)

    audit_summary = {
        "raw_team_result_rows": int(len(raw_res)),
        "clean_team_result_rows": int(len(fact_team_results)),
        "duplicate_records_removed": duplicate_rows,
        "team_spelling_variants_normalized": alias_mismatches,
        "kpi_total_points_bugs_fixed": kpi_bugs_fixed,
        "missing_player_roles_backfilled": missing_roles,
        "non_iso_date_strings_standardized": non_iso_dates,
        "missing_prize_pools_restored": missing_prizes,
        "player_match_stat_rows": int(len(raw_pst)),
    }
    return audit_summary


def execute_sql_suite() -> dict[str, pd.DataFrame]:
    """Load clean CSVs into SQLite and execute every query in sql/analytics_queries.sql."""
    db_path = OUT_DIR / "esports_analytics.db"
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    for csv_file in CLEAN_DIR.glob("*.csv"):
        table_name = csv_file.stem
        pd.read_csv(csv_file).to_sql(table_name, conn, index=False, if_exists="replace")

    sql_text = SQL_PATH.read_text(encoding="utf-8")
    statements = [s.strip() for s in sql_text.split(";") if s.strip() and not all(
        line.strip().startswith("--") or not line.strip() for line in s.strip().splitlines()
    )]

    results = {}
    output_lines = []
    for idx, stmt in enumerate(statements, start=1):
        df_res = pd.read_sql_query(stmt, conn)
        results[f"query_{idx}"] = df_res
        output_lines.append(f"=== QUERY {idx} ===\n{df_res.to_string(index=False)}\n")

    conn.close()
    (OUT_DIR / "query_results.txt").write_text("\n".join(output_lines), encoding="utf-8")
    return results


def build_dashboard_visuals(audit: dict, query_results: dict[str, pd.DataFrame]) -> dict:
    """Create a 4-panel executive dashboard preview PNG and save key metrics JSON."""
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 2, figsize=(15, 10), dpi=160)
    fig.suptitle(
        "BGMI Esports Analytics — Data Quality Audit & Team Efficiency Dashboard",
        fontsize=15, fontweight="bold", color="#1B2A4A", y=0.98
    )

    # Panel 1: Top 10 Teams Finish vs Placement Points (Stacked Bar)
    q1 = query_results["query_1"].head(10).sort_values("raw_overall_points", ascending=True)
    ax1 = axes[0, 0]
    ax1.barh(q1["team_tag"], q1["total_position_points"], color="#1B2A4A", label="Position Points")
    ax1.barh(
        q1["team_tag"], q1["total_finish_points"],
        left=q1["total_position_points"], color="#3B82F6", label="Finish Points"
    )
    ax1.set_title("Top 10 Teams: Placement vs Finish Points Breakdown", fontweight="bold")
    ax1.set_xlabel("Cumulative Grand Finals Points")
    ax1.legend(loc="lower right", fontsize=9)

    # Panel 2: Data Quality Audit Issues Fixed
    ax2 = axes[0, 1]
    audit_items = {
        "Team Name Variants": audit["team_spelling_variants_normalized"],
        "Missing Player Roles": audit["missing_player_roles_backfilled"],
        "Non-ISO Dates": audit["non_iso_date_strings_standardized"],
        "KPI Points Mismatches": audit["kpi_total_points_bugs_fixed"],
        "Duplicate Match Logs": audit["duplicate_records_removed"],
    }
    labels = list(audit_items.keys())
    vals = list(audit_items.values())
    bars = ax2.barh(labels, vals, color="#10B981")
    ax2.set_title("ETL Data Quality Issues Detected & Resolved", fontweight="bold")
    ax2.set_xlabel("Records Fixed")
    for bar, v in zip(bars, vals):
        ax2.text(v + 0.6, bar.get_y() + bar.get_height() / 2, str(v), va="center", fontweight="bold")

    # Panel 3: Map Meta — Avg Damage & Finishes per Player-Match
    q4 = query_results["query_4"]
    ax3 = axes[1, 0]
    sns.barplot(data=q4, x="map_name", y="avg_damage", hue="map_name", palette="Blues_d", legend=False, ax=ax3)
    ax3.set_title("Cross-Tournament Map Meta: Avg Damage per Player-Match", fontweight="bold")
    ax3.set_xlabel("Map")
    ax3.set_ylabel("Avg Damage")
    for p_patch, row in zip(ax3.patches, q4.itertuples()):
        ax3.text(
            p_patch.get_x() + p_patch.get_width() / 2,
            p_patch.get_height() + 4,
            f"{row.avg_damage:.0f} dmg\n({row.avg_finishes_per_player_match:.2f} elims)",
            ha="center", va="bottom", fontsize=8.5, fontweight="bold"
        )
    ax3.set_ylim(0, q4["avg_damage"].max() * 1.22)

    # Panel 4: Top Players Consistency (Finishes/Match vs Zero-Elim Rate)
    q3 = query_results["query_3"].head(12)
    ax4 = axes[1, 1]
    scatter = ax4.scatter(
        q3["zero_elim_rate_pct"], q3["finishes_per_match"],
        s=q3["avg_damage_per_match"] * 0.45, c="#F59E0B", edgecolors="#1B2A4A", alpha=0.85
    )
    for row in q3.head(6).itertuples():
        ax4.annotate(
            row.player_ign, (row.zero_elim_rate_pct, row.finishes_per_match),
            textcoords="offset points", xytext=(-4, 6), ha="center", fontsize=8
        )
    ax4.set_xlim(q3["zero_elim_rate_pct"].min() - 2.0, q3["zero_elim_rate_pct"].max() + 3.0)
    ax4.set_ylim(q3["finishes_per_match"].min() - 0.03, q3["finishes_per_match"].max() + 0.04)
    ax4.set_title("Player Consistency: Finishes/Match vs Zero-Elim Rate (%)", fontweight="bold")
    ax4.set_xlabel("Zero-Elimination Match Rate (%) — Lower is Better")
    ax4.set_ylabel("Avg Finishes per Match")

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(OUT_DIR / "eda_summary_charts.png", dpi=160)
    plt.close(fig)

    top_team = query_results["query_1"].iloc[0]
    top_player = query_results["query_3"].iloc[0]
    funnel_df = query_results["query_2"]
    total_entrants = int(funnel_df["total_entrants"].sum())
    total_finals_slots = int(funnel_df["grand_finals_slots"].sum())

    metrics = {
        "audit": audit,
        "top_ranked_team": {
            "team_name": str(top_team["team_name"]),
            "decayed_global_points": float(top_team["decayed_global_points"]),
            "raw_overall_points": int(top_team["raw_overall_points"]),
            "finish_share_pct": float(top_team["finish_share_pct"]),
        },
        "top_consistent_player": {
            "player_ign": str(top_player["player_ign"]),
            "role": str(top_player["role"]),
            "finishes_per_match": float(top_player["finishes_per_match"]),
            "zero_elim_rate_pct": float(top_player["zero_elim_rate_pct"]),
        },
        "grassroots_funnel": {
            "total_tournaments": int(funnel_df["tournaments_count"].sum()),
            "total_registered_entrants": total_entrants,
            "total_grand_finals_slots": total_finals_slots,
            "overall_finals_qualification_pct": round(100.0 * total_finals_slots / total_entrants, 2),
        },
    }
    (OUT_DIR / "summary_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


def main() -> None:
    generate_raw_datasets()
    audit = run_etl_and_audit()
    query_results = execute_sql_suite()
    metrics = build_dashboard_visuals(audit, query_results)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
