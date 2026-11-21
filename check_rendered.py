import os
import json
from playwright.sync_api import sync_playwright

storage_state_path = os.path.expanduser('~/.cnki-mcp/profiles/gdut/storage_state.json')
url = 'https://kns.cnki.net/kcms2/article/abstract?v=gURMMg4C654OryyA75TTon44jgZjsIYvPAWnkkzJSbBDW1-zYuA7ZXDGNpOkUyQO4T4JJTaJPpz50IvoTKP-GjoYtg8cVD_CAVtm71cq8coBRsqT8riptW_n1vKS0Y_HqfN2IyI78fHbPnsermbPmxURNjTSt1p5yycaTyKqHiLwmhlGELIUhA=='

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(storage_state=storage_state_path)
    page = context.new_page()
    page.goto(url, wait_until='networkidle', timeout=60000)
    print("Page Title:", page.title())
    print("Page URL:", page.url)

    links = page.query_selector_all('a')
    print("Total links on page:", len(links))
    found = False
    for a in links:
        text = a.inner_text().strip()
        if "下载" in text or "pdf" in text.lower():
            print("Found download link:", text, "href:", a.get_attribute('href'), "id:", a.get_attribute('id'))
            found = True
    if not found:
        print("No download link found. Current content length:", len(page.content()))
        page.screenshot(path=r'C:\JunzanLi_project\skills_mcp\downloads\debug_page_rendered.png')
    browser.close()
