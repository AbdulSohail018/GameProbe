"""Record the real local Streamlit app, with imported real-game evidence."""
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path("ui-media").resolve()
root.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    ctx=browser.new_context(viewport={"width":1280,"height":800},record_video_dir=str(root),record_video_size={"width":1280,"height":800})
    page=ctx.new_page()
    page.goto("http://127.0.0.1:8501",wait_until="domcontentloaded")
    page.get_by_text("GameProbe / QA Control Center",exact=True).wait_for(timeout=60000)
    page.get_by_role("tab",name="Run history",exact=True).wait_for(timeout=30000)
    page.get_by_text("Private LAN AI race",exact=True).first.wait_for(state="attached",timeout=30000)
    assert page.get_by_test_id("stException").count()==0
    page.wait_for_timeout(1800)
    page.screenshot(path=str(root/"dashboard.png"))
    for tab in ["Execute tests","Performance lab","Evidence gallery","Test plans","Run history"]:
        page.get_by_role("tab",name=tab,exact=True).click()
        page.wait_for_timeout(2200)
    path=page.video.path()
    ctx.close()
    browser.close()
    path.rename(root/"dashboard.webm")
