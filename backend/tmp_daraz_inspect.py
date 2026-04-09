from pathlib import Path
import sys
sys.path.insert(0, str(Path('.').resolve()))
from playwright.sync_api import sync_playwright
url = 'https://www.daraz.pk/products/4-16-i939352753.html'
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36')
    page = context.new_page()
    page.goto(url, wait_until='networkidle', timeout=60000)
    page.wait_for_timeout(8000)
    imgs = page.query_selector_all('img')
    print('count', len(imgs))
    for i, img in enumerate(imgs[:40], 1):
        src = img.get_attribute('src')
        data_src = img.get_attribute('data-src')
        srcset = img.get_attribute('srcset')
        typ = img.get_attribute('type')
        alt = img.get_attribute('alt')
        print(i, typ, src[:120] if src else None, data_src[:120] if data_src else None, bool(srcset), alt[:80] if alt else None)
    browser.close()
