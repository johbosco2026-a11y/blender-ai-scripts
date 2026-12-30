import os
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PROFILE = Path(r"C:\Users\Admin\AppData\Local\Temp\opencode\flow-browser-profile")
PROFILE.mkdir(parents=True, exist_ok=True)
SHOT = ROOT / "out" / "flow_probe.png"

with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(
        user_data_dir=str(PROFILE),
        headless=True,
        viewport={"width": 1440, "height": 900},
    )
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("https://flow.google.com/", wait_until="domcontentloaded", timeout=90000)
    page.wait_for_timeout(5000)
    print("TITLE", page.title())
    print("URL", page.url)
    print("TEXT", " ".join(page.locator("body").inner_text().split())[:1200])
    print("BUTTONS", " | ".join(page.locator("button").all_inner_texts()[:20]))
    page.screenshot(path=str(SHOT))
    ctx.close()
