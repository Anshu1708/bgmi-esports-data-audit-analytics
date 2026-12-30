import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
BASE_DIR = Path(__file__).resolve().parent.parent
DASHBOARD_PATH = BASE_DIR / "outputs" / "dashboard.html"
OUT_DIR = BASE_DIR / "outputs" / "screenshots" / "_qa_tmp"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def audit_dom(page, label: str):
    page.wait_for_timeout(350)
    imgs = page.evaluate(
        """() => {
            const list = Array.from(document.querySelectorAll('img'));
            const visible = list.filter(i => i.offsetParent !== null || getComputedStyle(i).display !== 'none');
            const broken = list.filter(i => !i.complete || i.naturalWidth === 0).map(i => ({
                src: i.getAttribute('src'),
                alt: i.getAttribute('alt')
            }));
            return {
                totalImgs: list.length,
                visibleImgs: visible.length,
                brokenCount: broken.length,
                broken,
                scrollW: document.documentElement.scrollWidth,
                innerW: window.innerWidth,
                scrollH: document.documentElement.scrollHeight,
                innerH: window.innerHeight
            };
        }"""
    )
    print(f"[{label}] imgs={imgs['totalImgs']} (visible={imgs['visibleImgs']}), broken={imgs['brokenCount']}, "
          f"viewport={imgs['innerW']}x{imgs['innerH']}, scroll={imgs['scrollW']}x{imgs['scrollH']}")
    if imgs["broken"]:
        print(f"  BROKEN IMGS: {imgs['broken']}")
    return imgs


def main():
    console_errors = []
    page_errors = []
    report = {}

    with sync_playwright() as p:
        launch_kw = {"headless": True, "args": ["--allow-file-access-from-files"]}
        if os.path.exists(CHROME_PATH):
            launch_kw["executable_path"] = CHROME_PATH
        browser = p.chromium.launch(**launch_kw)
        context = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5)
        page = context.new_page()
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        url = DASHBOARD_PATH.as_uri()
        page.goto(url, wait_until="load")
        page.wait_for_timeout(500)

        # 1. Overview (default ALL, TM01)
        report["overview"] = audit_dom(page, "overview_all")
        page.screenshot(path=str(OUT_DIR / "01_overview.png"))

        # Test Overview tournament filter
        page.select_option("#ovTourneySelect", "TRN01")
        page.wait_for_timeout(200)
        report["overview_trn01"] = audit_dom(page, "overview_trn01")
        page.select_option("#ovTourneySelect", "ALL")

        # 2. LAN Arena (Team SouL)
        page.click('[data-screen="arena"]')
        page.wait_for_timeout(400)
        report["arena_soul"] = audit_dom(page, "arena_soul")
        arena_geom = page.evaluate(
            """() => {
                const pick = sel => {
                    const el = document.querySelector(sel);
                    if (!el) return null;
                    const r = el.getBoundingClientRect();
                    return {left: Math.round(r.left), top: Math.round(r.top), right: Math.round(r.right), bottom: Math.round(r.bottom), w: Math.round(r.width), h: Math.round(r.height)};
                };
                return {
                    cutout: pick('.arena-star-cutout'),
                    hotspots: Array.from(document.querySelectorAll('.arena-hotspot')).map(h => {
                        const r = h.getBoundingClientRect();
                        return {text: h.innerText.replace(/\\n/g, ' '), left: Math.round(r.left), top: Math.round(r.top), right: Math.round(r.right), bottom: Math.round(r.bottom)};
                    }),
                    squad: pick('.arena-squad-strip'),
                    stage: pick('#screen-arena')
                };
            }"""
        )
        print("[arena_geom]", json.dumps(arena_geom))
        page.screenshot(path=str(OUT_DIR / "02_arena_soul.png"))

        # Switch org to Orangutan (TM04 - light badge test!)
        page.click('.org-pill[data-team="TM04"]')
        page.wait_for_timeout(400)
        report["arena_orangutan"] = audit_dom(page, "arena_orangutan")
        page.screenshot(path=str(OUT_DIR / "02b_arena_orangutan.png"))

        # Switch org to K9 Esports (TM03) via top dropdown & test Phoenix (TM16) + GodLike (TM02) studio arch cards
        page.select_option("#allOrgsDropdown", "TM16")
        page.wait_for_timeout(350)
        report["arena_phoenix"] = audit_dom(page, "arena_phoenix")
        page.screenshot(path=str(OUT_DIR / "02c_arena_phoenix.png"))
        page.click('.org-pill[data-team="TM02"]')
        page.wait_for_timeout(350)
        report["arena_godlike"] = audit_dom(page, "arena_godlike")
        page.screenshot(path=str(OUT_DIR / "02d_arena_godlike.png"))
        page.click('.org-pill[data-team="TM03"]')
        page.wait_for_timeout(350)
        report["arena_k9"] = audit_dom(page, "arena_k9")

        # 3. Map Combat
        page.click('[data-screen="map"]')
        page.wait_for_timeout(400)
        report["map_default"] = audit_dom(page, "map_default")
        page.screenshot(path=str(OUT_DIR / "03_map_combat.png"))

        # Test scrubber & drop click & play button
        page.locator("#mapScrubber").fill("4")
        page.locator("#mapScrubber").dispatch_event("input")
        page.wait_for_timeout(200)
        page.locator(".drop-node").nth(1).click()
        page.wait_for_timeout(200)
        report["map_step4"] = audit_dom(page, "map_step4")

        # 4. Prize & Audit (Wallet)
        page.click('[data-screen="wallet"]')
        page.wait_for_timeout(400)
        report["wallet_0"] = audit_dom(page, "wallet_0")
        wallet_geom_0 = page.evaluate(
            """() => {
                const ws = document.querySelector('.wallet-stack')?.getBoundingClientRect();
                const cards = Array.from(document.querySelectorAll('.w-card')).map(c => {
                    const r = c.getBoundingClientRect();
                    return {top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height), z: getComputedStyle(c).zIndex};
                });
                return {stack: ws ? {top: Math.round(ws.top), bottom: Math.round(ws.bottom), h: Math.round(ws.height)} : null, cards};
            }"""
        )
        print("[wallet_geom_0]", json.dumps(wallet_geom_0))
        page.screenshot(path=str(OUT_DIR / "04_wallet_card0.png"))

        page.locator('[data-wcard="2"]').click(position={"x": 120, "y": 22})
        page.wait_for_timeout(400)
        page.screenshot(path=str(OUT_DIR / "04b_wallet_card2.png"))

        page.locator('[data-wcard="4"]').click(position={"x": 120, "y": 22})
        page.wait_for_timeout(400)
        wallet_geom_4 = page.evaluate(
            """() => {
                const ws = document.querySelector('.wallet-stack')?.getBoundingClientRect();
                const cards = Array.from(document.querySelectorAll('.w-card')).map(c => {
                    const r = c.getBoundingClientRect();
                    return {top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height), z: getComputedStyle(c).zIndex};
                });
                return {stack: ws ? {top: Math.round(ws.top), bottom: Math.round(ws.bottom), h: Math.round(ws.height)} : null, cards};
            }"""
        )
        print("[wallet_geom_4]", json.dumps(wallet_geom_4))
        page.screenshot(path=str(OUT_DIR / "04c_wallet_card4.png"))

        # 5. Squad Duel
        page.click('[data-screen="duel"]')
        page.wait_for_timeout(400)
        page.select_option("#duelSelectA", "TM02")
        page.select_option("#duelSelectB", "TM03")
        page.wait_for_timeout(400)
        report["duel_godlike_k9"] = audit_dom(page, "duel_godlike_k9")
        page.screenshot(path=str(OUT_DIR / "05_duel_godlike_k9.png"))

        browser.close()

    print("CONSOLE_ERRORS:", console_errors)
    print("PAGE_ERRORS:", page_errors)
    (OUT_DIR / "qa_report.json").write_text(json.dumps({
        "console_errors": console_errors,
        "page_errors": page_errors,
        "screens": report,
    }, indent=2))


if __name__ == "__main__":
    main()
