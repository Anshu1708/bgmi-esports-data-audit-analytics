import base64
import csv
import io
import json
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

PORTFOLIO_BASE = Path(__file__).resolve().parent.parent
DATA_JSON = PORTFOLIO_BASE / "outputs" / "assets" / "dashboard_data.json"
ASSETS_DIR = PORTFOLIO_BASE / "outputs" / "assets"
MEDIA_OUT = PORTFOLIO_BASE / "powerbi" / "BGMI_Esports_App_Media"
REPORT_RES = PORTFOLIO_BASE / "powerbi" / "BGMI_Esports_App_Dashboard.Report" / "StaticResources" / "RegisteredResources"

MEDIA_OUT.mkdir(parents=True, exist_ok=True)
REPORT_RES.mkdir(parents=True, exist_ok=True)

with open(DATA_JSON, "r", encoding="utf-8") as f:
    D = json.load(f)


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def quantize_png_data_uri(im: Image.Image, max_chars: int = 24000) -> str:
    """Convert PIL RGBA image into palette-quantized PNG data URI strictly under max_chars."""
    for colors in (128, 96, 64, 48, 32):
        q = im.convert("RGBA").quantize(colors=colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        buf = io.BytesIO()
        q.save(buf, format="PNG", optimize=True)
        uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
        if len(uri) <= max_chars:
            return uri
    # Resize down 20% if still large
    w, h = im.size
    im_small = im.resize((max(32, int(w * 0.8)), max(32, int(h * 0.8))), Image.Resampling.LANCZOS)
    q = im_small.convert("RGBA").quantize(colors=48, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    buf = io.BytesIO()
    q.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def make_team_logo_uri(logo_rel: str | None, tag: str, primary_hex: str, secondary_hex: str) -> str:
    size = 84
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    if logo_rel:
        src = PORTFOLIO_BASE / "outputs" / logo_rel
        if src.exists():
            im = Image.open(src).convert("RGBA")
            im.thumbnail((74, 74), Image.Resampling.LANCZOS)
            # Subtle dark glass badge backing so dark crests like TM04/TM16 always stay sharp on dark tables
            draw = ImageDraw.Draw(canvas)
            r_col = hex_to_rgb(primary_hex)
            draw.rounded_rectangle(
                [(2, 2), (size - 3, size - 3)],
                radius=16,
                fill=(13, 23, 44, 210),
                outline=(r_col[0], r_col[1], r_col[2], 170),
                width=2,
            )
            ox = (size - im.width) // 2
            oy = (size - im.height) // 2
            canvas.alpha_composite(im, (ox, oy))
            return quantize_png_data_uri(canvas, max_chars=14000)

    # Monogram crest fallback for campus teams
    draw = ImageDraw.Draw(canvas)
    c1 = hex_to_rgb(primary_hex)
    c2 = hex_to_rgb(secondary_hex)
    draw.rounded_rectangle([(3, 3), (size - 4, size - 4)], radius=18, fill=(c1[0], c1[1], c1[2], 235), outline=(c2[0], c2[1], c2[2], 220), width=3)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 24)
    except Exception:
        font = ImageFont.load_default()
    draw.text((size // 2, size // 2), tag[:4], fill=(255, 255, 255, 255), font=font, anchor="mm")
    return quantize_png_data_uri(canvas, max_chars=10000)


def check_cutout_alpha(fpath: Path) -> bool:
    if not fpath.exists() or fpath.suffix.lower() != ".png":
        return False
    im = Image.open(fpath).convert("RGBA")
    corners = [
        im.getpixel((0, 0))[3],
        im.getpixel((im.width - 1, 0))[3],
        im.getpixel((0, im.height - 1))[3],
        im.getpixel((im.width - 1, im.height - 1))[3],
    ]
    return min(corners) < 30


def make_player_avatar_uri(photo_rel: str | None, ign: str, primary_hex: str) -> str:
    size = 84
    bg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(bg)
    c1 = hex_to_rgb(primary_hex)
    draw.ellipse([(2, 2), (size - 3, size - 3)], fill=(18, 30, 56, 255))

    if photo_rel:
        src = PORTFOLIO_BASE / "outputs" / photo_rel
        if src.exists():
            im = Image.open(src).convert("RGBA")
            # Cover-crop emphasizing upper/top portion for face visibility
            target = size - 8
            scale = max(target / im.width, target / im.height)
            rw, rh = int(round(im.width * scale)), int(round(im.height * scale))
            resized = im.resize((rw, rh), Image.Resampling.LANCZOS)
            left = max(0, (rw - target) // 2)
            top = max(0, int((rh - target) * 0.12))
            cropped = resized.crop((left, top, left + target, top + target))

            mask = Image.new("L", (target, target), 0)
            ImageDraw.Draw(mask).ellipse([(0, 0), (target - 1, target - 1)], fill=255)
            circle_img = Image.new("RGBA", (size, size), (15, 25, 48, 255))
            # Paint slight dark gradient inside circle for transparent PNG cutouts
            circle_img.paste(cropped, (4, 4), mask)
            # Clip full circle outline cleanly
            outer_mask = Image.new("L", (size, size), 0)
            ImageDraw.Draw(outer_mask).ellipse([(3, 3), (size - 4, size - 4)], fill=255)
            final = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            final.paste(circle_img, (0, 0), outer_mask)
            d2 = ImageDraw.Draw(final)
            d2.ellipse([(2, 2), (size - 3, size - 3)], outline=(c1[0], c1[1], c1[2], 230), width=3)
            return quantize_png_data_uri(final, max_chars=14000)

    # Stylized monogram badge
    draw.ellipse([(2, 2), (size - 3, size - 3)], fill=(int(c1[0]*0.32+14), int(c1[1]*0.32+22), int(c1[2]*0.32+42), 255), outline=(c1[0], c1[1], c1[2], 225), width=3)
    initials = "".join([w[0] for w in ign.replace("_", " ").split() if w])[:2].upper() or ign[:2].upper()
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 28)
    except Exception:
        font = ImageFont.load_default()
    draw.text((size // 2, size // 2), initials, fill=(248, 250, 252, 255), font=font, anchor="mm")
    return quantize_png_data_uri(bg, max_chars=8000)


def make_player_hero_uri(photo_rel: str | None, ign: str, primary_hex: str) -> str:
    """150x210 transparent PNG for LAN Arena MVP showcase (borderless cutout or glowing arch spotlight frame)."""
    w, h = 150, 210
    c1 = hex_to_rgb(primary_hex)
    if photo_rel:
        src = PORTFOLIO_BASE / "outputs" / photo_rel
        if src.exists():
            is_cut = check_cutout_alpha(src)
            im = Image.open(src).convert("RGBA")
            if is_cut:
                im.thumbnail((146, 200), Image.Resampling.LANCZOS)
                canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                # Soft ground glow ellipse
                glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                ImageDraw.Draw(glow).ellipse([(20, h - 32), (w - 20, h - 6)], fill=(c1[0], c1[1], c1[2], 125))
                glow = glow.filter(ImageFilter.GaussianBlur(7))
                canvas.alpha_composite(glow, (0, 0))
                ox = (w - im.width) // 2
                oy = h - im.height - 6
                canvas.alpha_composite(im, (ox, max(0, oy)))
                return quantize_png_data_uri(canvas, max_chars=24000)
            else:
                # Arch spotlight card so white studio PNG/JPG looks like an esports broadcast card
                inner_w, inner_h = w - 8, h - 8
                scale = max(inner_w / im.width, inner_h / im.height)
                rw, rh = int(round(im.width * scale)), int(round(im.height * scale))
                resized = im.resize((rw, rh), Image.Resampling.LANCZOS)
                left = max(0, (rw - inner_w) // 2)
                cropped = resized.crop((left, 0, left + inner_w, inner_h))

                # Mask rounded-top arch shape
                mask = Image.new("L", (inner_w, inner_h), 0)
                md = ImageDraw.Draw(mask)
                md.pieslice([(0, 0), (inner_w - 1, inner_w - 1)], 180, 360, fill=255)
                md.rounded_rectangle([(0, inner_w // 2), (inner_w - 1, inner_h - 1)], radius=14, fill=255)

                canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                # Outer glowing border arch
                bd = ImageDraw.Draw(canvas)
                bd.pieslice([(1, 1), (w - 2, w - 2)], 180, 360, fill=(c1[0], c1[1], c1[2], 235))
                bd.rounded_rectangle([(1, w // 2), (w - 2, h - 2)], radius=16, fill=(18, 30, 56, 255), outline=(c1[0], c1[1], c1[2], 235), width=3)

                canvas.paste(cropped, (4, 4), mask)
                # Bottom gradient fade over arch bottom edge
                fade = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                fd = ImageDraw.Draw(fade)
                for y_off in range(44):
                    alpha = int((y_off / 44) * 185)
                    fd.line([(6, h - 48 + y_off), (w - 7, h - 48 + y_off)], fill=(8, 16, 34, alpha))
                canvas.alpha_composite(fade)
                return quantize_png_data_uri(canvas, max_chars=24000)

    # Monogram arch fallback
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([(4, 8), (w - 5, h - 5)], radius=22, fill=(15, 27, 52, 240), outline=(c1[0], c1[1], c1[2], 210), width=3)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 40)
    except Exception:
        font = ImageFont.load_default()
    d.text((w // 2, h // 2 - 8), ign[:4].upper(), fill=(255, 255, 255, 235), font=font, anchor="mm")
    return quantize_png_data_uri(canvas, max_chars=12000)


def build_media_csvs():
    # Compute KIE ranks & star players from audited CSVs/JSON
    team_pts = {}
    team_prize = {}
    for r in D["team_results"]:
        tid = r["team_id"]
        team_pts[tid] = team_pts.get(tid, 0.0) + float(r["decayed_global_points"])
        team_prize[tid] = team_prize.get(tid, 0) + int(r["prize_won_inr"])

    ranked_teams = sorted(D["teams"], key=lambda t: (-round(team_pts.get(t["team_id"], 0.0), 1), t["team_id"]))
    rank_by_tid = {t["team_id"]: i + 1 for i, t in enumerate(ranked_teams)}

    player_fin = {}
    for s in D["player_stats"]:
        pid = s["player_id"]
        player_fin[pid] = player_fin.get(pid, 0) + int(s["finishes"])

    star_by_tid = {}
    for tid in [t["team_id"] for t in D["teams"]]:
        roster = [p for p in D["players"] if p["team_id"] == tid]
        if roster:
            best = max(roster, key=lambda p: (player_fin.get(p["player_id"], 0), 1 if p.get("photo") else 0))
            star_by_tid[tid] = best["player_id"]

    # 1. team_media.csv
    team_rows = []
    max_t_len = 0
    for t in D["teams"]:
        tid = t["team_id"]
        short = t["team_name"].replace(" Esports", "")
        logo_uri = make_team_logo_uri(t.get("logo"), t["team_tag"], t["colors"]["primary"], t["colors"]["secondary"])
        max_t_len = max(max_t_len, len(logo_uri))
        team_rows.append([
            tid,
            short,
            rank_by_tid[tid],
            t["colors"]["primary"],
            t["colors"]["secondary"],
            team_prize.get(tid, 0),
            logo_uri,
        ])

    with open(MEDIA_OUT / "team_media.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["team_id", "team_short", "kie_rank", "primary_hex", "secondary_hex", "total_prize_won_inr", "logo_data_url"])
        w.writerows(team_rows)

    # 2. player_media.csv
    team_colors = {t["team_id"]: t["colors"]["primary"] for t in D["teams"]}
    pl_rows = []
    max_a_len, max_h_len = 0, 0
    for p in D["players"]:
        pid = p["player_id"]
        tid = p["team_id"]
        prim = team_colors.get(tid, "#38BDF8")
        av_uri = make_player_avatar_uri(p.get("photo"), p["display_ign"], prim)
        hero_uri = make_player_hero_uri(p.get("photo"), p["display_ign"], prim)
        max_a_len = max(max_a_len, len(av_uri))
        max_h_len = max(max_h_len, len(hero_uri))
        is_star = 1 if star_by_tid.get(tid) == pid else 0
        pl_rows.append([
            pid,
            p["display_ign"],
            p["real_name"],
            is_star,
            1 if p.get("photo") else 0,
            av_uri,
            hero_uri,
        ])

    with open(MEDIA_OUT / "player_media.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["player_id", "display_ign", "real_name", "is_team_star", "has_real_photo", "avatar_data_url", "hero_data_url"])
        w.writerows(pl_rows)

    # 3. dim_maps.csv & map_zones.csv
    with open(MEDIA_OUT / "dim_maps.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["map_name", "map_order", "map_color"])
        w.writerows([
            ["Rondo", 1, "#A3E635"],
            ["Erangel", 2, "#38BDF8"],
            ["Miramar", 3, "#F97316"],
        ])

    with open(MEDIA_OUT / "map_zones.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["zone_id", "zone_name", "map_name", "coord_x", "coord_y", "sector_role"])
        w.writerows([
            ["Z1", "Rondo Central", "Rondo", 66, 62, "Hot-Drop Rotation Hub"],
            ["Z2", "Erangel Pochinki", "Erangel", 38, 56, "Central Clash Sector"],
            ["Z3", "Erangel School", "Erangel", 52, 76, "High-Elim Apartment Drop"],
            ["Z4", "Miramar Pecado", "Miramar", 24, 24, "Early Fight Power Drop"],
            ["Z5", "Rondo Ridge", "Rondo", 80, 42, "Late-Zone Sniper Ridge"],
        ])

    # 4. dim_duel_metric.csv
    with open(MEDIA_OUT / "dim_duel_metric.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["metric_id", "metric_label", "sort_order"])
        w.writerows([
            ["KIE", "KIE Decayed Points", 1],
            ["WWCD", "Total WWCD Wins", 2],
            ["FIN", "Finish Points", 3],
            ["DMG", "Avg Damage / Match", 4],
            ["FPM", "Finishes / Player-Match", 5],
        ])

    # 5. dim_audit_ledger.csv (verbatim audit evidence matching project README)
    with open(MEDIA_OUT / "dim_audit_ledger.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["audit_id", "audit_check", "records_fixed", "sample_normalized", "severity", "sort_order"])
        w.writerows([
            ["A1", "Team Spelling Variants Unified", 81, "iQOO SouL / SOUL -> Team SouL", "High", 1],
            ["A2", "KPI Total Points Arithmetic Bugs", 22, "Pos + Fin != Total Reconciled", "Critical", 2],
            ["A3", "Missing Athlete Roles Backfilled", 22, "Blank Role -> IGL / Assaulter", "Medium", 3],
            ["A4", "Non-ISO Date Strings Standardized", 12, "30th Oct 2026 -> 2026-10-30", "Medium", 4],
            ["A5", "Duplicate Record Rows Cut", 4, "132 Raw -> 128 Unique Rows", "High", 5],
            ["A6", "Missing Prize Pools Restored", 1, "Gully Wars Pool -> INR 10.0L", "High", 6],
        ])

    print(f"CSV generation complete: max logo={max_t_len}, max avatar={max_a_len}, max hero={max_h_len} chars")
    assert max(max_t_len, max_a_len, max_h_len) < 28000, "Media URL exceeds safe Power BI 32K char cap!"


# ================== HUD BACKGROUND GENERATION (1280x720) ==================
W, H = 1280, 720


def grad_bg(top_col, bot_col, radial_accent=None, accent_pos=(200, 120), accent_r=460):
    img = Image.new("RGBA", (W, H), top_col + (255,))
    draw = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        r = int(top_col[0] * (1 - t) + bot_col[0] * t)
        g = int(top_col[1] * (1 - t) + bot_col[1] * t)
        b = int(top_col[2] * (1 - t) + bot_col[2] * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b, 255))
    if radial_accent:
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        cx, cy = accent_pos
        gd.ellipse([(cx - accent_r, cy - accent_r), (cx + accent_r, cy + accent_r)], fill=radial_accent + (90,))
        glow = glow.filter(ImageFilter.GaussianBlur(110))
        img.alpha_composite(glow)
    return img


def draw_glass_card(img: Image.Image, box: tuple[int, int, int, int], fill=(12, 22, 44, 195), outline=(255, 255, 255, 34), radius=12):
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    x1, y1, x2, y2 = box
    d.rounded_rectangle([(x1, y1), (x2, y2)], radius=radius, fill=fill, outline=outline, width=1)
    img.alpha_composite(overlay)


def draw_shared_topbar(img: Image.Image, screen_title: str, trn_badge=True):
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.rectangle([(0, 0), (W, 50)], fill=(6, 13, 29, 232))
    d.line([(0, 50), (W, 50)], fill=(255, 255, 255, 30), width=1)
    img.alpha_composite(overlay)

    if trn_badge:
        logo_p = ASSETS_DIR / "logos" / "TRN_BGIS.png"
        if logo_p.exists():
            im = Image.open(logo_p).convert("RGBA")
            im.thumbnail((26, 26), Image.Resampling.LANCZOS)
            img.alpha_composite(im, (14, 12))

    d2 = ImageDraw.Draw(img)
    try:
        fb = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 13)
        fs = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 10)
    except Exception:
        fb = fs = ImageFont.load_default()
    d2.text((46, 17), "BGMI PRO CIRCUIT", fill=(248, 250, 252, 255), font=fb)
    d2.line([(178, 13), (178, 37)], fill=(255, 255, 255, 38), width=1)
    # Footer subtle watermark
    d2.text((16, H - 15), f"Anshu Chaudhary · BGMI Esports Star Schema Power BI App · {screen_title}", fill=(148, 163, 184, 180), font=fs)


def render_backgrounds():
    try:
        f_h1 = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 20)
        f_sub = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 11)
        f_cap = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 11)
    except Exception:
        f_h1 = f_sub = f_cap = ImageFont.load_default()

    # ---------- SCREEN 1: OVERVIEW (Plum/Indigo App Theme) ----------
    s1 = grad_bg((26, 6, 44), (11, 13, 36), radial_accent=(147, 51, 234), accent_pos=(260, 140), accent_r=420)
    draw_shared_topbar(s1, "Overview · KIE Global Circuit 2025-2026")
    # Banner title slot
    draw_glass_card(s1, (16, 56, 708, 108), fill=(58, 16, 92, 160), outline=(255, 255, 255, 36), radius=12)
    logo_p = ASSETS_DIR / "logos" / "TRN_BGIS.png"
    if logo_p.exists():
        b = Image.open(logo_p).convert("RGBA")
        b.thumbnail((34, 34), Image.Resampling.LANCZOS)
        s1.alpha_composite(b, (26, 65))
    d1 = ImageDraw.Draw(s1)
    d1.text((70, 62), "BGMI Esports · KIE Global Circuit 2025-2026", fill=(255, 255, 255, 255), font=f_h1)
    d1.text((70, 88), "8 Tournaments (BGIS '25 - Rising Star '26) · 1,536 Map Logs · 3,640 Entrants", fill=(203, 213, 225, 230), font=f_sub)

    # Top Featured Strip container
    draw_glass_card(s1, (16, 114, 708, 186), fill=(36, 10, 62, 175), outline=(56, 189, 248, 70))
    # Trajectory Chart card
    draw_glass_card(s1, (16, 194, 708, 422), fill=(26, 8, 48, 198), outline=(255, 255, 255, 34))
    # Bottom-left 3 leader cards
    draw_glass_card(s1, (16, 430, 238, 698), fill=(26, 8, 48, 198), outline=(255, 255, 255, 34))
    draw_glass_card(s1, (248, 430, 474, 698), fill=(26, 8, 48, 198), outline=(255, 255, 255, 34))
    draw_glass_card(s1, (484, 430, 708, 698), fill=(26, 8, 48, 198), outline=(255, 255, 255, 34))
    # Right Full-Height Standings Table card
    draw_glass_card(s1, (718, 56, 1264, 698), fill=(24, 7, 45, 204), outline=(255, 255, 255, 38))
    s1.convert("RGB").save(REPORT_RES / "screen1_overview.png", optimize=True)

    # ---------- SCREEN 2: LAN ARENA (3D Arena Left + Performance Right + Timeline Bottom) ----------
    s2 = grad_bg((6, 14, 30), (4, 9, 20), radial_accent=(14, 165, 233), accent_pos=(380, 260), accent_r=440)
    draw_shared_topbar(s2, "LAN Arena · Org Venue & Roster Spotlight")
    # Arena Hero Glass Card with 3D isometric arena rendered cleanly on left side
    draw_glass_card(s2, (16, 58, 760, 496), fill=(7, 17, 36, 230), outline=(56, 189, 248, 70), radius=14)
    arena_img = Image.open(ASSETS_DIR / "bgmi_arena_3d.jpg").convert("RGBA")
    # Place 3D stadium nicely on left 76% of the hero panel leaving right slot crisp for Star Player Cutout!
    arena_w, arena_h = 560, 315
    arena_resized = arena_img.resize((arena_w, arena_h), Image.Resampling.LANCZOS)
    mask_a = Image.new("L", (arena_w, arena_h), 0)
    ImageDraw.Draw(mask_a).rounded_rectangle([(0, 0), (arena_w - 1, arena_h - 1)], radius=12, fill=245)
    # Soft right-edge alpha feather so stadium blends smoothly toward the Star MVP slot
    for x_off in range(70):
        val = int(245 * (1 - x_off / 70))
        ImageDraw.Draw(mask_a).line([(arena_w - 70 + x_off, 0), (arena_w - 70 + x_off, arena_h)], fill=val)
    s2.paste(arena_resized, (24, 108), mask_a)
    # Right side cards (Hero KIE + Per-Match Comparison)
    draw_glass_card(s2, (772, 58, 1264, 186), fill=(11, 23, 46, 210), outline=(255, 255, 255, 34))
    draw_glass_card(s2, (772, 196, 1264, 496), fill=(11, 23, 46, 210), outline=(255, 255, 255, 34))
    # Bottom timeline strip
    draw_glass_card(s2, (16, 506, 1264, 698), fill=(10, 20, 42, 212), outline=(255, 255, 255, 34))
    s2.convert("RGB").save(REPORT_RES / "screen2_arena.png", optimize=True)

    # ---------- SCREEN 3: MAP COMBAT (Tactical Battlegrounds Map Full-Bleed + Frosted HUD) ----------
    tmap = Image.open(ASSETS_DIR / "bgmi_tactical_map.jpg").convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    # Darken slightly for crisp foreground readability while keeping emerald terrain crisp on right
    vignette = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vignette)
    for x in range(W):
        alpha = int(175 * max(0.28, 1.0 - (x / W) * 0.72))
        vd.line([(x, 0), (x, H)], fill=(6, 15, 11, alpha))
    tmap.alpha_composite(vignette)
    draw_shared_topbar(tmap, "Map Combat · Telemetry & Drop Sectors")
    # Left panels
    draw_glass_card(tmap, (16, 58, 560, 282), fill=(10, 22, 16, 210), outline=(163, 230, 53, 64))
    draw_glass_card(tmap, (16, 292, 286, 698), fill=(10, 22, 16, 210), outline=(163, 230, 53, 55))
    draw_glass_card(tmap, (296, 292, 560, 698), fill=(10, 22, 16, 210), outline=(163, 230, 53, 55))
    # Right KPI cluster strip
    draw_glass_card(tmap, (572, 58, 1264, 146), fill=(10, 22, 16, 208), outline=(163, 230, 53, 72))
    # Right interactive sector map frame
    draw_glass_card(tmap, (572, 156, 1264, 698), fill=(8, 18, 14, 95), outline=(163, 230, 53, 85))
    tmap.convert("RGB").save(REPORT_RES / "screen3_map.png", optimize=True)

    # ---------- SCREEN 4: PRIZE & AUDIT (Apple Wallet Deck HUD) ----------
    s4 = grad_bg((7, 15, 34), (4, 9, 22), radial_accent=(37, 99, 235), accent_pos=(260, 320), accent_r=430)
    draw_shared_topbar(s4, "Prize, Funnel & ETL Audit Wallet")
    draw_glass_card(s4, (16, 58, 492, 698), fill=(9, 19, 40, 195), outline=(56, 189, 248, 60))
    draw_glass_card(s4, (504, 58, 1264, 698), fill=(11, 23, 46, 212), outline=(255, 255, 255, 36))
    d4 = ImageDraw.Draw(s4)
    d4.text((32, 70), "Analytical Wallet Deck", fill=(248, 250, 252, 255), font=f_h1)
    d4.text((32, 95), "Select any stacked card to switch the right-hand audit ledger", fill=(148, 163, 184, 240), font=f_sub)
    s4.convert("RGB").save(REPORT_RES / "screen4_wallet.png", optimize=True)

    # ---------- SCREEN 5: SQUAD DUEL (3-Column Head-to-Head Matchup + Tactical Midfield Pitch) ----------
    s5 = grad_bg((6, 13, 28), (4, 8, 19), radial_accent=(225, 29, 72), accent_pos=(220, 340), accent_r=360)
    # Right side royal blue glow balance
    g5 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g5).ellipse([(1060 - 360, 340 - 360), (1060 + 360, 340 + 360)], fill=(37, 99, 235, 85))
    s5.alpha_composite(g5.filter(ImageFilter.GaussianBlur(110)))
    draw_shared_topbar(s5, "Squad Duel · 4v4 Drop Lineup & H2H")
    # Slicer header bar in center
    draw_glass_card(s5, (16, 56, 1264, 102), fill=(11, 21, 44, 195), outline=(255, 255, 255, 32))
    # Left Org A Column
    draw_glass_card(s5, (16, 110, 364, 698), fill=(14, 20, 42, 206), outline=(225, 29, 72, 95))
    # Center Top Green Tactical 4v4 Drop Pitch
    draw_glass_card(s5, (376, 110, 904, 418), fill=(16, 46, 30, 225), outline=(163, 230, 53, 80))
    dp = ImageDraw.Draw(s5)
    # Crisp tactical pitch line + center circle inside center top card
    dp.line([(640, 118), (640, 410)], fill=(255, 255, 255, 38), width=1)
    dp.ellipse([(598, 222), (682, 306)], outline=(255, 255, 255, 42), width=1)
    dp.text((488, 118), "ORG A DROP SQUAD", fill=(251, 113, 133, 235), font=f_cap, anchor="mt")
    dp.text((792, 118), "ORG B DROP SQUAD", fill=(96, 165, 250, 235), font=f_cap, anchor="mt")
    # Center Bottom H2H Comparison Card
    draw_glass_card(s5, (376, 428, 904, 698), fill=(11, 23, 46, 210), outline=(255, 255, 255, 36))
    # Right Org B Column
    draw_glass_card(s5, (916, 110, 1264, 698), fill=(14, 20, 42, 206), outline=(37, 99, 235, 105))
    s5.convert("RGB").save(REPORT_RES / "screen5_duel.png", optimize=True)

    print("Rendered all 5 Power BI HUD backgrounds in:", REPORT_RES)


if __name__ == "__main__":
    build_media_csvs()
    render_backgrounds()
