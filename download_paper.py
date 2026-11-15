import os
import json
import time
from playwright.sync_api import sync_playwright

profile_dir = os.path.expanduser('~/.cnki-mcp/profiles/gdut')
url = 'https://kns.cnki.net/kcms2/article/abstract?v=gURMMg4C655Gyh6w2yh3tucmHSGTsF9MoljTNntdfa19ey9_C1zC6b48XdL5CR8_DT2ub5ikcDZJi7ONSuzjbBKPLFNHehT75b64T63bZv9DFfjzEBqVlcygKyhnnwHSdKQRBcAOmvbK3CcrGlo0Rp8vTMvEgFCdH5JfycgLn3V8Tr3AAATScw=='
download_dir = r'C:\JunzanLi_project\skills_mcp\downloads'
os.makedirs(download_dir, exist_ok=True)

with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(
        user_data_dir=profile_dir,
        headless=True,
        accept_downloads=True,
        downloads_path=download_dir
    )
    page = context.new_page()
    print('Navigating to article page...')
    page.goto(url, timeout=60000)
    page.wait_for_timeout(3000)
    print('Title:', page.title())

    # Look for PDF download button
    pdf_selector = '#pdfDown'
    page.wait_for_selector(pdf_selector, timeout=15000)
    print('Found PDF download button!')

    with page.expect_download(timeout=60000) as download_info:
        page.click(pdf_selector)
        print('Clicked PDF download...')
    
    download = download_info.value
    filename = download.suggested_filename
    target_path = os.path.join(download_dir, filename)
    download.save_as(target_path)
    print('SUCCESSFULLY_DOWNLOADED:', target_path)
    context.close()
