from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PROFILE = Path(r"C:\Users\Admin\AppData\Local\Temp\opencode\flow-browser-profile")
SHOT = ROOT / "out" / "flow_authed_probe.png"

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
    ctx = browser.contexts[0]
    pages = ctx.pages
    print("EXISTING_PAGES", len(pages))
    cookies = []
    if pages:
        session = ctx.new_cdp_session(pages[0])
        try:
            cookies = session.send("Network.getAllCookies").get("cookies", [])
        finally:
            session.detach()
    google = [c for c in cookies if "google" in c.get("domain", "").lower() or "youtube" in c.get("domain", "").lower()]
    print("COOKIES_TOTAL", len(cookies), "GOOGLE", len(google))
    browser.close()

    PROFILE.mkdir(parents=True, exist_ok=True)
    isolated = p.chromium.launch_persistent_context(
        user_data_dir=str(PROFILE), headless=True, viewport={"width": 1440, "height": 900}
    )
    if google:
        clean = []
        for c in google:
            item = {
                "name": c["name"], "value": c["value"], "domain": c["domain"],
                "path": c.get("path", "/"), "expires": c.get("expires", -1),
                "httpOnly": c.get("httpOnly", False), "secure": c.get("secure", True),
                "sameSite": {"Strict": "Strict", "Lax": "Lax", "None": "None"}.get(c.get("sameSite", "Lax"), "Lax"),
            }
            clean.append(item)
        try:
            isolated.add_cookies(clean)
            print("COOKIES_ADDED", len(clean))
        except Exception as e:
            print("COOKIE_ADD_ERROR", type(e).__name__, str(e)[:200])
    page = isolated.pages[0] if isolated.pages else isolated.new_page()
    page.goto("https://flow.google.com/", wait_until="domcontentloaded", timeout=90000)
    page.wait_for_timeout(6000)
    print("TITLE", page.title())
    print("URL", page.url)
    txt = " ".join(page.locator("body").inner_text().split())[:1200]
    print("TEXT", txt.encode("ascii", "replace").decode())
    page.screenshot(path=str(SHOT))
    isolated.close()
