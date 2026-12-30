from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PROFILE = Path(r"C:\Users\Admin\AppData\Local\Temp\opencode\flow-browser-profile")
SHOT = ROOT / "out" / "flow_app_probe.png"

with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(
        user_data_dir=str(PROFILE), headless=True, viewport={"width": 1440, "height": 900}
    )
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("https://flow.google.com/", wait_until="domcontentloaded", timeout=90000)
    page.wait_for_timeout(3000)
    for label in ("Agree", "No thanks"):
        btn = page.get_by_role("button", name=label, exact=True)
        if btn.count():
            btn.first.click()
            page.wait_for_timeout(1000)
            break
    cta = page.get_by_role("button", name="Create with Google Flow")
    if not cta.count():
        cta = page.get_by_role("link", name="Create with Google Flow")
    print("CTA_COUNT", cta.count())
    if cta.count():
        cta.first.click()
        page.wait_for_load_state("domcontentloaded", timeout=90000)
        page.wait_for_timeout(6000)
    print("TITLE", page.title())
    print("URL", page.url)
    print("TEXT", " ".join(page.locator("body").inner_text().split())[:1600])
    print("INPUTS", page.locator("input").count())
    page.screenshot(path=str(SHOT))
    ctx.close()
