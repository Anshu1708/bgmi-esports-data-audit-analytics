import os, json
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(BASE, "outputs", "assets", "dashboard_data.json")
OUT_HTML = os.path.join(BASE, "outputs", "dashboard.html")

with open(JSON_PATH, "r", encoding="utf-8") as f:
    data_obj = json.load(f)

for p in data_obj.get("players", []):
    rel = p.get("photo")
    is_cut = False
    if rel:
        fpath = os.path.join(BASE, "outputs", rel.replace("/", os.sep))
        if os.path.exists(fpath) and rel.lower().endswith(".png"):
            try:
                im = Image.open(fpath).convert("RGBA")
                corners = [
                    im.getpixel((0, 0))[3],
                    im.getpixel((im.width - 1, 0))[3],
                    im.getpixel((0, im.height - 1))[3],
                    im.getpixel((im.width - 1, im.height - 1))[3],
                ]
                is_cut = min(corners) < 30
            except Exception:
                is_cut = False
    p["is_cutout"] = is_cut

data_str = json.dumps(data_obj, ensure_ascii=False)

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>BGMI Esports · KIE Global Circuit App Dashboard</title>
<style>
  :root {
    --org-primary: #00B4FF;
    --org-secondary: #F59E0B;
    --org-bg: #061D3D;
    --opp-primary: #E11D48;
    --opp-secondary: #FBBF24;
    --canvas-bg: #071121;
    --card-bg: rgba(11, 23, 46, 0.84);
    --card-border: rgba(255, 255, 255, 0.10);
    --text-main: #F8FAFC;
    --text-muted: #94A3B8;
    --green: #22C55E;
    --lime: #A3E635;
    --red: #EF4444;
    --amber: #F59E0B;
    --cyan: #38BDF8;
    --font: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
  }

  * { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    font-family: var(--font);
    background: radial-gradient(circle at 20% 0%, #0f1f40 0%, #060d1c 55%, #040812 100%);
    color: var(--text-main);
    min-height: 100vh;
    overflow-x: hidden;
    font-variant-numeric: tabular-nums;
  }

  /* App Frame */
  .app-shell {
    max-width: 1480px;
    margin: 10px auto;
    border-radius: 16px;
    overflow: hidden;
    background: #081224;
    border: 1px solid rgba(255,255,255,0.12);
    box-shadow: 0 24px 70px rgba(0,0,0,0.65);
    display: flex;
    flex-direction: column;
    min-height: calc(100vh - 20px);
  }

  /* Top App Bar (Peace Awodoye Style) */
  .topbar {
    height: 52px;
    background: linear-gradient(90deg, #060e1e 0%, #0a1830 50%, #060e1e 100%);
    border-bottom: 1px solid rgba(255,255,255,0.1);
    padding: 0 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    position: sticky;
    top: 0;
    z-index: 40;
  }

  .brand-left {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
    flex: 1;
  }

  .brand-title {
    display: flex;
    align-items: center;
    gap: 7px;
    font-weight: 700;
    font-size: 12.5px;
    letter-spacing: 0.25px;
    color: #fff;
    white-space: nowrap;
    padding-right: 9px;
    border-right: 1px solid rgba(255,255,255,0.14);
  }

  .brand-title img {
    width: 22px;
    height: 22px;
    object-fit: contain;
  }

  .org-pills {
    display: flex;
    align-items: center;
    gap: 5px;
    overflow: hidden;
    flex-shrink: 1;
    min-width: 0;
  }
  .org-pills::-webkit-scrollbar { display: none; }

  .org-pill {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 4px 8px;
    border-radius: 999px;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    color: #CBD5E1;
    font-size: 11.5px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s ease;
    white-space: nowrap;
  }
  .org-pill:hover {
    background: rgba(255,255,255,0.1);
    color: #fff;
  }
  .org-pill.active {
    background: color-mix(in srgb, var(--org-primary) 26%, #0b1930);
    border-color: var(--org-primary);
    color: #fff;
    box-shadow: 0 0 14px color-mix(in srgb, var(--org-primary) 40%, transparent);
  }

  .org-select-wrap {
    position: relative;
    display: inline-flex;
    align-items: center;
  }

  .org-dropdown {
    background: rgba(255,255,255,0.06);
    color: #E2E8F0;
    border: 1px solid rgba(255,255,255,0.14);
    border-radius: 999px;
    padding: 4px 9px;
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
    outline: none;
    max-width: 175px;
  }
  .org-dropdown option {
    background: #0b172e;
    color: #F8FAFC;
  }

  .nav-right {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-shrink: 0;
  }

  .screen-tabs {
    display: flex;
    align-items: center;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 999px;
    padding: 3px;
    gap: 2px;
  }

  .tab-btn {
    background: transparent;
    border: none;
    color: #94A3B8;
    font-size: 12px;
    font-weight: 600;
    padding: 5px 11px;
    border-radius: 999px;
    cursor: pointer;
    transition: all 0.2s ease;
    white-space: nowrap;
  }
  .tab-btn:hover { color: #fff; }
  .tab-btn.active {
    background: linear-gradient(135deg, var(--org-primary), color-mix(in srgb, var(--org-primary) 65%, #1e40af));
    color: #fff;
    box-shadow: 0 2px 10px color-mix(in srgb, var(--org-primary) 45%, transparent);
  }

  .season-tag {
    font-size: 11px;
    color: #94A3B8;
    padding: 4px 9px;
    border-radius: 8px;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.07);
    white-space: nowrap;
  }

  /* Logo & Avatar Helpers */
  .logo-img {
    width: 22px;
    height: 22px;
    object-fit: contain;
    flex-shrink: 0;
    filter: drop-shadow(0 1px 3px rgba(0,0,0,0.65));
  }
  .logo-img.light-badge {
    filter: drop-shadow(0 0 2px rgba(255,255,255,0.85)) drop-shadow(0 1px 3px rgba(0,0,0,0.7));
  }
  .logo-fallback {
    width: 22px;
    height: 22px;
    border-radius: 6px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 9px;
    font-weight: 800;
    color: #fff;
    flex-shrink: 0;
  }

  .avatar-circle {
    border-radius: 50%;
    object-fit: cover;
    object-position: top center;
    background: radial-gradient(circle at 50% 25%, rgba(255,255,255,0.18), rgba(15,23,42,0.95));
    border: 1.5px solid rgba(255,255,255,0.22);
    flex-shrink: 0;
  }
  .avatar-fallback {
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    color: #fff;
    background: linear-gradient(135deg, rgba(56,189,248,0.35), rgba(15,23,42,0.95));
    border: 1.5px solid rgba(255,255,255,0.22);
    flex-shrink: 0;
  }

  /* Main Stage */
  .stage {
    flex: 1;
    position: relative;
    transition: background 0.35s ease;
  }

  .screen {
    display: none;
    padding: 12px 16px 14px;
    min-height: 750px;
    animation: fadeUp 0.28s ease;
  }
  .screen.active { display: block; }

  @keyframes fadeUp {
    from { opacity: 0; transform: translateY(6px); }
    to { opacity: 1; transform: translateY(0); }
  }

  .glass-card {
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 12px;
    backdrop-filter: blur(12px);
    box-shadow: 0 10px 28px rgba(0,0,0,0.32);
  }

  /* ================= SCREEN 1: OVERVIEW ================= */
  .screen-overview {
    background: radial-gradient(circle at 12% 10%, rgba(126, 34, 206, 0.28) 0%, rgba(36, 0, 46, 0.85) 36%, #0c0d24 100%);
  }

  .ov-top-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    margin-bottom: 10px;
    flex-wrap: wrap;
  }

  .ov-banner {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .ov-banner-badge {
    width: 46px;
    height: 46px;
    border-radius: 12px;
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.16);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 5px;
  }
  .ov-banner-badge img { width: 100%; height: 100%; object-fit: contain; }
  .ov-banner h1 { font-size: 20px; font-weight: 800; letter-spacing: -0.3px; }
  .ov-banner p { font-size: 11.5px; color: #CBD5E1; margin-top: 2px; }

  .ov-filter-bar {
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .ov-filter-bar select {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.16);
    color: #fff;
    padding: 6px 11px;
    border-radius: 10px;
    font-size: 11.5px;
    font-weight: 600;
    cursor: pointer;
  }
  .ov-filter-bar select option { background: #1e0a36; color: #fff; }

  .ov-featured-strip {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 9px;
    margin-bottom: 10px;
  }
  .ov-club-card {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 12px;
    padding: 8px 10px;
    display: flex;
    align-items: center;
    gap: 10px;
    cursor: pointer;
    transition: all 0.2s ease;
    position: relative;
    overflow: hidden;
  }
  .ov-club-card:hover {
    transform: translateY(-2px);
    background: rgba(255,255,255,0.11);
    border-color: rgba(255,255,255,0.28);
  }
  .ov-club-card.selected {
    border-color: var(--org-primary);
    box-shadow: 0 0 18px color-mix(in srgb, var(--org-primary) 35%, transparent);
  }
  .ov-club-card .club-logo-lg { width: 38px; height: 38px; object-fit: contain; }
  .ov-club-card .club-name { font-size: 13px; font-weight: 700; color: #fff; }
  .ov-club-card .club-sub { font-size: 11px; color: #CBD5E1; margin-top: 2px; }
  .ov-club-card .club-rank-pill {
    margin-left: auto;
    font-size: 11px;
    font-weight: 800;
    padding: 3px 8px;
    border-radius: 999px;
    background: rgba(255,255,255,0.1);
    color: #FDE047;
  }

  .ov-main-grid {
    display: grid;
    grid-template-columns: 1.38fr 1fr;
    gap: 14px;
    align-items: stretch;
  }

  .ov-left-col {
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .ov-chart-card {
    padding: 14px 16px;
    background: rgba(28, 7, 46, 0.72);
    border: 1px solid rgba(255,255,255,0.11);
    border-radius: 12px;
  }
  .card-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 10px;
  }
  .card-title { font-size: 13.5px; font-weight: 700; color: #fff; }
  .card-sub { font-size: 11px; color: #94A3B8; }
  .cat-jump-btn {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(56,189,248,0.38);
    color: #E2E8F0;
    padding: 3px 9px;
    border-radius: 999px;
    font-size: 10.5px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.2s ease;
    white-space: nowrap;
  }
  .cat-jump-btn:hover {
    background: rgba(56,189,248,0.22);
    border-color: #38BDF8;
    color: #fff;
  }

  .ov-leaders-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    flex: 1;
  }

  .leader-card {
    background: rgba(28, 7, 46, 0.74);
    border: 1px solid rgba(255,255,255,0.11);
    border-radius: 12px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .leader-hero {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding-bottom: 8px;
    border-bottom: 1px solid rgba(255,255,255,0.09);
  }
  .leader-hero-left { display: flex; align-items: center; gap: 9px; min-width: 0; }
  .leader-hero-name { font-size: 13px; font-weight: 700; color: #fff; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .leader-hero-org { font-size: 10.5px; color: #CBD5E1; display: flex; align-items: center; gap: 4px; margin-top: 2px; }
  .leader-hero-val { font-size: 26px; font-weight: 800; color: #00FF85; line-height: 1; }
  .leader-list { display: flex; flex-direction: column; gap: 6px; }
  .leader-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 11.5px;
    padding: 4px 6px;
    border-radius: 7px;
    background: rgba(255,255,255,0.03);
  }
  .leader-row-left { display: flex; align-items: center; gap: 6px; min-width: 0; }
  .leader-row-val { font-weight: 700; color: #F8FAFC; }

  .standings-card {
    background: rgba(26, 6, 44, 0.78);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 12px;
    padding: 12px 14px;
    display: flex;
    flex-direction: column;
  }

  .standings-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 11.5px;
  }
  .standings-table th {
    text-align: left;
    color: #94A3B8;
    font-weight: 600;
    padding: 4px 5px;
    border-bottom: 1px solid rgba(255,255,255,0.12);
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.4px;
  }
  .standings-table th.num, .standings-table td.num { text-align: right; }
  .standings-table tbody tr {
    border-bottom: 1px solid rgba(255,255,255,0.05);
    cursor: pointer;
    transition: background 0.15s ease;
  }
  .standings-table tbody tr:hover { background: rgba(255,255,255,0.07); }
  .standings-table tbody tr.active-row {
    background: color-mix(in srgb, var(--org-primary) 22%, transparent);
  }
  .standings-table td { padding: 3.1px 5px; vertical-align: middle; }

  .team-cell {
    display: flex;
    align-items: center;
    gap: 7px;
    font-weight: 600;
    color: #fff;
  }
  .form-dots { display: inline-flex; gap: 3px; align-items: center; }
  .form-dot {
    width: 14px;
    height: 14px;
    border-radius: 4px;
    font-size: 8.5px;
    font-weight: 800;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    color: #061121;
  }
  .dot-win { background: #22C55E; }
  .dot-top { background: #38BDF8; }
  .dot-mid { background: #F59E0B; }
  .dot-low { background: #64748B; color: #fff; }

  /* ================= SCREEN 2: LAN ARENA ================= */
  .screen-arena {
    background: radial-gradient(circle at 38% 35%, color-mix(in srgb, var(--org-primary) 22%, #091326) 0%, #071121 68%);
    position: relative;
  }

  .arena-grid {
    display: grid;
    grid-template-columns: 1.52fr 0.92fr;
    gap: 14px;
    align-items: stretch;
  }

  .arena-hero-panel {
    position: relative;
    border-radius: 14px;
    overflow: hidden;
    background: #091326;
    border: 1px solid rgba(255,255,255,0.12);
    min-height: 515px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }

  .arena-bg-wrap {
    position: absolute;
    inset: 0;
    overflow: hidden;
  }
  .arena-bg-img {
    width: 82%;
    height: 100%;
    object-fit: cover;
    object-position: center;
    opacity: 0.94;
    transition: transform 0.65s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.5s ease;
    mask-image: radial-gradient(ellipse at 42% 52%, rgba(0,0,0,1) 52%, rgba(0,0,0,0.08) 96%);
    -webkit-mask-image: radial-gradient(ellipse at 42% 52%, rgba(0,0,0,1) 52%, rgba(0,0,0,0.08) 96%);
  }
  .arena-bg-wrap.zooming .arena-bg-img {
    transform: scale(1.38);
    opacity: 0.15;
  }

  .arena-header-overlay {
    position: relative;
    z-index: 4;
    padding: 16px 18px;
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .arena-header-overlay img.org-crest-lg {
    width: 48px;
    height: 48px;
    object-fit: contain;
    filter: drop-shadow(0 4px 12px rgba(0,0,0,0.65));
  }
  .arena-title { font-size: 24px; font-weight: 800; letter-spacing: -0.4px; }
  .arena-sub { font-size: 12px; color: #CBD5E1; margin-top: 2px; }

  /* Floating hotspots over 3D LAN Arena */
  .arena-hotspot {
    position: absolute;
    z-index: 6;
    background: rgba(8, 17, 36, 0.85);
    border: 1px solid rgba(255,255,255,0.22);
    color: #fff;
    padding: 6px 12px;
    border-radius: 999px;
    font-size: 11.5px;
    font-weight: 700;
    cursor: pointer;
    backdrop-filter: blur(8px);
    box-shadow: 0 6px 18px rgba(0,0,0,0.45);
    display: inline-flex;
    align-items: center;
    gap: 6px;
    transition: all 0.2s ease;
  }
  .arena-hotspot:hover {
    background: var(--org-primary);
    border-color: #fff;
    transform: translateY(-2px) scale(1.04);
  }
  .arena-hotspot::before {
    content: "";
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--org-secondary);
    box-shadow: 0 0 8px var(--org-secondary);
  }

  /* Full-body Star Player Cutout beside the Arena (matches Peace's Chelsea player) */
  .arena-star-cutout {
    position: absolute;
    right: 12px;
    bottom: 92px;
    width: 245px;
    height: 360px;
    z-index: 5;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-end;
    pointer-events: none;
  }
  .arena-star-glow {
    position: absolute;
    bottom: 14px;
    width: 170px;
    height: 38px;
    border-radius: 50%;
    background: radial-gradient(ellipse, color-mix(in srgb, var(--org-primary) 55%, transparent), transparent 72%);
    filter: blur(6px);
  }
  .arena-star-img {
    max-height: 325px;
    max-width: 235px;
    object-fit: contain;
    object-position: bottom center;
    filter: drop-shadow(0 12px 24px rgba(0,0,0,0.75));
    position: relative;
    z-index: 2;
  }
  .arena-star-arch {
    width: 196px;
    height: 256px;
    border-radius: 98px 98px 18px 18px;
    padding: 4px;
    background: linear-gradient(180deg, color-mix(in srgb, var(--org-primary) 50%, #fff), rgba(10, 18, 36, 0.92));
    box-shadow: 0 18px 38px rgba(0,0,0,0.72), 0 0 26px color-mix(in srgb, var(--org-primary) 34%, transparent);
    position: relative;
    z-index: 2;
    overflow: hidden;
  }
  .arena-star-arch img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: top center;
    border-radius: 94px 94px 14px 14px;
    display: block;
    filter: contrast(1.03) saturate(1.05);
  }
  .arena-star-arch::after {
    content: "";
    position: absolute;
    inset: 4px;
    border-radius: 94px 94px 14px 14px;
    background: linear-gradient(180deg, transparent 58%, rgba(6, 14, 30, 0.72) 100%);
    pointer-events: none;
  }
  .arena-star-badge {
    position: relative;
    z-index: 3;
    background: rgba(7, 17, 33, 0.88);
    border: 1px solid var(--org-primary);
    border-radius: 10px;
    padding: 5px 10px;
    text-align: center;
    margin-top: -12px;
    backdrop-filter: blur(8px);
  }
  .arena-star-badge strong { font-size: 12px; color: #fff; display: block; }
  .arena-star-badge span { font-size: 10px; color: var(--org-secondary); font-weight: 600; }

  /* 4-Man Active Squad Strip at Bottom of Arena Hero */
  .arena-squad-strip {
    position: relative;
    z-index: 7;
    margin: 0 14px 14px;
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
  }
  .squad-mini-card {
    background: rgba(7, 16, 34, 0.86);
    border: 1px solid rgba(255,255,255,0.13);
    border-radius: 10px;
    padding: 7px 9px;
    display: flex;
    align-items: center;
    gap: 8px;
    backdrop-filter: blur(10px);
    transition: all 0.2s ease;
  }
  .squad-mini-card:hover {
    border-color: var(--org-primary);
    transform: translateY(-2px);
  }
  .squad-mini-card .p-ign { font-size: 12px; font-weight: 700; color: #fff; }
  .squad-mini-card .p-role { font-size: 10px; color: #94A3B8; }
  .squad-mini-card .p-stat { margin-left: auto; font-size: 11px; font-weight: 700; color: var(--org-secondary); }

  /* Right Column on Arena */
  .arena-right-col {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .arena-stat-card {
    padding: 15px 16px;
  }
  .big-hero-num {
    font-size: 42px;
    font-weight: 800;
    line-height: 1;
    color: #fff;
    letter-spacing: -1px;
  }
  .stat-sub-line {
    font-size: 12.5px;
    color: #CBD5E1;
    margin-top: 6px;
  }
  .stat-pill-row {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-top: 10px;
  }
  .mini-pill {
    padding: 4px 9px;
    border-radius: 8px;
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.09);
    font-size: 11px;
    color: #E2E8F0;
    font-weight: 600;
  }

  .avg-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 12px;
    margin-top: 8px;
  }
  .avg-table th {
    text-align: right;
    color: #94A3B8;
    font-size: 10.5px;
    font-weight: 600;
    padding-bottom: 6px;
    border-bottom: 1px solid rgba(255,255,255,0.1);
  }
  .avg-table th:first-child { text-align: left; }
  .avg-table td {
    padding: 6px 0;
    border-bottom: 1px solid rgba(255,255,255,0.05);
    text-align: right;
    color: #CBD5E1;
  }
  .avg-table td:first-child { text-align: left; color: #E2E8F0; font-weight: 500; }
  .avg-table td.hi { color: #fff; font-weight: 700; }

  /* Bottom Full-Width Strip (Every Tournament Run) */
  .arena-timeline-card {
    margin-top: 14px;
    padding: 13px 16px;
  }
  .timeline-bars {
    display: grid;
    grid-template-columns: repeat(8, 1fr);
    gap: 10px;
    margin-top: 12px;
    align-items: end;
    height: 112px;
  }
  .t-col {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 5px;
    height: 100%;
    justify-content: flex-end;
    cursor: pointer;
  }
  .t-bar-wrap {
    width: 100%;
    max-width: 72px;
    height: 76px;
    background: rgba(255,255,255,0.04);
    border-radius: 7px;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
    overflow: hidden;
    position: relative;
    border: 1px solid rgba(255,255,255,0.08);
  }
  .t-bar-pos { background: #38BDF8; width: 100%; transition: height 0.35s ease; }
  .t-bar-fin { background: var(--org-secondary); width: 100%; transition: height 0.35s ease; }
  .t-rank-tag {
    position: absolute;
    top: 4px;
    right: 5px;
    font-size: 9.5px;
    font-weight: 800;
    padding: 1px 5px;
    border-radius: 4px;
    background: rgba(6,13,28,0.82);
    color: #fff;
  }
  .t-label { font-size: 10.5px; color: #CBD5E1; font-weight: 600; text-align: center; }

  /* ================= SCREEN 3: MAP COMBAT (PITCH SHOT MAP STYLE) ================= */
  .screen-map {
    background-size: cover;
    background-position: center;
    position: relative;
  }
  .screen-map::before {
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(90deg, rgba(8, 22, 16, 0.88) 0%, rgba(10, 28, 20, 0.65) 48%, rgba(8, 20, 14, 0.25) 100%);
    pointer-events: none;
  }
  .map-inner {
    position: relative;
    z-index: 2;
    display: grid;
    grid-template-columns: 1.05fr 1.15fr;
    gap: 16px;
    min-height: 710px;
  }
  .map-left-col {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .map-glass {
    background: rgba(8, 22, 17, 0.82);
    border: 1px solid rgba(163, 230, 53, 0.2);
    border-radius: 12px;
    padding: 13px 15px;
    backdrop-filter: blur(12px);
  }
  .scrubber-bar {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-top: 8px;
  }
  .play-btn {
    background: #A3E635;
    color: #09170f;
    border: none;
    border-radius: 999px;
    padding: 5px 13px;
    font-size: 11.5px;
    font-weight: 800;
    cursor: pointer;
    flex-shrink: 0;
  }
  .play-btn:hover { background: #bef264; }
  .scrubber-range {
    flex: 1;
    accent-color: #A3E635;
    cursor: pointer;
  }

  .map-bottom-split {
    display: grid;
    grid-template-columns: 1fr 1.08fr;
    gap: 12px;
    flex: 1;
  }

  .hbar-row {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 7px;
    font-size: 11.5px;
  }
  .hbar-label {
    width: 92px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    color: #E2E8F0;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 5px;
  }
  .hbar-track {
    flex: 1;
    height: 8px;
    border-radius: 999px;
    background: rgba(255,255,255,0.08);
    overflow: hidden;
  }
  .hbar-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #65A30D, #A3E635);
    transition: width 0.35s ease;
  }
  .hbar-val { width: 38px; text-align: right; font-weight: 700; color: #fff; font-size: 11px; }

  .map-right-col {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .map-kpi-cluster {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    background: rgba(8, 22, 17, 0.78);
    border: 1px solid rgba(255,255,255,0.14);
    border-radius: 12px;
    padding: 12px 14px;
    backdrop-filter: blur(10px);
  }
  .mk-val { font-size: 26px; font-weight: 800; color: #A3E635; line-height: 1.05; }
  .mk-lbl { font-size: 10.5px; color: #CBD5E1; margin-top: 3px; }

  .drop-zone-canvas {
    position: relative;
    flex: 1;
    margin: 12px 0;
    border-radius: 14px;
    border: 1px dashed rgba(255,255,255,0.22);
    background: rgba(6, 18, 13, 0.25);
    overflow: hidden;
    min-height: 440px;
  }
  .drop-node {
    position: absolute;
    transform: translate(-50%, -50%);
    border-radius: 50%;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 10.5px;
    color: #fff;
    transition: all 0.22s ease;
    box-shadow: 0 0 18px rgba(0,0,0,0.65);
  }
  .drop-node:hover, .drop-node.active {
    transform: translate(-50%, -50%) scale(1.16);
    z-index: 10;
  }
  .drop-node-label {
    position: absolute;
    top: calc(100% + 4px);
    left: 50%;
    transform: translateX(-50%);
    white-space: nowrap;
    font-size: 10px;
    font-weight: 700;
    background: rgba(6, 14, 10, 0.85);
    padding: 2px 6px;
    border-radius: 5px;
    color: #F8FAFC;
    border: 1px solid rgba(255,255,255,0.14);
  }

  .map-detail-toast {
    background: rgba(8, 22, 17, 0.88);
    border: 1px solid rgba(163, 230, 53, 0.35);
    border-radius: 12px;
    padding: 10px 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    font-size: 12px;
    backdrop-filter: blur(10px);
  }

  /* ================= SCREEN 4: PRIZE & AUDIT (APPLE WALLET STACK) ================= */
  .screen-wallet {
    background: radial-gradient(circle at 25% 20%, color-mix(in srgb, var(--org-primary) 20%, #09152b) 0%, #060f1f 75%);
  }
  .wallet-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 18px;
  }
  .wallet-grid {
    display: grid;
    grid-template-columns: 0.92fr 1.28fr;
    gap: 20px;
    align-items: start;
  }
  .wallet-stack-col {
    display: flex;
    flex-direction: column;
    gap: 14px;
  }
  .wallet-stack {
    position: relative;
    height: 404px;
    padding-top: 4px;
  }
  .w-card {
    position: absolute;
    left: 0;
    right: 0;
    height: 190px;
    border-radius: 18px;
    padding: 15px 22px 18px;
    cursor: pointer;
    transition: all 0.35s cubic-bezier(0.22, 1, 0.36, 1);
    box-shadow: 0 -4px 18px rgba(0,0,0,0.38), 0 14px 32px rgba(0,0,0,0.48);
    border: 1px solid rgba(255,255,255,0.22);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    overflow: hidden;
  }
  .w-card.is-active {
    border-color: rgba(255,255,255,0.48);
    box-shadow: 0 20px 44px rgba(0,0,0,0.62), 0 0 24px rgba(255,255,255,0.12);
  }
  .w-card-preview {
    font-size: 11.5px;
    font-weight: 800;
    color: rgba(255,255,255,0.92);
    background: rgba(0,0,0,0.22);
    padding: 2px 9px;
    border-radius: 999px;
    border: 1px solid rgba(255,255,255,0.2);
  }
  .w-card:hover { filter: brightness(1.06); }
  .w-card-chip {
    width: 34px;
    height: 24px;
    border-radius: 6px;
    background: linear-gradient(135deg, rgba(255,255,255,0.55), rgba(255,255,255,0.18));
    border: 1px solid rgba(255,255,255,0.4);
  }
  .w-card-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .w-card-label {
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.3px;
    color: rgba(255,255,255,0.92);
  }
  .w-card-big {
    font-size: 38px;
    font-weight: 800;
    color: #fff;
    letter-spacing: -0.8px;
    line-height: 1.05;
  }
  .w-card-sub {
    font-size: 12px;
    color: rgba(255,255,255,0.85);
    margin-top: 4px;
  }

  .wallet-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .w-pill-btn {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.12);
    color: #CBD5E1;
    padding: 6px 12px;
    border-radius: 999px;
    font-size: 11.5px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s ease;
  }
  .w-pill-btn.active {
    background: var(--org-primary);
    color: #fff;
    border-color: #fff;
  }

  .wallet-detail-panel {
    padding: 20px 22px;
    min-height: 460px;
  }
  .wd-bar-row {
    margin-bottom: 12px;
  }
  .wd-bar-head {
    display: flex;
    justify-content: space-between;
    font-size: 12.5px;
    margin-bottom: 5px;
  }
  .wd-track {
    height: 12px;
    border-radius: 999px;
    background: rgba(255,255,255,0.08);
    overflow: hidden;
  }
  .wd-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, var(--org-primary), var(--org-secondary));
    transition: width 0.4s ease;
  }
  .two-col-ledger {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
    margin-top: 14px;
  }
  .ledger-box {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px;
    padding: 12px;
  }
  .ledger-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 6px 0;
    border-bottom: 1px solid rgba(255,255,255,0.05);
    font-size: 12px;
  }
  .ledger-item:last-child { border-bottom: none; }

  /* ================= SCREEN 5: SQUAD DUEL (NEXT MATCH STYLE) ================= */
  .screen-duel {
    background: radial-gradient(circle at 50% 10%, #0e2042 0%, #060f1f 80%);
  }
  .duel-top {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 16px;
    margin-bottom: 14px;
    flex-wrap: wrap;
  }
  .duel-vs-title {
    text-align: center;
  }
  .duel-vs-title h2 { font-size: 22px; font-weight: 800; letter-spacing: -0.3px; }
  .duel-vs-title p { font-size: 11.5px; color: #94A3B8; margin-top: 2px; }

  .duel-select {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.18);
    color: #fff;
    padding: 6px 11px;
    border-radius: 10px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
  }
  .duel-select option { background: #0a1730; color: #fff; }

  .duel-3col {
    display: grid;
    grid-template-columns: 0.92fr 1.24fr 0.92fr;
    gap: 14px;
    align-items: stretch;
  }

  .duel-side-card {
    padding: 14px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .duel-club-banner {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid rgba(255,255,255,0.14);
  }
  .duel-form-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 11.5px;
    padding: 5px 0;
    border-bottom: 1px solid rgba(255,255,255,0.06);
  }
  .finding-bullet {
    font-size: 11.5px;
    color: #CBD5E1;
    padding: 5px 8px;
    border-radius: 8px;
    background: rgba(255,255,255,0.03);
    margin-bottom: 6px;
    display: flex;
    gap: 7px;
    align-items: flex-start;
  }
  .f-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    margin-top: 4px;
    flex-shrink: 0;
  }

  .duel-center-col {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .duel-pitch-box {
    position: relative;
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(255,255,255,0.16);
    background: linear-gradient(180deg, rgba(16, 46, 30, 0.92), rgba(9, 28, 19, 0.96));
    min-height: 335px;
    padding: 14px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
    align-items: center;
  }
  .duel-pitch-box::after {
    content: "";
    position: absolute;
    left: 50%;
    top: 12px;
    bottom: 12px;
    width: 1px;
    background: rgba(255,255,255,0.22);
  }
  .duel-pitch-box::before {
    content: "";
    position: absolute;
    left: 50%;
    top: 50%;
    width: 86px;
    height: 86px;
    transform: translate(-50%, -50%);
    border-radius: 50%;
    border: 1px solid rgba(255,255,255,0.2);
    pointer-events: none;
  }
  .duel-squad-nodes {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    position: relative;
    z-index: 2;
  }
  .player-node {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 4px;
  }
  .player-node .node-name {
    font-size: 11px;
    font-weight: 700;
    color: #fff;
    background: rgba(6,13,26,0.82);
    padding: 2px 7px;
    border-radius: 999px;
    border: 1px solid rgba(255,255,255,0.14);
  }
  .player-node .node-meta {
    font-size: 9.5px;
    color: #A3E635;
    font-weight: 700;
  }

  .h2h-card {
    padding: 13px 15px;
  }
  .h2h-row {
    margin-bottom: 9px;
  }
  .h2h-labels {
    display: flex;
    justify-content: space-between;
    font-size: 11.5px;
    font-weight: 700;
    margin-bottom: 4px;
  }
  .h2h-track {
    height: 9px;
    border-radius: 999px;
    background: rgba(255,255,255,0.08);
    display: flex;
    overflow: hidden;
    gap: 2px;
  }
  .h2h-bar-a { height: 100%; border-radius: 999px 0 0 999px; transition: width 0.35s ease; }
  .h2h-bar-b { height: 100%; border-radius: 0 999px 999px 0; transition: width 0.35s ease; }

  .app-footer {
    padding: 8px 18px;
    border-top: 1px solid rgba(255,255,255,0.07);
    background: #050c19;
    font-size: 11px;
    color: #64748B;
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
  }

  @media (max-width: 1120px) {
    .ov-main-grid, .arena-grid, .map-inner, .wallet-grid, .duel-3col {
      grid-template-columns: 1fr;
    }
    .ov-featured-strip { grid-template-columns: repeat(2, 1fr); }
    .ov-leaders-grid { grid-template-columns: 1fr; }
    .arena-star-cutout { display: none; }
  }
</style>
</head>
<body>

<div class="app-shell">
  <!-- TOP APP BAR -->
  <header class="topbar">
    <div class="brand-left">
      <div class="brand-title">
        <img src="assets/logos/TRN_BGIS.png" alt="BGIS" onerror="this.style.display='none'" />
        <span>BGMI Pro Circuit</span>
      </div>
      <div class="org-pills" id="topOrgPills"></div>
      <div class="org-select-wrap">
        <select class="org-dropdown" id="allOrgsDropdown" title="Select any of 20 canonical BGMI organizations"></select>
      </div>
    </div>
    <div class="nav-right">
      <div class="screen-tabs" id="screenTabs">
        <button class="tab-btn active" data-screen="overview">Overview</button>
        <button class="tab-btn" data-screen="arena">LAN Arena</button>
        <button class="tab-btn" data-screen="map">Map Combat</button>
        <button class="tab-btn" data-screen="wallet">Prize &amp; Audit</button>
        <button class="tab-btn" data-screen="duel">Squad Duel</button>
      </div>
      <div class="season-tag">KIE 2025–2026</div>
    </div>
  </header>

  <main class="stage">
    <!-- SCREEN 1: OVERVIEW -->
    <section class="screen screen-overview active" id="screen-overview"></section>

    <!-- SCREEN 2: LAN ARENA -->
    <section class="screen screen-arena" id="screen-arena"></section>

    <!-- SCREEN 3: MAP COMBAT -->
    <section class="screen screen-map" id="screen-map"></section>

    <!-- SCREEN 4: PRIZE & AUDIT -->
    <section class="screen screen-wallet" id="screen-wallet"></section>

    <!-- SCREEN 5: SQUAD DUEL -->
    <section class="screen screen-duel" id="screen-duel"></section>
  </main>

  <footer class="app-footer">
    <span>Anshu Chaudhary · BGMI Esports Star Schema Analytics (8 Tournaments · 20 Orgs · 80 Athletes · 1,536 Map Logs)</span>
    <span>Official org crests &amp; pro tournament portraits sourced from Liquipedia (mapped onto audited TM01–TM20 dataset)</span>
  </footer>
</div>

<script>
window.__BGMI_DATA__ = __EMBEDDED_DATA__;

(function () {
  const D = window.__BGMI_DATA__;

  // Index helpers
  const teamById = Object.fromEntries(D.teams.map(t => [t.team_id, t]));
  const tourneyById = Object.fromEntries(D.tournaments.map(t => [t.tournament_id, t]));
  const playersByTeam = {};
  D.players.forEach(p => {
    (playersByTeam[p.team_id] = playersByTeam[p.team_id] || []).push(p);
  });

  // Compute global team aggregates (respecting optional tournament filter on Overview)
  function computeTeamStandings(tourneyFilter = "ALL") {
    const map = {};
    D.teams.forEach(t => {
      map[t.team_id] = {
        ...t,
        finals: 0,
        wwcd: 0,
        finish_pts: 0,
        pos_pts: 0,
        raw_pts: 0,
        decayed_pts: 0,
        prize_inr: 0,
        ranks: [],
        events: []
      };
    });
    const rows = tourneyFilter === "ALL"
      ? D.team_results
      : D.team_results.filter(r => r.tournament_id === tourneyFilter);

    rows.forEach(r => {
      const m = map[r.team_id];
      if (!m) return;
      m.finals += 1;
      m.wwcd += r.wwcd;
      m.finish_pts += r.finish_points;
      m.pos_pts += r.position_points;
      m.raw_pts += r.total_points;
      m.decayed_pts += r.decayed_global_points;
      m.prize_inr += r.prize_won_inr;
      m.ranks.push({ tid: r.tournament_id, rank: r.final_rank, wwcd: r.wwcd, pts: r.total_points, dec: r.decayed_global_points, fin: r.finish_points, pos: r.position_points, prize: r.prize_won_inr });
    });

    const list = Object.values(map).map(m => ({
      ...m,
      decayed_pts: Number(m.decayed_pts.toFixed(1)),
      finish_share: m.raw_pts ? Number(((m.finish_pts / m.raw_pts) * 100).toFixed(1)) : 0
    }));

    list.sort((a, b) => (b.decayed_pts - a.decayed_pts) || (b.raw_pts - a.raw_pts) || (b.wwcd - a.wwcd));
    list.forEach((m, i) => { m.kie_rank = i + 1; });
    return list;
  }

  function computePlayerLeaders(tourneyFilter = "ALL", teamFilter = "ALL") {
    const map = {};
    D.players.forEach(p => {
      map[p.player_id] = {
        ...p,
        team: teamById[p.team_id],
        matches: 0,
        finishes: 0,
        damage: 0,
        survival: 0,
        zero_elim: 0,
        five_plus: 0,
        mvps: 0
      };
    });

    D.player_stats.forEach(s => {
      if (tourneyFilter !== "ALL" && s.tournament_id !== tourneyFilter) return;
      if (teamFilter !== "ALL" && s.team_id !== teamFilter) return;
      const m = map[s.player_id];
      if (!m) return;
      m.matches += s.matches_played;
      m.finishes += s.finishes;
      m.damage += s.damage;
      m.survival += s.survival_minutes;
      m.zero_elim += s.zero_elim_matches;
      m.five_plus += s.five_plus_elim_matches;
      m.mvps += s.mvp_awards;
    });

    return Object.values(map)
      .filter(p => p.matches > 0)
      .map(p => ({
        ...p,
        fin_per_match: Number((p.finishes / p.matches).toFixed(2)),
        avg_dmg: Number((p.damage / p.matches).toFixed(1)),
        avg_surv: Number((p.survival / p.matches).toFixed(1)),
        zero_rate: Number(((p.zero_elim / p.matches) * 100).toFixed(1)),
        five_rate: Number(((p.five_plus / p.matches) * 100).toFixed(1))
      }));
  }

  const globalStandings = computeTeamStandings("ALL");
  const standingById = Object.fromEntries(globalStandings.map(s => [s.team_id, s]));

  // State
  const state = {
    screen: "overview",
    selectedTeam: "TM01",
    opponentTeam: "TM02",
    overviewTourney: "ALL",
    walletCard: 0,
    scrubberStep: 8,
    playing: false,
    playTimer: null,
    selectedCompound: "Rondo Central"
  };

  // HTML Escaping & Media Renderers
  function esc(str) {
    return String(str ?? "").replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
  }

  function logoHtml(team, size = 22) {
    if (team && team.logo) {
      return `<img class="logo-img ${esc(team.logo_tone)}" src="${esc(team.logo)}" alt="${esc(team.team_tag)}" style="width:${size}px;height:${size}px;" />`;
    }
    const bg = team?.colors?.primary || "#38BDF8";
    return `<span class="logo-fallback" style="width:${size}px;height:${size}px;background:${bg};font-size:${Math.max(8, Math.round(size*0.36))}px;">${esc(team?.team_tag || "?")}</span>`;
  }

  function avatarHtml(player, size = 34, ringColor = null) {
    const borderStyle = ringColor ? `border-color:${ringColor};` : "";
    if (player && player.photo) {
      return `<img class="avatar-circle" src="${esc(player.photo)}" alt="${esc(player.display_ign)}" style="width:${size}px;height:${size}px;${borderStyle}" />`;
    }
    const init = (player?.display_ign || "?").slice(0, 2).toUpperCase();
    return `<span class="avatar-fallback" style="width:${size}px;height:${size}px;font-size:${Math.round(size*0.36)}px;${borderStyle}">${esc(init)}</span>`;
  }

  function fmtINR(inr) {
    if (!inr) return "₹0";
    const lakhs = inr / 100000;
    if (lakhs >= 100) return `₹${(lakhs / 100).toFixed(2)} Cr`;
    return `₹${lakhs.toFixed(1)}L`;
  }

  // Apply dynamic team accent CSS variables
  function applyTheme() {
    const t = teamById[state.selectedTeam];
    const opp = teamById[state.opponentTeam];
    const r = document.documentElement.style;
    r.setProperty("--org-primary", t.colors.primary);
    r.setProperty("--org-secondary", t.colors.secondary);
    r.setProperty("--org-bg", t.colors.bg);
    r.setProperty("--opp-primary", opp.colors.primary);
    r.setProperty("--opp-secondary", opp.colors.secondary);
  }

  // Top Header Rendering
  function renderTopBar() {
    const featuredIds = ["TM01", "TM02", "TM03", "TM04", "TM05"];
    const pillsEl = document.getElementById("topOrgPills");
    pillsEl.innerHTML = featuredIds.map(id => {
      const t = teamById[id];
      const act = state.selectedTeam === id ? "active" : "";
      const shortName = t.team_name.replace(/ Esports$/, "");
      return `<button class="org-pill ${act}" data-team="${id}">
        ${logoHtml(t, 17)}
        <span>${esc(shortName)}</span>
      </button>`;
    }).join("");

    pillsEl.querySelectorAll(".org-pill").forEach(btn => {
      btn.addEventListener("click", () => {
        selectTeam(btn.dataset.team);
      });
    });

    const dd = document.getElementById("allOrgsDropdown");
    dd.innerHTML = globalStandings.map(s =>
      `<option value="${s.team_id}" ${s.team_id === state.selectedTeam ? "selected" : ""}>#${s.kie_rank} ${esc(s.team_name)} (${s.decayed_pts} KIE)</option>`
    ).join("");
  }

  function selectTeam(tid, switchToArena = false) {
    state.selectedTeam = tid;
    if (state.opponentTeam === tid) {
      state.opponentTeam = tid === "TM01" ? "TM02" : "TM01";
    }
    if (switchToArena) state.screen = "arena";
    applyTheme();
    renderTopBar();
    updateTabs();
    renderActiveScreen();
  }

  function updateTabs() {
    document.querySelectorAll("#screenTabs .tab-btn").forEach(b => {
      b.classList.toggle("active", b.dataset.screen === state.screen);
    });
    document.querySelectorAll(".screen").forEach(s => {
      s.classList.toggle("active", s.id === "screen-" + state.screen);
    });
  }

  // ==================== SCREEN 1: OVERVIEW ====================
  function renderOverview() {
    const el = document.getElementById("screen-overview");
    const standings = computeTeamStandings(state.overviewTourney);
    const pLeaders = computePlayerLeaders(state.overviewTourney, "ALL");
    const topFinishers = [...pLeaders].sort((a, b) => b.finishes - a.finishes || b.fin_per_match - a.fin_per_match).slice(0, 5);
    const topDamage = [...pLeaders].sort((a, b) => b.avg_dmg - a.avg_dmg).slice(0, 5);
    const topWWCD = [...standings].sort((a, b) => b.wwcd - a.wwcd || b.decayed_pts - a.decayed_pts).slice(0, 5);
    const top5Orgs = globalStandings.slice(0, 5);

    const activeTrnLabel = state.overviewTourney === "ALL"
      ? "8 Tournaments (BGIS 2025 – Rising Star 2026) · 1,536 Map Logs · 3,640 Entrants"
      : `${tourneyById[state.overviewTourney].tournament_name} (${tourneyById[state.overviewTourney].tier}) · Prize ${fmtINR(tourneyById[state.overviewTourney].prize_pool_inr)}`;

    // Build SVG multi-series cumulative raw points chart across 8 chronological tournaments for Top 5 Orgs
    const tourneys = D.tournaments;
    const W = 700, H = 182, PAD_L = 42, PAD_R = 148, PAD_T = 14, PAD_B = 24;
    const plotW = W - PAD_L - PAD_R, plotH = H - PAD_T - PAD_B;
    const series = top5Orgs.map(org => {
      let cum = 0;
      const pts = tourneys.map((trn, idx) => {
        const rec = D.team_results.find(r => r.team_id === org.team_id && r.tournament_id === trn.tournament_id);
        cum += rec ? rec.total_points : 0;
        return { idx, cum, label: trn.tournament_name.replace(" 20", " '") };
      });
      return { org, pts };
    });
    const maxCum = Math.max(...series.flatMap(s => s.pts.map(p => p.cum)), 100);
    const xPos = i => PAD_L + (i / (tourneys.length - 1)) * plotW;
    const yPos = v => PAD_T + plotH - (v / maxCum) * plotH;

    const gridLines = [0, 0.25, 0.5, 0.75, 1].map(f => {
      const y = PAD_T + plotH * (1 - f);
      const val = Math.round(maxCum * f);
      return `<line x1="${PAD_L}" y1="${y}" x2="${W - PAD_R}" y2="${y}" stroke="rgba(255,255,255,0.08)" stroke-dasharray="3,3" />
              <text x="${PAD_L - 6}" y="${y + 4}" text-anchor="end" fill="#94A3B8" font-size="10">${val}</text>`;
    }).join("");

    const xLabels = tourneys.map((t, i) =>
      `<text x="${xPos(i)}" y="${H - 6}" text-anchor="middle" fill="#94A3B8" font-size="9.5">${esc(t.tournament_name.replace(" 20", " '").replace("Rising Star Inv", "Rising"))}</text>`
    ).join("");

    // De-overlap right-hand end labels while preserving vertical ordering
    const labelNodes = series.map((s, si) => {
      const last = s.pts[s.pts.length - 1];
      return { si, rawY: yPos(last.cum), ly: yPos(last.cum) + 3, cum: last.cum, s };
    }).sort((a, b) => a.rawY - b.rawY);
    const MIN_GAP = 16;
    for (let i = 1; i < labelNodes.length; i++) {
      if (labelNodes[i].ly < labelNodes[i - 1].ly + MIN_GAP) {
        labelNodes[i].ly = labelNodes[i - 1].ly + MIN_GAP;
      }
    }
    const maxBotY = H - 14;
    if (labelNodes.length && labelNodes[labelNodes.length - 1].ly > maxBotY) {
      labelNodes[labelNodes.length - 1].ly = maxBotY;
      for (let i = labelNodes.length - 2; i >= 0; i--) {
        if (labelNodes[i].ly > labelNodes[i + 1].ly - MIN_GAP) {
          labelNodes[i].ly = labelNodes[i + 1].ly - MIN_GAP;
        }
      }
    }
    const labelYByIdx = Object.fromEntries(labelNodes.map(n => [n.si, n.ly]));

    const linesSvg = series.map((s, si) => {
      const d = s.pts.map((p, i) => `${i === 0 ? "M" : "L"}${xPos(p.idx).toFixed(1)},${yPos(p.cum).toFixed(1)}`).join(" ");
      const last = s.pts[s.pts.length - 1];
      const rawY = yPos(last.cum);
      const ly = labelYByIdx[si];
      const shortOrg = s.org.team_name.replace(/ Esports$/, "");
      const dots = s.pts.map(p => `<circle cx="${xPos(p.idx).toFixed(1)}" cy="${yPos(p.cum).toFixed(1)}" r="3" fill="${s.org.colors.primary}" />`).join("");
      return `<path d="${d}" fill="none" stroke="${s.org.colors.primary}" stroke-width="2.4" />${dots}
              <line x1="${W - PAD_R + 2}" y1="${rawY.toFixed(1)}" x2="${W - PAD_R + 10}" y2="${(ly - 3).toFixed(1)}" stroke="${s.org.colors.primary}" stroke-opacity="0.55" stroke-width="1" />
              <text x="${W - PAD_R + 13}" y="${ly.toFixed(1)}" fill="${s.org.colors.primary}" font-size="10.5" font-weight="700">${esc(shortOrg)} (${last.cum})</text>`;
    }).join("");

    const f0 = topFinishers[0], d0 = topDamage[0], w0 = topWWCD[0];

    el.innerHTML = `
      <div class="ov-top-row">
        <div class="ov-banner">
          <div class="ov-banner-badge">
            <img src="assets/logos/TRN_BGIS.png" alt="BGIS" />
          </div>
          <div>
            <h1>BGMI Esports · KIE Global Circuit 2025–2026</h1>
            <p>${esc(activeTrnLabel)}</p>
          </div>
        </div>
        <div class="ov-filter-bar">
          <select id="ovTourneySelect">
            <option value="ALL" ${state.overviewTourney === "ALL" ? "selected" : ""}>All 8 Tournaments (Cumulative)</option>
            ${D.tournaments.map(t => `<option value="${t.tournament_id}" ${state.overviewTourney === t.tournament_id ? "selected" : ""}>${esc(t.tournament_name)} (${esc(t.tier)})</option>`).join("")}
          </select>
        </div>
      </div>

      <div class="ov-featured-strip">
        ${top5Orgs.map(org => `
          <div class="ov-club-card ${state.selectedTeam === org.team_id ? "selected" : ""}" data-jump-team="${org.team_id}">
            ${logoHtml(org, 36)}
            <div>
              <div class="club-name">${esc(org.team_name)}</div>
              <div class="club-sub">${org.decayed_pts} KIE · ${org.wwcd} WWCD</div>
            </div>
            <span class="club-rank-pill">#${org.kie_rank}</span>
          </div>
        `).join("")}
      </div>

      <div class="ov-main-grid">
        <div class="ov-left-col">
          <div class="ov-chart-card">
            <div class="card-head">
              <div>
                <div class="card-title">Cumulative Points Through the Circuit</div>
                <div class="card-sub">Top 5 KIE Organizations across 8 official &amp; grassroots tournaments</div>
              </div>
              <button class="cat-jump-btn" data-ov-jump="duel">Compare in Squad Duel ↗</button>
            </div>
            <svg viewBox="0 0 ${W} ${H}" width="100%" style="display:block;overflow:visible;">
              ${gridLines}
              ${xLabels}
              ${linesSvg}
            </svg>
          </div>

          <div class="ov-leaders-grid">
            <!-- Top Finishers Card -->
            <div class="leader-card">
              <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;">
                <div class="card-title">Top Finishers</div>
                <button class="cat-jump-btn" data-ov-jump="map">Map Combat ↗</button>
              </div>
              <div class="leader-hero">
                <div class="leader-hero-left">
                  ${avatarHtml(f0, 44, "#00FF85")}
                  <div style="min-width:0;">
                    <div class="leader-hero-name">${esc(f0.display_ign)}</div>
                    <div class="leader-hero-org">${logoHtml(f0.team, 14)}<span>${esc(f0.team.team_tag)} · ${esc(f0.role)}</span></div>
                  </div>
                </div>
                <div class="leader-hero-val">${f0.finishes}</div>
              </div>
              <div class="leader-list">
                ${topFinishers.map((p, idx) => `
                  <div class="leader-row">
                    <div class="leader-row-left">
                      <span style="color:#94A3B8;width:12px;">${idx+1}</span>
                      ${avatarHtml(p, 22)}
                      ${logoHtml(p.team, 14)}
                      <span style="color:#fff;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${esc(p.display_ign)}</span>
                    </div>
                    <span class="leader-row-val">${p.finishes} <small style="color:#94A3B8;font-weight:500;">(${p.fin_per_match})</small></span>
                  </div>
                `).join("")}
              </div>
            </div>

            <!-- Avg Damage Card -->
            <div class="leader-card">
              <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;">
                <div class="card-title">Avg Damage / Match</div>
                <button class="cat-jump-btn" data-ov-jump="map">Combat Stats ↗</button>
              </div>
              <div class="leader-hero">
                <div class="leader-hero-left">
                  ${avatarHtml(d0, 44, "#38BDF8")}
                  <div style="min-width:0;">
                    <div class="leader-hero-name">${esc(d0.display_ign)}</div>
                    <div class="leader-hero-org">${logoHtml(d0.team, 14)}<span>${esc(d0.team.team_tag)} · ${esc(d0.role)}</span></div>
                  </div>
                </div>
                <div class="leader-hero-val" style="color:#38BDF8;">${d0.avg_dmg}</div>
              </div>
              <div class="leader-list">
                ${topDamage.map((p, idx) => `
                  <div class="leader-row">
                    <div class="leader-row-left">
                      <span style="color:#94A3B8;width:12px;">${idx+1}</span>
                      ${avatarHtml(p, 22)}
                      ${logoHtml(p.team, 14)}
                      <span style="color:#fff;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${esc(p.display_ign)}</span>
                    </div>
                    <span class="leader-row-val">${p.avg_dmg}</span>
                  </div>
                `).join("")}
              </div>
            </div>

            <!-- Most WWCD by Org -->
            <div class="leader-card">
              <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;">
                <div class="card-title">Most WWCD by Org</div>
                <button class="cat-jump-btn" data-ov-jump="wallet">Prize &amp; Audit ↗</button>
              </div>
              <div class="leader-hero">
                <div class="leader-hero-left">
                  ${logoHtml(w0, 40)}
                  <div style="min-width:0;">
                    <div class="leader-hero-name">${esc(w0.team_name)}</div>
                    <div class="leader-hero-org"><span>${esc(w0.region)} · ${w0.raw_pts} pts</span></div>
                  </div>
                </div>
                <div class="leader-hero-val" style="color:#FACC15;">${w0.wwcd}</div>
              </div>
              <div class="leader-list">
                ${topWWCD.map((t, idx) => `
                  <div class="leader-row">
                    <div class="leader-row-left">
                      <span style="color:#94A3B8;width:12px;">${idx+1}</span>
                      ${logoHtml(t, 18)}
                      <span style="color:#fff;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${esc(t.team_name)}</span>
                    </div>
                    <span class="leader-row-val">${t.wwcd} <small style="color:#94A3B8;">WWCD</small></span>
                  </div>
                `).join("")}
              </div>
            </div>
          </div>
        </div>

        <!-- Right Full-Height Standings Table -->
        <div class="standings-card">
          <div class="card-head">
            <div>
              <div class="card-title">KIE Global Standings</div>
              <div class="card-sub">Click any organization to inspect its 3D LAN Arena</div>
            </div>
            <button class="cat-jump-btn" data-ov-jump="arena">${standings.filter(s => s.finals > 0).length} Active · LAN Arena ↗</button>
          </div>
          <div style="overflow-y:auto;max-height:575px;">
            <table class="standings-table">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Organization</th>
                  <th class="num">Fnl</th>
                  <th class="num">WWCD</th>
                  <th class="num">Fin</th>
                  <th class="num">Raw</th>
                  <th class="num">KIE</th>
                  <th>Form</th>
                </tr>
              </thead>
              <tbody>
                ${standings.map(s => `
                  <tr class="${s.team_id === state.selectedTeam ? "active-row" : ""}" data-standings-team="${s.team_id}">
                    <td style="color:#94A3B8;font-weight:700;">${s.kie_rank}</td>
                    <td>
                      <div class="team-cell">
                        ${logoHtml(s, 20)}
                        <span>${esc(s.team_name)}</span>
                      </div>
                    </td>
                    <td class="num">${s.finals}</td>
                    <td class="num" style="color:#FACC15;font-weight:700;">${s.wwcd}</td>
                    <td class="num">${s.finish_pts}</td>
                    <td class="num">${s.raw_pts}</td>
                    <td class="num" style="color:#00FF85;font-weight:800;">${s.decayed_pts}</td>
                    <td>
                      <div class="form-dots">
                        ${s.ranks.slice(-4).map(rk => {
                          const cls = rk.rank === 1 ? "dot-win" : rk.rank <= 4 ? "dot-top" : rk.rank <= 8 ? "dot-mid" : "dot-low";
                          return `<span class="form-dot ${cls}" title="${esc(tourneyById[rk.tid].tournament_name)}: #${rk.rank}">${rk.rank}</span>`;
                        }).join("")}
                      </div>
                    </td>
                  </tr>
                `).join("")}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    `;

    el.querySelectorAll("[data-jump-team]").forEach(c => {
      c.addEventListener("click", () => selectTeam(c.dataset.jumpTeam, true));
    });
    el.querySelectorAll("[data-standings-team]").forEach(tr => {
      tr.addEventListener("click", () => selectTeam(tr.dataset.standingsTeam, true));
    });
    el.querySelectorAll("[data-ov-jump]").forEach(b => {
      b.addEventListener("click", () => {
        state.screen = b.dataset.ovJump;
        updateTabs();
        renderActiveScreen();
      });
    });
    document.getElementById("ovTourneySelect").addEventListener("change", e => {
      state.overviewTourney = e.target.value;
      renderOverview();
    });
  }

  // ==================== SCREEN 2: LAN ARENA ====================
  function renderArena() {
    const el = document.getElementById("screen-arena");
    const org = standingById[state.selectedTeam];
    const squad = computePlayerLeaders("ALL", state.selectedTeam);
    // Pick star player with a real cutout photo (prefer Assaulter/IGL with highest finishes)
    const starPlayer = [...squad].sort((a, b) => (Boolean(b.photo) - Boolean(a.photo)) || (b.finishes - a.finishes))[0] || squad[0];

    // Circuit averages across teams that played finals
    const activeTeams = globalStandings.filter(s => s.finals > 0);
    const avgPtsPerFin = (activeTeams.reduce((a, b) => a + b.raw_pts / b.finals, 0) / activeTeams.length).toFixed(1);
    const avgWwcdPerFin = (activeTeams.reduce((a, b) => a + b.wwcd / b.finals, 0) / activeTeams.length).toFixed(2);
    const avgFinPtsPerFin = (activeTeams.reduce((a, b) => a + b.finish_pts / b.finals, 0) / activeTeams.length).toFixed(1);
    const avgPosPtsPerFin = (activeTeams.reduce((a, b) => a + b.pos_pts / b.finals, 0) / activeTeams.length).toFixed(1);
    const avgFinShare = (activeTeams.reduce((a, b) => a + b.finish_share, 0) / activeTeams.length).toFixed(1);

    const allPlayers = computePlayerLeaders("ALL", "ALL");
    const orgAvgFinMatch = squad.length ? (squad.reduce((a, b) => a + b.finishes, 0) / squad.reduce((a, b) => a + b.matches, 0)).toFixed(2) : "0.00";
    const circAvgFinMatch = (allPlayers.reduce((a, b) => a + b.finishes, 0) / allPlayers.reduce((a, b) => a + b.matches, 0)).toFixed(2);
    const orgAvgDmg = squad.length ? (squad.reduce((a, b) => a + b.damage, 0) / squad.reduce((a, b) => a + b.matches, 0)).toFixed(1) : "0.0";
    const circAvgDmg = (allPlayers.reduce((a, b) => a + b.damage, 0) / allPlayers.reduce((a, b) => a + b.matches, 0)).toFixed(1);
    const orgAvgSurv = squad.length ? (squad.reduce((a, b) => a + b.survival, 0) / squad.reduce((a, b) => a + b.matches, 0)).toFixed(1) : "0.0";
    const circAvgSurv = (allPlayers.reduce((a, b) => a + b.survival, 0) / allPlayers.reduce((a, b) => a + b.matches, 0)).toFixed(1);

    const maxBarPts = Math.max(...org.ranks.map(r => r.pts), 220);

    el.innerHTML = `
      <div class="arena-grid">
        <div class="arena-hero-panel">
          <div class="arena-bg-wrap" id="arenaBgWrap">
            <img class="arena-bg-img" src="${esc(D.assets.arena_3d)}" alt="BGMI 3D LAN Arena" />
          </div>

          <div class="arena-header-overlay">
            <img class="org-crest-lg ${esc(org.logo_tone)}" src="${esc(org.logo)}" alt="${esc(org.team_name)}" onerror="this.style.display='none'" />
            <div>
              <div class="arena-title">${esc(org.team_name)} · LAN Arena</div>
              <div class="arena-sub">${esc(org.region)} Region · ${esc(org.status)} · ${org.finals} Grand Finals Played · KIE Rank #${org.kie_rank}</div>
            </div>
          </div>

          <!-- Floating Glass Hotspots (matching Stamford Bridge hotspots) -->
          <button class="arena-hotspot" style="top:34%;left:18%;" data-arena-jump="wallet">Prize &amp; Audit</button>
          <button class="arena-hotspot" style="top:54%;left:32%;" id="arenaMapDiveBtn">Map Combat</button>
          <button class="arena-hotspot" style="top:32%;left:47%;" data-arena-jump="duel">Squad Duel</button>

          <!-- Full-Body Star Player PNG Cutout or Studio Arch Card beside the Arena -->
          ${starPlayer ? `
            <div class="arena-star-cutout">
              <div class="arena-star-glow"></div>
              ${starPlayer.photo
                ? (starPlayer.is_cutout
                    ? `<img class="arena-star-img" src="${esc(starPlayer.photo)}" alt="${esc(starPlayer.display_ign)}" />`
                    : `<div class="arena-star-arch"><img src="${esc(starPlayer.photo)}" alt="${esc(starPlayer.display_ign)}" /></div>`)
                : avatarHtml(starPlayer, 150, org.colors.primary)}
              <div class="arena-star-badge">
                <strong>${esc(starPlayer.display_ign)} · ${esc(starPlayer.role)}</strong>
                <span>${starPlayer.finishes} Finishes · ${starPlayer.avg_dmg} Avg Dmg</span>
              </div>
            </div>
          ` : ""}

          <!-- 4-Man Active Squad Strip -->
          <div class="arena-squad-strip">
            ${squad.map(p => `
              <div class="squad-mini-card" title="${esc(p.real_name)}">
                ${avatarHtml(p, 36, org.colors.primary)}
                <div style="min-width:0;">
                  <div class="p-ign">${esc(p.display_ign)} ${p.is_rising_star ? "★" : ""}</div>
                  <div class="p-role">${esc(p.role)}</div>
                </div>
                <div class="p-stat">${p.fin_per_match}/m</div>
              </div>
            `).join("")}
          </div>
        </div>

        <!-- Right 2 Stacked Cards -->
        <div class="arena-right-col">
          <div class="glass-card arena-stat-card" style="border-top:3px solid var(--org-primary);">
            <div class="card-head">
              <div class="card-title">Circuit Performance So Far</div>
              <span class="mini-pill" style="background:color-mix(in srgb, var(--org-primary) 28%, transparent);border-color:var(--org-primary);">KIE #${org.kie_rank}</span>
            </div>
            <div class="big-hero-num">${org.decayed_pts} <span style="font-size:15px;color:#94A3B8;font-weight:600;">KIE pts</span></div>
            <div class="stat-sub-line">${org.wwcd} WWCD · ${org.finish_pts} Finish Pts · ${org.pos_pts} Position Pts · ${org.raw_pts} Raw Total</div>
            <div class="stat-pill-row">
              <span class="mini-pill">Prize Won: ${fmtINR(org.prize_inr)}</span>
              <span class="mini-pill">Finish Share: ${org.finish_share}%</span>
              <span class="mini-pill">Grand Finals: ${org.finals}/8</span>
            </div>
          </div>

          <div class="glass-card arena-stat-card" style="flex:1;">
            <div class="card-head">
              <div class="card-title">Average Per Tournament / Match</div>
              <div class="card-sub">${esc(org.team_tag)} vs Circuit</div>
            </div>
            <table class="avg-table">
              <thead>
                <tr>
                  <th>Metric</th>
                  <th style="color:var(--org-primary);">${esc(org.team_tag)}</th>
                  <th>Circuit</th>
                </tr>
              </thead>
              <tbody>
                <tr><td>Total Pts / Finals</td><td class="hi">${org.finals ? (org.raw_pts / org.finals).toFixed(1) : "0"}</td><td>${avgPtsPerFin}</td></tr>
                <tr><td>WWCD / Finals</td><td class="hi">${org.finals ? (org.wwcd / org.finals).toFixed(2) : "0"}</td><td>${avgWwcdPerFin}</td></tr>
                <tr><td>Finish Pts / Finals</td><td class="hi">${org.finals ? (org.finish_pts / org.finals).toFixed(1) : "0"}</td><td>${avgFinPtsPerFin}</td></tr>
                <tr><td>Position Pts / Finals</td><td class="hi">${org.finals ? (org.pos_pts / org.finals).toFixed(1) : "0"}</td><td>${avgPosPtsPerFin}</td></tr>
                <tr><td>Finishes / Player-Match</td><td class="hi">${orgAvgFinMatch}</td><td>${circAvgFinMatch}</td></tr>
                <tr><td>Avg Damage / Match</td><td class="hi">${orgAvgDmg}</td><td>${circAvgDmg}</td></tr>
                <tr><td>Avg Survival (mins)</td><td class="hi">${orgAvgSurv}</td><td>${circAvgSurv}</td></tr>
                <tr><td>Finish Points Share %</td><td class="hi">${org.finish_share}%</td><td>${avgFinShare}%</td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Bottom Full-Width Strip (Every Tournament Run) -->
      <div class="glass-card arena-timeline-card">
        <div class="card-head" style="margin-bottom:4px;">
          <div>
            <div class="card-title">Every Tournament Run (${esc(org.team_name)})</div>
            <div class="card-sub">Stacked Finish Pts (Gold) vs Position Pts (Cyan) with Final Placement Badge across 8 BGMI Events</div>
          </div>
          <div style="display:flex;gap:12px;font-size:11px;color:#CBD5E1;">
            <span><span style="display:inline-block;width:9px;height:9px;border-radius:2px;background:var(--org-secondary);margin-right:4px;"></span>Finish Pts</span>
            <span><span style="display:inline-block;width:9px;height:9px;border-radius:2px;background:#38BDF8;margin-right:4px;"></span>Position Pts</span>
          </div>
        </div>
        <div class="timeline-bars">
          ${D.tournaments.map(trn => {
            const r = org.ranks.find(x => x.tid === trn.tournament_id);
            if (!r) {
              return `<div class="t-col"><div class="t-bar-wrap" style="opacity:0.35;"><span class="t-rank-tag">—</span></div><div class="t-label">${esc(trn.tournament_name.replace(" 20"," '"))}</div></div>`;
            }
            const finH = Math.round((r.fin / maxBarPts) * 72);
            const posH = Math.round((r.pos / maxBarPts) * 72);
            return `
              <div class="t-col" title="${esc(trn.tournament_name)}: Rank #${r.rank} · ${r.pts} pts (${r.fin} Fin + ${r.pos} Pos) · ${r.wwcd} WWCD">
                <div class="t-bar-wrap">
                  <span class="t-rank-tag" style="${r.rank === 1 ? 'background:#F59E0B;color:#09111f;' : ''}">#${r.rank}</span>
                  <div class="t-bar-fin" style="height:${finH}px;"></div>
                  <div class="t-bar-pos" style="height:${posH}px;"></div>
                </div>
                <div class="t-label">${esc(trn.tournament_name.replace(" 20", " '").replace("Rising Star Inv", "Rising"))}</div>
              </div>
            `;
          }).join("")}
        </div>
      </div>
    `;

    el.querySelectorAll("[data-arena-jump]").forEach(b => {
      b.addEventListener("click", () => {
        state.screen = b.dataset.arenaJump;
        updateTabs();
        renderActiveScreen();
      });
    });

    // Stadium-to-Map Zoom Dive Animation (matching Peace's video transition)
    const diveBtn = document.getElementById("arenaMapDiveBtn");
    if (diveBtn) {
      diveBtn.addEventListener("click", () => {
        const wrap = document.getElementById("arenaBgWrap");
        if (wrap) wrap.classList.add("zooming");
        setTimeout(() => {
          state.screen = "map";
          updateTabs();
          renderActiveScreen();
        }, 380);
      });
    }
  }

  // ==================== SCREEN 3: MAP COMBAT ====================
  function renderMapCombat() {
    const el = document.getElementById("screen-map");
    el.style.backgroundImage = `url('${D.assets.tactical_map}')`;
    const org = standingById[state.selectedTeam];
    const tourneysUpTo = D.tournaments.slice(0, state.scrubberStep);
    const tIds = new Set(tourneysUpTo.map(t => t.tournament_id));

    // Cumulative finishes vs circuit average per event across 1..8
    const allStatsByTrn = D.tournaments.map(trn => {
      const orgRows = D.player_stats.filter(s => s.team_id === org.team_id && s.tournament_id === trn.tournament_id);
      const circRows = D.player_stats.filter(s => s.tournament_id === trn.tournament_id);
      const orgFin = orgRows.reduce((a, b) => a + b.finishes, 0);
      const activeTeamCount = new Set(circRows.map(s => s.team_id)).size || 16;
      const circAvgFin = circRows.reduce((a, b) => a + b.finishes, 0) / activeTeamCount;
      return { trn, orgFin, circAvgFin };
    });

    let cumOrg = 0, cumExp = 0;
    const cumSeries = allStatsByTrn.map((x, i) => {
      cumOrg += x.orgFin;
      cumExp += x.circAvgFin;
      return { idx: i, org: cumOrg, exp: cumExp, name: x.trn.tournament_name };
    });

    const W = 430, H = 128, PL = 36, PR = 14, PT = 12, PB = 20;
    const pw = W - PL - PR, ph = H - PT - PB;
    const maxV = Math.max(...cumSeries.map(c => Math.max(c.org, c.exp)), 100);
    const cx = i => PL + (i / (cumSeries.length - 1)) * pw;
    const cy = v => PT + ph - (v / maxV) * ph;

    const activeCum = cumSeries.slice(0, state.scrubberStep);
    const orgPath = activeCum.map((p, i) => `${i === 0 ? "M" : "L"}${cx(p.idx).toFixed(1)},${cy(p.org).toFixed(1)}`).join(" ");
    const expPath = cumSeries.map((p, i) => `${i === 0 ? "M" : "L"}${cx(p.idx).toFixed(1)},${cy(p.exp).toFixed(1)}`).join(" ");

    // Filtered player & map stats up to scrubberStep
    const filtRows = D.player_stats.filter(s => s.team_id === org.team_id && tIds.has(s.tournament_id));
    const totMatches = filtRows.reduce((a, b) => a + b.matches_played, 0);
    const totFin = filtRows.reduce((a, b) => a + b.finishes, 0);
    const totDmg = filtRows.reduce((a, b) => a + b.damage, 0);
    const totZero = filtRows.reduce((a, b) => a + b.zero_elim_matches, 0);
    const avgDmg = totMatches ? (totDmg / totMatches).toFixed(1) : "0.0";
    const zeroRate = totMatches ? ((totZero / totMatches) * 100).toFixed(1) : "0.0";

    // Squad breakdown up to scrubberStep
    const squadMap = {};
    (playersByTeam[org.team_id] || []).forEach(p => {
      squadMap[p.player_id] = { ...p, finishes: 0, matches: 0, dmg: 0 };
    });
    filtRows.forEach(s => {
      if (squadMap[s.player_id]) {
        squadMap[s.player_id].finishes += s.finishes;
        squadMap[s.player_id].matches += s.matches_played;
        squadMap[s.player_id].dmg += s.damage;
      }
    });
    const squadArr = Object.values(squadMap).sort((a, b) => b.finishes - a.finishes);
    const maxSqFin = Math.max(...squadArr.map(s => s.finishes), 1);

    // Map & Role meta breakdown
    const mapMeta = ["Rondo", "Erangel", "Miramar"].map(mname => {
      const mrows = filtRows.filter(s => s.map_name === mname);
      const mMatches = mrows.reduce((a, b) => a + b.matches_played, 0);
      const mFin = mrows.reduce((a, b) => a + b.finishes, 0);
      const mDmg = mrows.reduce((a, b) => a + b.damage, 0);
      return {
        map: mname,
        finishes: mFin,
        avgDmg: mMatches ? (mDmg / mMatches).toFixed(1) : "0.0",
        finPerMatch: mMatches ? (mFin / mMatches).toFixed(2) : "0.00"
      };
    });
    const maxMapFin = Math.max(...mapMeta.map(m => m.finishes), 1);

    // Role breakdown across entire circuit (or org)
    const roleMeta = ["Assaulter", "Flex", "Sniper", "IGL", "Support"].map(rl => {
      const pids = new Set(D.players.filter(p => p.role === rl).map(p => p.player_id));
      const rrows = D.player_stats.filter(s => pids.has(s.player_id) && tIds.has(s.tournament_id));
      const rm = rrows.reduce((a, b) => a + b.matches_played, 0);
      const rf = rrows.reduce((a, b) => a + b.finishes, 0);
      return { role: rl, finPerMatch: rm ? Number((rf / rm).toFixed(2)) : 0 };
    }).filter(r => r.finPerMatch > 0);

    // Tactical drop zones overlaid over the map image (distinct real map metrics per node)
    const dropZones = [
      { id: "Rondo Central", map: "Rondo", x: 65, y: 36, size: 48, color: "#A3E635", mode: "avgDmg", unit: "Avg Dmg" },
      { id: "Erangel Pochinki", map: "Erangel", x: 38, y: 42, size: 44, color: "#38BDF8", mode: "avgDmg", unit: "Avg Dmg" },
      { id: "Erangel School", map: "Erangel", x: 52, y: 24, size: 38, color: "#38BDF8", mode: "finishes", unit: "Finishes" },
      { id: "Miramar Pecado", map: "Miramar", x: 26, y: 72, size: 42, color: "#F97316", mode: "avgDmg", unit: "Avg Dmg" },
      { id: "Rondo Ridge", map: "Rondo", x: 78, y: 54, size: 38, color: "#FACC15", mode: "finPerMatch", unit: "Fin/Match" },
    ];
    const selDrop = dropZones.find(d => d.id === state.selectedCompound) || dropZones[0];
    const selMapStats = mapMeta.find(m => m.map === selDrop.map) || mapMeta[0];

    el.innerHTML = `
      <div class="map-inner">
        <div class="map-left-col">
          <!-- Cumulative Finishes vs Expected Line + Play Scrubber -->
          <div class="map-glass">
            <div class="card-head" style="margin-bottom:4px;">
              <div>
                <div class="card-title">${esc(org.team_name)} · Finishes vs Circuit Expected</div>
                <div class="card-sub">Through Event ${state.scrubberStep}/8 (${esc(tourneysUpTo[tourneysUpTo.length-1]?.tournament_name || "")})</div>
              </div>
              <div style="font-size:10.5px;color:#CBD5E1;display:flex;gap:10px;">
                <span><span style="color:#FACC15;">●</span> Actual</span>
                <span><span style="color:#fff;">--</span> Circuit Avg</span>
              </div>
            </div>
            <svg viewBox="0 0 ${W} ${H}" width="100%" style="display:block;">
              <line x1="${PL}" y1="${PT}" x2="${PL}" y2="${H-PB}" stroke="rgba(255,255,255,0.15)" />
              <line x1="${PL}" y1="${H-PB}" x2="${W-PR}" y2="${H-PB}" stroke="rgba(255,255,255,0.15)" />
              <path d="${expPath}" fill="none" stroke="rgba(255,255,255,0.6)" stroke-width="1.8" stroke-dasharray="4,4" />
              <path d="${orgPath}" fill="none" stroke="#FACC15" stroke-width="2.6" />
              ${activeCum.map(p => `<circle cx="${cx(p.idx).toFixed(1)}" cy="${cy(p.org).toFixed(1)}" r="3.4" fill="#FACC15" />`).join("")}
              <text x="${PL-5}" y="${PT+8}" text-anchor="end" fill="#94A3B8" font-size="9">${Math.round(maxV)}</text>
              <text x="${PL-5}" y="${H-PB}" text-anchor="end" fill="#94A3B8" font-size="9">0</text>
            </svg>
            <div class="scrubber-bar">
              <button class="play-btn" id="mapPlayBtn">${state.playing ? "⏸ Pause" : "▶ Play Season"}</button>
              <input class="scrubber-range" id="mapScrubber" type="range" min="1" max="8" value="${state.scrubberStep}" />
            </div>
          </div>

          <div class="map-bottom-split">
            <!-- Who Finished -->
            <div class="map-glass">
              <div class="card-title" style="margin-bottom:10px;">Who Finished (${esc(org.team_tag)})</div>
              ${squadArr.map(p => `
                <div class="hbar-row">
                  <div class="hbar-label">${avatarHtml(p, 20)}<span>${esc(p.display_ign)}</span></div>
                  <div class="hbar-track"><div class="hbar-fill" style="width:${Math.round((p.finishes/maxSqFin)*100)}%;"></div></div>
                  <div class="hbar-val">${p.finishes}</div>
                </div>
              `).join("")}

              <div class="card-title" style="margin:14px 0 8px;">Circuit Role Meta (Fin/Match)</div>
              ${roleMeta.map(r => `
                <div class="hbar-row">
                  <div class="hbar-label" style="width:74px;">${esc(r.role)}</div>
                  <div class="hbar-track"><div class="hbar-fill" style="width:${Math.round((r.finPerMatch/2.1)*100)}%;background:linear-gradient(90deg,#0EA5E9,#38BDF8);"></div></div>
                  <div class="hbar-val">${r.finPerMatch}</div>
                </div>
              `).join("")}
            </div>

            <!-- How Combat Came (By Map + Tier) -->
            <div class="map-glass">
              <div class="card-title" style="margin-bottom:10px;">By Battleground Map</div>
              ${mapMeta.map(m => `
                <div class="hbar-row">
                  <div class="hbar-label" style="width:70px;">${esc(m.map)}</div>
                  <div class="hbar-track"><div class="hbar-fill" style="width:${Math.round((m.finishes/maxMapFin)*100)}%;background:linear-gradient(90deg,#F59E0B,#FACC15);"></div></div>
                  <div class="hbar-val">${m.finishes}</div>
                </div>
                <div style="font-size:10px;color:#94A3B8;margin:-4px 0 8px 78px;">${m.avgDmg} avg dmg · ${m.finPerMatch} fin/m</div>
              `).join("")}

              <div class="card-title" style="margin:12px 0 6px;">Finals Slots by Tier</div>
              <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px;text-align:center;margin-top:8px;">
                ${[
                  { lbl: "S-Tier", v: "2.7%" },
                  { lbl: "Open", v: "1.6%" },
                  { lbl: "Campus", v: "12.5%" },
                  { lbl: "A-Tier", v: "25%" }
                ].map(b => `
                  <div style="background:rgba(255,255,255,0.06);border-radius:8px;padding:7px 4px;">
                    <div style="font-size:13px;font-weight:800;color:#A3E635;">${b.v}</div>
                    <div style="font-size:9.5px;color:#CBD5E1;">${b.lbl}</div>
                  </div>
                `).join("")}
              </div>
            </div>
          </div>
        </div>

        <div class="map-right-col">
          <!-- 2x2 KPI Cluster -->
          <div class="map-kpi-cluster">
            <div>
              <div class="mk-val">${totFin}</div>
              <div class="mk-lbl">Squad Finishes</div>
            </div>
            <div>
              <div class="mk-val" style="color:#FACC15;">${avgDmg}</div>
              <div class="mk-lbl">Avg Damage / Match</div>
            </div>
            <div>
              <div class="mk-val" style="color:#38BDF8;">${totMatches}</div>
              <div class="mk-lbl">Player-Match Drops</div>
            </div>
            <div>
              <div class="mk-val" style="color:#FB7185;">${zeroRate}%</div>
              <div class="mk-lbl">Zero-Elim Rate</div>
            </div>
          </div>

          <!-- Interactive Tactical Drop & Kill-Zone Overlay -->
          <div class="drop-zone-canvas">
            ${dropZones.map(z => {
              const mData = mapMeta.find(m => m.map === z.map) || mapMeta[0];
              const active = z.id === state.selectedCompound;
              const val = z.mode === "finishes" ? mData.finishes : z.mode === "finPerMatch" ? mData.finPerMatch : mData.avgDmg;
              return `
                <div class="drop-node ${active ? "active" : ""}" data-zone="${esc(z.id)}"
                     style="left:${z.x}%;top:${z.y}%;width:${z.size}px;height:${z.size}px;
                            background:radial-gradient(circle, ${z.color}66, ${z.color}22);
                            border:2px solid ${active ? '#fff' : z.color};">
                  <span>${val}</span>
                  <span class="drop-node-label">${esc(z.id)} · ${esc(z.unit)}</span>
                </div>
              `;
            }).join("")}
          </div>

          <div class="map-detail-toast">
            <div>
              <strong style="color:#A3E635;">${esc(selDrop.id)}</strong> · <span style="color:#CBD5E1;">${esc(selDrop.map)} Sector</span>
            </div>
            <div>
              <strong>${selMapStats.finishes}</strong> Finishes · <strong>${selMapStats.avgDmg}</strong> Avg Dmg · <strong>${selMapStats.finPerMatch}</strong> Fin/Match
            </div>
          </div>
        </div>
      </div>
    `;

    document.getElementById("mapScrubber").addEventListener("input", e => {
      state.scrubberStep = Number(e.target.value);
      stopPlay();
      renderMapCombat();
    });

    document.getElementById("mapPlayBtn").addEventListener("click", () => {
      if (state.playing) {
        stopPlay();
        renderMapCombat();
      } else {
        if (state.scrubberStep >= 8) state.scrubberStep = 1;
        state.playing = true;
        renderMapCombat();
        state.playTimer = setInterval(() => {
          state.scrubberStep += 1;
          if (state.scrubberStep > 8) {
            state.scrubberStep = 8;
            stopPlay();
          }
          if (state.screen === "map") renderMapCombat();
        }, 700);
      }
    });

    el.querySelectorAll("[data-zone]").forEach(n => {
      n.addEventListener("click", () => {
        state.selectedCompound = n.dataset.zone;
        renderMapCombat();
      });
    });
  }

  function stopPlay() {
    state.playing = false;
    if (state.playTimer) {
      clearInterval(state.playTimer);
      state.playTimer = null;
    }
  }

  // ==================== SCREEN 4: PRIZE & AUDIT (APPLE WALLET STACK) ====================
  function renderWallet() {
    const el = document.getElementById("screen-wallet");
    const org = standingById[state.selectedTeam];
    const squad = computePlayerLeaders("ALL", state.selectedTeam);
    const totalPool = D.tournaments.reduce((a, b) => a + b.prize_pool_inr, 0);
    const orgShare = totalPool ? ((org.prize_inr / totalPool) * 100).toFixed(1) : "0.0";
    const funnel = D.summary.grassroots_funnel;
    const audit = D.summary.audit;

    const cards = [
      {
        title: "Prize Earnings",
        big: fmtINR(org.prize_inr),
        sub: `${orgShare}% of ₹970L Total Circuit Prize Pool`,
        grad: `linear-gradient(135deg, ${org.colors.primary}, #0c2b59)`
      },
      {
        title: "Grassroots Funnel",
        big: `${funnel.overall_finals_qualification_pct}%`,
        sub: `${funnel.total_grand_finals_slots} Finals Slots from ${funnel.total_registered_entrants.toLocaleString()} Entrants`,
        grad: "linear-gradient(135deg, #1D4ED8, #0B1E4A)"
      },
      {
        title: "Audit Integrity",
        big: `${audit.team_spelling_variants_normalized} Aliases Fixed`,
        sub: `${audit.raw_team_result_rows} → ${audit.clean_team_result_rows} Rows · ${audit.kpi_total_points_bugs_fixed} KPI Bugs Reconciled`,
        grad: "linear-gradient(135deg, #0D9488, #083344)"
      },
      {
        title: "KIE Time Decay",
        big: `${org.decayed_pts} KIE`,
        sub: `vs ${org.raw_pts} Raw Points (100% / 50% / 10% Weights)`,
        grad: "linear-gradient(135deg, #4338CA, #1E1B4B)"
      },
      {
        title: "Scout Signals",
        big: `${org.wwcd} WWCD · ${org.finish_share}% Fin`,
        sub: "Good & Watchout Analytics Summary",
        grad: "linear-gradient(135deg, #D97706, #78350F)"
      }
    ];

    // Stack positions based on active card
    const activeIdx = state.walletCard;

    function renderDetailHtml() {
      if (activeIdx === 0) {
        const prizeRows = org.ranks.filter(r => r.prize > 0);
        const topEarners = [...globalStandings].sort((a, b) => b.prize_inr - a.prize_inr).slice(0, 5);
        const maxEarn = Math.max(...topEarners.map(e => e.prize_inr), 1);
        return `
          <div class="card-head">
            <div>
              <div class="card-title">Where the Prize Money Came From (${esc(org.team_name)})</div>
              <div class="card-sub">Verified tournament payouts in INR across the 8-event circuit</div>
            </div>
            <span class="mini-pill">${fmtINR(org.prize_inr)}</span>
          </div>
          ${prizeRows.length ? prizeRows.map(r => `
            <div class="wd-bar-row">
              <div class="wd-bar-head"><span>${esc(tourneyById[r.tid].tournament_name)} (Rank #${r.rank})</span><strong>${fmtINR(r.prize)}</strong></div>
              <div class="wd-track"><div class="wd-fill" style="width:${Math.round((r.prize / org.prize_inr)*100)}%;"></div></div>
            </div>
          `).join("") : `<p style="color:#94A3B8;font-size:12.5px;margin:12px 0;">No cash payouts recorded yet for ${esc(org.team_name)} in this 8-tournament Grand Finals split.</p>`}
          <div class="card-title" style="margin:18px 0 10px;">Top 5 Prize-Winning Organizations</div>
          ${topEarners.map(e => `
            <div class="ledger-item">
              <div style="display:flex;align-items:center;gap:8px;">${logoHtml(e, 20)}<span>${esc(e.team_name)}</span></div>
              <strong>${fmtINR(e.prize_inr)}</strong>
            </div>
          `).join("")}
        `;
      }
      if (activeIdx === 1) {
        const tiers = [
          { lbl: "Open Grassroots (Gully Wars 2026)", pct: 1.56, note: "16 / 1,024 teams" },
          { lbl: "Official S-Tier (BGIS & BMPS)", pct: 2.71, note: "64 / 2,360 teams" },
          { lbl: "Campus Circuit (KIE CCT 2026)", pct: 12.50, note: "16 / 128 teams" },
          { lbl: "Official A-Tier & Rising Star", pct: 25.00, note: "32 / 128 teams" },
        ];
        return `
          <div class="card-head">
            <div>
              <div class="card-title">Grassroots-to-Pro Qualification Funnel</div>
              <div class="card-sub">3,640 total registered squads narrow to 128 Grand Finals seats (3.52% overall)</div>
            </div>
          </div>
          ${tiers.map(t => `
            <div class="wd-bar-row">
              <div class="wd-bar-head"><span>${t.lbl}</span><strong>${t.pct}% <small style="color:#94A3B8;">(${t.note})</small></strong></div>
              <div class="wd-track"><div class="wd-fill" style="width:${Math.min(100, t.pct * 3.5)}%;"></div></div>
            </div>
          `).join("")}
          <div class="two-col-ledger">
            <div class="ledger-box">
              <div class="card-title" style="margin-bottom:6px;">Pro S/A-Tier Prize Pool</div>
              ${D.tournaments.filter(t => t.circuit_type === "Pro").map(t => `
                <div class="ledger-item"><span>${esc(t.tournament_name)}</span><strong>${fmtINR(t.prize_pool_inr)}</strong></div>
              `).join("")}
            </div>
            <div class="ledger-box">
              <div class="card-title" style="margin-bottom:6px;">Grassroots &amp; Campus Pool</div>
              ${D.tournaments.filter(t => t.circuit_type !== "Pro").map(t => `
                <div class="ledger-item"><span>${esc(t.tournament_name)}</span><strong>${fmtINR(t.prize_pool_inr)}</strong></div>
              `).join("")}
            </div>
          </div>
        `;
      }
      if (activeIdx === 2) {
        return `
          <div class="card-head">
            <div>
              <div class="card-title">Data Quality Audit Ledger (Raw → Star Schema)</div>
              <div class="card-sub">Deterministic ETL fixes from Anshu's Python &amp; SQL pipeline</div>
            </div>
          </div>
          <div class="two-col-ledger">
            <div class="ledger-box">
              <div class="card-title" style="margin-bottom:8px;">Audit Reconciliation Counts</div>
              <div class="ledger-item"><span>Team Spelling Variants Unified</span><strong style="color:#00FF85;">${audit.team_spelling_variants_normalized}</strong></div>
              <div class="ledger-item"><span>KPI Total Points Bugs Fixed</span><strong style="color:#FACC15;">${audit.kpi_total_points_bugs_fixed}</strong></div>
              <div class="ledger-item"><span>Missing Athlete Roles Backfilled</span><strong style="color:#38BDF8;">${audit.missing_player_roles_backfilled}</strong></div>
              <div class="ledger-item"><span>Non-ISO Date Strings Standardized</span><strong>${audit.non_iso_date_strings_standardized}</strong></div>
              <div class="ledger-item"><span>Duplicate Record Rows Cut</span><strong style="color:#FB7185;">${audit.duplicate_records_removed}</strong></div>
              <div class="ledger-item"><span>Missing Prize Pools Restored</span><strong>${audit.missing_prize_pools_restored}</strong></div>
            </div>
            <div class="ledger-box">
              <div class="card-title" style="margin-bottom:8px;">Examples Normalized</div>
              <div class="ledger-item"><span>iQOO SouL / iQOOSOUL</span><strong>Team SouL</strong></div>
              <div class="ledger-item"><span>GODL / Godlike Esports</span><strong>GodLike Esports</strong></div>
              <div class="ledger-item"><span>RNTX / Revenant Xspark</span><strong>Revenant XSpark</strong></div>
              <div class="ledger-item"><span>30th Oct 2026 / 14 Aug 2025</span><strong>YYYY-MM-DD</strong></div>
              <div class="ledger-item"><span>Gully Wars Missing Pool</span><strong>₹10.0L Restored</strong></div>
            </div>
          </div>
        `;
      }
      if (activeIdx === 3) {
        return `
          <div class="card-head">
            <div>
              <div class="card-title">KIE Recency Multiplier Breakdown (${esc(org.team_name)})</div>
              <div class="card-sub">100% (<=6 months) · 50% (7–12 months) · 10% (>12 months)</div>
            </div>
          </div>
          ${org.ranks.map(r => {
            const trn = tourneyById[r.tid];
            const mult = r.pts ? Math.round((r.dec / r.pts) * 100) : 0;
            return `
              <div class="wd-bar-row">
                <div class="wd-bar-head"><span>${esc(trn.tournament_name)} (Weight: ${mult}%)</span><strong>${r.dec.toFixed(1)} KIE <small style="color:#94A3B8;">from ${r.pts} raw</small></strong></div>
                <div class="wd-track"><div class="wd-fill" style="width:${mult}%;"></div></div>
              </div>
            `;
          }).join("")}
        `;
      }
      // Card 4: Good and Bad Scout Summary
      const avgZ = squad.length ? (squad.reduce((a, b) => a + b.zero_rate, 0) / squad.length).toFixed(1) : "0.0";
      const avgFive = squad.length ? (squad.reduce((a, b) => a + b.five_rate, 0) / squad.length).toFixed(1) : "0.0";
      return `
        <div class="card-head">
          <div>
            <div class="card-title">Good &amp; Watchout Scouting Ledger (${esc(org.team_name)})</div>
            <div class="card-sub">Derived directly from ${org.finals} Grand Finals &amp; ${squad.reduce((a,b)=>a+b.matches,0)} match logs</div>
          </div>
        </div>
        <div class="two-col-ledger">
          <div class="ledger-box">
            <div class="card-title" style="color:#22C55E;margin-bottom:8px;">Strengths</div>
            <div class="finding-bullet"><span class="f-dot" style="background:#22C55E;"></span><span>Ranked <strong>#${org.kie_rank}</strong> globally with <strong>${org.decayed_pts}</strong> KIE points.</span></div>
            <div class="finding-bullet"><span class="f-dot" style="background:#22C55E;"></span><span>Converted <strong>${org.wwcd}</strong> Chicken Dinners (${org.finish_share}% finish points share).</span></div>
            <div class="finding-bullet"><span class="f-dot" style="background:#22C55E;"></span><span><strong>${avgFive}%</strong> of player-maps hit 5+ eliminations.</span></div>
          </div>
          <div class="ledger-box">
            <div class="card-title" style="color:#EF4444;margin-bottom:8px;">Watchouts</div>
            <div class="finding-bullet"><span class="f-dot" style="background:#EF4444;"></span><span>Squad averages <strong>${avgZ}%</strong> zero-elimination matches across Erangel/Miramar/Rondo.</span></div>
            <div class="finding-bullet"><span class="f-dot" style="background:#EF4444;"></span><span>${org.finish_share > 51 ? "Finish-heavy playstyle — early wipe vulnerability if rotations slip." : "Position-leaning macro — can miss aggressive tiebreaker finish bonus."}</span></div>
          </div>
        </div>
      `;
    }

    el.innerHTML = `
      <div class="wallet-header">
        ${logoHtml(org, 44)}
        <div>
          <h2 style="font-size:21px;font-weight:800;">${esc(org.team_name)} · Prize, Funnel &amp; Audit Wallet</h2>
          <p style="font-size:12px;color:#94A3B8;">Flip through the 5 stacked cards. The analytics ledger updates to match.</p>
        </div>
      </div>

      <div class="wallet-grid">
        <div class="wallet-stack-col">
          <div class="wallet-stack">
            ${(() => {
              let slot = 0;
              return cards.map((c, idx) => {
                const isAct = idx === activeIdx;
                let topPx, z, scale;
                if (isAct) {
                  topPx = 198;
                  z = 20;
                  scale = 1;
                } else {
                  topPx = slot * 46;
                  z = slot + 1;
                  scale = 0.94 + slot * 0.015;
                  slot += 1;
                }
                return `
                  <div class="w-card ${isAct ? "is-active" : ""}" data-wcard="${idx}"
                       style="top:${topPx}px;z-index:${z};background:${c.grad};transform:scale(${scale});">
                    <div class="w-card-top">
                      <div style="display:flex;align-items:center;gap:8px;">
                        <span class="w-card-label">${esc(c.title)}</span>
                        ${!isAct ? `<span class="w-card-preview">${esc(c.big)}</span>` : ""}
                      </div>
                      <div class="w-card-chip"></div>
                    </div>
                    <div>
                      <div class="w-card-big">${esc(c.big)}</div>
                      <div class="w-card-sub">${esc(c.sub)}</div>
                    </div>
                  </div>
                `;
              }).join("");
            })()}
          </div>

          <div class="wallet-pills">
            ${cards.map((c, idx) => `
              <button class="w-pill-btn ${idx === activeIdx ? "active" : ""}" data-wpill="${idx}">${esc(c.title)}</button>
            `).join("")}
          </div>
        </div>

        <div class="glass-card wallet-detail-panel">
          ${renderDetailHtml()}
        </div>
      </div>
    `;

    el.querySelectorAll("[data-wcard], [data-wpill]").forEach(node => {
      node.addEventListener("click", () => {
        state.walletCard = Number(node.dataset.wcard ?? node.dataset.wpill);
        renderWallet();
      });
    });
  }

  // ==================== SCREEN 5: SQUAD DUEL (NEXT MATCH STYLE) ====================
  function renderDuel() {
    const el = document.getElementById("screen-duel");
    const orgA = standingById[state.selectedTeam];
    const orgB = standingById[state.opponentTeam];
    const sqA = computePlayerLeaders("ALL", orgA.team_id);
    const sqB = computePlayerLeaders("ALL", orgB.team_id);

    const avgDmgA = sqA.length ? Number((sqA.reduce((a, b) => a + b.damage, 0) / sqA.reduce((a, b) => a + b.matches, 0)).toFixed(1)) : 0;
    const avgDmgB = sqB.length ? Number((sqB.reduce((a, b) => a + b.damage, 0) / sqB.reduce((a, b) => a + b.matches, 0)).toFixed(1)) : 0;
    const finMA = sqA.length ? Number((sqA.reduce((a, b) => a + b.finishes, 0) / sqA.reduce((a, b) => a + b.matches, 0)).toFixed(2)) : 0;
    const finMB = sqB.length ? Number((sqB.reduce((a, b) => a + b.finishes, 0) / sqB.reduce((a, b) => a + b.matches, 0)).toFixed(2)) : 0;

    function buildFindings(org, sq) {
      const topP = [...sq].sort((a, b) => b.finishes - a.finishes)[0];
      const avgZ = sq.length ? (sq.reduce((a, b) => a + b.zero_rate, 0) / sq.length).toFixed(1) : "0";
      return {
        good: [
          `Ranked #${org.kie_rank} KIE (${org.decayed_pts} decayed pts across ${org.finals} finals).`,
          topP ? `${topP.display_ign} (${topP.role}) leads squad with ${topP.fin_per_match} fin/match.` : "Balanced squad contribution."
        ],
        bad: [
          `Zero-elim rate averages ${avgZ}% across Erangel, Miramar & Rondo.`,
          org.finish_share < 50 ? `Position-weighted (${org.finish_share}% finish share) in late circles.` : `Aggression-heavy (${org.finish_share}% finish share) increases early team-wipe risk.`
        ]
      };
    }

    const fA = buildFindings(orgA, sqA);
    const fB = buildFindings(orgB, sqB);

    const h2hMetrics = [
      { label: "KIE Decayed Points", a: orgA.decayed_pts, b: orgB.decayed_pts },
      { label: "Total WWCD Wins", a: orgA.wwcd, b: orgB.wwcd },
      { label: "Finish Points", a: orgA.finish_pts, b: orgB.finish_pts },
      { label: "Avg Damage / Match", a: avgDmgA, b: avgDmgB },
      { label: "Finishes / Player-Match", a: finMA, b: finMB },
    ];

    function renderSideColumn(org, findings, color) {
      const last5 = org.ranks.slice(-5).reverse();
      return `
        <div class="glass-card duel-side-card" style="border-top:3px solid ${color};">
          <div class="duel-club-banner" style="background:linear-gradient(135deg, ${color}33, rgba(10,20,40,0.9));border-color:${color}66;">
            ${logoHtml(org, 36)}
            <div>
              <div style="font-size:15px;font-weight:800;">${esc(org.team_name)}</div>
              <div style="font-size:11px;color:#CBD5E1;">KIE #${org.kie_rank} · ${esc(org.region)} · ${org.decayed_pts} pts</div>
            </div>
          </div>

          <div>
            <div class="card-title" style="margin-bottom:6px;">Last ${last5.length} Tournaments</div>
            ${last5.map(r => {
              const cls = r.rank === 1 ? "dot-win" : r.rank <= 4 ? "dot-top" : r.rank <= 8 ? "dot-mid" : "dot-low";
              return `
                <div class="duel-form-row">
                  <span style="color:#CBD5E1;">${esc(tourneyById[r.tid].tournament_name)}</span>
                  <div style="display:flex;align-items:center;gap:8px;">
                    <span style="color:#94A3B8;font-size:10.5px;">${r.pts} pts · ${r.wwcd}W</span>
                    <span class="form-dot ${cls}" style="width:20px;">#${r.rank}</span>
                  </div>
                </div>
              `;
            }).join("")}
          </div>

          <div>
            <div class="card-title" style="margin-bottom:6px;">Key Scouting Findings</div>
            ${findings.good.map(g => `<div class="finding-bullet"><span class="f-dot" style="background:#22C55E;"></span><span>${esc(g)}</span></div>`).join("")}
            ${findings.bad.map(b => `<div class="finding-bullet"><span class="f-dot" style="background:#EF4444;"></span><span>${esc(b)}</span></div>`).join("")}
          </div>
        </div>
      `;
    }

    el.innerHTML = `
      <div class="duel-top">
        <select class="duel-select" id="duelSelectA">
          ${globalStandings.map(s => `<option value="${s.team_id}" ${s.team_id === orgA.team_id ? "selected" : ""}>${esc(s.team_name)} (#${s.kie_rank})</option>`).join("")}
        </select>
        <div class="duel-vs-title">
          <h2>${esc(orgA.team_name)} <span style="color:#94A3B8;font-weight:600;">vs</span> ${esc(orgB.team_name)}</h2>
          <p>4v4 Active Drop Lineups · Head-to-Head Circuit Comparison</p>
        </div>
        <select class="duel-select" id="duelSelectB">
          ${globalStandings.map(s => `<option value="${s.team_id}" ${s.team_id === orgB.team_id ? "selected" : ""}>${esc(s.team_name)} (#${s.kie_rank})</option>`).join("")}
        </select>
      </div>

      <div class="duel-3col">
        ${renderSideColumn(orgA, fA, orgA.colors.primary)}

        <div class="duel-center-col">
          <div class="duel-pitch-box">
            <div class="duel-squad-nodes">
              ${sqA.map(p => `
                <div class="player-node">
                  ${avatarHtml(p, 52, orgA.colors.primary)}
                  <span class="node-name">${esc(p.display_ign)}</span>
                  <span class="node-meta">${esc(p.role)} · ${p.fin_per_match}/m</span>
                </div>
              `).join("")}
            </div>
            <div class="duel-squad-nodes">
              ${sqB.map(p => `
                <div class="player-node">
                  ${avatarHtml(p, 52, orgB.colors.primary)}
                  <span class="node-name">${esc(p.display_ign)}</span>
                  <span class="node-meta" style="color:#38BDF8;">${esc(p.role)} · ${p.fin_per_match}/m</span>
                </div>
              `).join("")}
            </div>
          </div>

          <div class="glass-card h2h-card">
            <div class="card-title" style="margin-bottom:10px;text-align:center;">Circuit Head-to-Head Comparison</div>
            ${h2hMetrics.map(m => {
              const tot = (m.a + m.b) || 1;
              const pctA = Math.round((m.a / tot) * 100);
              const pctB = 100 - pctA;
              return `
                <div class="h2h-row">
                  <div class="h2h-labels">
                    <span style="color:${orgA.colors.primary};">${m.a}</span>
                    <span style="color:#CBD5E1;font-weight:600;">${esc(m.label)}</span>
                    <span style="color:${orgB.colors.primary};">${m.b}</span>
                  </div>
                  <div class="h2h-track">
                    <div class="h2h-bar-a" style="width:${pctA}%;background:${orgA.colors.primary};"></div>
                    <div class="h2h-bar-b" style="width:${pctB}%;background:${orgB.colors.primary};"></div>
                  </div>
                </div>
              `;
            }).join("")}
          </div>
        </div>

        ${renderSideColumn(orgB, fB, orgB.colors.primary)}
      </div>
    `;

    document.getElementById("duelSelectA").addEventListener("change", e => {
      state.selectedTeam = e.target.value;
      if (state.opponentTeam === state.selectedTeam) {
        state.opponentTeam = state.selectedTeam === "TM01" ? "TM02" : "TM01";
      }
      applyTheme();
      renderTopBar();
      renderDuel();
    });
    document.getElementById("duelSelectB").addEventListener("change", e => {
      state.opponentTeam = e.target.value;
      applyTheme();
      renderDuel();
    });
  }

  function renderActiveScreen() {
    if (state.screen !== "map") stopPlay();
    if (state.screen === "overview") renderOverview();
    else if (state.screen === "arena") renderArena();
    else if (state.screen === "map") renderMapCombat();
    else if (state.screen === "wallet") renderWallet();
    else if (state.screen === "duel") renderDuel();
  }

  // Event wiring
  document.querySelectorAll("#screenTabs .tab-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      state.screen = btn.dataset.screen;
      updateTabs();
      renderActiveScreen();
    });
  });

  document.getElementById("allOrgsDropdown").addEventListener("change", e => {
    selectTeam(e.target.value);
  });

  // Boot
  applyTheme();
  renderTopBar();
  updateTabs();
  renderActiveScreen();
})();
</script>
</body>
</html>
"""

final_html = HTML_TEMPLATE.replace("__EMBEDDED_DATA__", data_str)
with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(final_html)

print("Generated:", OUT_HTML, "size:", os.path.getsize(OUT_HTML), "bytes")
