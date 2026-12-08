-- ============================================================================
-- Project 1: BGMI Esports Data Quality Audit & Team Efficiency Analytics
-- Compatible with SQLite 3.35+ / PostgreSQL / MySQL 8+ (Window Functions & CTEs)
-- ============================================================================

-- Query 1: KIE Global Rankings with Time-Decay Scoring & Finish-vs-Placement Split
-- Solves: Transparent point reconciliation vs raw un-decayed totals
WITH team_scores AS (
    SELECT
        t.team_id,
        t.team_name,
        t.team_tag,
        COUNT(DISTINCT f.tournament_id) AS grand_finals_played,
        SUM(f.wwcd) AS total_wwcd,
        SUM(f.finish_points) AS total_finish_points,
        SUM(f.position_points) AS total_position_points,
        SUM(f.total_points) AS raw_overall_points,
        ROUND(SUM(f.decayed_global_points), 1) AS decayed_global_points,
        ROUND(100.0 * SUM(f.finish_points) / NULLIF(SUM(f.total_points), 0), 1) AS finish_share_pct
    FROM fact_team_tournament_results f
    JOIN dim_teams t ON f.team_id = t.team_id
    WHERE f.stage = 'Grand Finals'
    GROUP BY t.team_id, t.team_name, t.team_tag
)
SELECT
    DENSE_RANK() OVER (ORDER BY decayed_global_points DESC) AS kie_rank,
    team_name,
    team_tag,
    grand_finals_played,
    total_wwcd,
    total_finish_points,
    total_position_points,
    raw_overall_points,
    decayed_global_points,
    finish_share_pct
FROM team_scores
ORDER BY kie_rank, raw_overall_points DESC
LIMIT 15;

-- Query 2: Grassroots-to-Pro Tournament Funnel Conversion by Tier
-- Solves: Visibility into 1,000+ team qualifier drop-off vs Grand Finals seats
SELECT
    tier,
    COUNT(*) AS tournaments_count,
    SUM(total_registered_teams) AS total_entrants,
    SUM(finals_teams) AS grand_finals_slots,
    ROUND(100.0 * SUM(finals_teams) / NULLIF(SUM(total_registered_teams), 0), 2) AS finals_qualification_rate_pct,
    ROUND(SUM(prize_pool_inr) / 100000.0, 2) AS total_prize_lakhs_inr
FROM dim_tournaments
GROUP BY tier
ORDER BY total_entrants DESC;

-- Query 3: Top Player Consistency & Efficiency Leaderboard (Beyond Raw Finishes)
-- Solves: Identifying reliable vs boom-or-bust fraggers using 0-elim and 5+ elim rates
WITH player_agg AS (
    SELECT
        p.player_id,
        p.player_ign,
        p.role,
        t.team_tag,
        SUM(pm.matches_played) AS matches_played,
        SUM(pm.finishes) AS total_finishes,
        ROUND(1.0 * SUM(pm.finishes) / NULLIF(SUM(pm.matches_played), 0), 2) AS finishes_per_match,
        ROUND(1.0 * SUM(pm.damage) / NULLIF(SUM(pm.matches_played), 0), 1) AS avg_damage_per_match,
        ROUND(100.0 * SUM(pm.zero_elim_matches) / NULLIF(SUM(pm.matches_played), 0), 1) AS zero_elim_rate_pct,
        ROUND(100.0 * SUM(pm.five_plus_elim_matches) / NULLIF(SUM(pm.matches_played), 0), 1) AS five_plus_elim_rate_pct,
        SUM(pm.mvp_awards) AS mvp_awards
    FROM fact_player_match_stats pm
    JOIN dim_players p ON pm.player_id = p.player_id
    JOIN dim_teams t ON pm.team_id = t.team_id
    GROUP BY p.player_id, p.player_ign, p.role, t.team_tag
    HAVING SUM(pm.matches_played) >= 20
)
SELECT
    RANK() OVER (ORDER BY finishes_per_match DESC, zero_elim_rate_pct ASC) AS efficiency_rank,
    player_ign,
    team_tag,
    role,
    matches_played,
    total_finishes,
    finishes_per_match,
    avg_damage_per_match,
    zero_elim_rate_pct,
    five_plus_elim_rate_pct,
    mvp_awards
FROM player_agg
ORDER BY efficiency_rank
LIMIT 15;

-- Query 4: Map-by-Map Meta Performance (Erangel vs Miramar vs Rondo)
-- Solves: Global cross-tournament map analytics missing from live hubs
SELECT
    map_name,
    SUM(matches_played) AS player_match_appearances,
    ROUND(1.0 * SUM(finishes) / NULLIF(SUM(matches_played), 0), 2) AS avg_finishes_per_player_match,
    ROUND(1.0 * SUM(damage) / NULLIF(SUM(matches_played), 0), 1) AS avg_damage,
    ROUND(1.0 * SUM(survival_minutes) / NULLIF(SUM(matches_played), 0), 2) AS avg_survival_mins
FROM fact_player_match_stats
GROUP BY map_name
ORDER BY avg_damage DESC;

-- Query 5: Role-Level Performance & Rising Star Scouting Pipeline
-- Solves: Fixing missing Support/Sniper/Flex role analytics & quantifying Rising Star impact
SELECT
    p.role,
    COUNT(DISTINCT p.player_id) AS player_count,
    COUNT(DISTINCT CASE WHEN p.is_rising_star = 1 THEN p.player_id END) AS rising_star_athletes,
    ROUND(1.0 * SUM(pm.finishes) / NULLIF(SUM(pm.matches_played), 0), 2) AS avg_finishes_per_match,
    ROUND(1.0 * SUM(pm.damage) / NULLIF(SUM(pm.matches_played), 0), 1) AS avg_damage_per_match,
    ROUND(1.0 * SUM(pm.survival_minutes) / NULLIF(SUM(pm.matches_played), 0), 2) AS avg_survival_mins
FROM dim_players p
JOIN fact_player_match_stats pm ON p.player_id = pm.player_id
GROUP BY p.role
ORDER BY avg_damage_per_match DESC;
