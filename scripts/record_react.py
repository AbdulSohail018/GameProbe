"""Record real React portfolio UI navigation using browser video capture."""
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path('react-media').resolve()
root.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    context=browser.new_context(viewport={'width':1440,'height':900},record_video_dir=str(root),
                                record_video_size={'width':1440,'height':900})
    page=context.new_page()
    page.goto('http://127.0.0.1:4173/',wait_until='networkidle')
    page.get_by_role('heading',name='Overview').wait_for()
    page.get_by_text('OpenArena server smoke',exact=True).wait_for()
    page.screenshot(path=str(root/'overview.png'))
    page.wait_for_timeout(1800)
    for section in ['Execution','Performance','Coverage','Evidence','Overview']:
        page.get_by_role('button',name=section,exact=True).click()
        page.get_by_role('heading',name=section,exact=True).wait_for()
        if section=='Execution':
            assert page.get_by_role('button',name='Queue test').is_disabled()
        page.wait_for_timeout(2200)
    path=page.video.path()
    context.close()
    browser.close()
    path.rename(root/'dashboard.webm')
