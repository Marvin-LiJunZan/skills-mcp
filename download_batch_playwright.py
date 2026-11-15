# -*- coding: utf-8 -*-
"""
Headful/Robust CNKI Direct Downloader using Playwright with GDUT Profile.
Downloads papers 1 to 6 by clicking the direct PDF/CAJ download buttons on CNKI abstract page.
"""

import os
import re
import json
import time
from playwright.sync_api import sync_playwright

DOWNLOAD_DIR = r"C:\JunzanLi_project\skills_mcp\downloads\cnki_papers"
REPORT_PATH = r"C:\JunzanLi_project\skills_mcp\downloads\batch_download_report.json"
PROFILE_DIR = os.path.expanduser('~/.cnki-mcp/profiles/gdut')

with open(REPORT_PATH, "r", encoding="utf-8") as f:
    papers = json.load(f)

def sanitize(name):
    return re.sub(r'[\\/*?:"<>|]', '', name).strip()

def run_download():
    print("=== Launching Playwright with GDUT Profile to download PDFs ===")
    with sync_playwright() as p:
        # Launch browser with user profile
        context = p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            headless=True,
            accept_downloads=True,
            downloads_path=DOWNLOAD_DIR
        )
        page = context.new_page()

        for idx, item in enumerate(papers, 1):
            title = item["title"]
            url = item["url"]
            print(f"\n[{idx}/{len(papers)}] Processing: {title}")
            
            target_name = sanitize(f"{title}_{item['journal']}_{item['year']}.pdf")
            final_path = os.path.join(DOWNLOAD_DIR, target_name)
            
            if os.path.exists(final_path) and os.path.getsize(final_path) > 20000:
                print(f"  Already downloaded: {final_path}")
                item["status"] = "Downloaded"
                item["file"] = final_path
                continue

            try:
                page.goto(url, timeout=40000, wait_until="domcontentloaded")
                page.wait_for_timeout(3000)
                
                # Try finding download button
                # On CNKI, typical buttons are #pdfDown, #cajDown, .btn-dlpdf, .btn-dlcaj, or text-based links
                btn = (
                    page.query_selector("#pdfDown") or 
                    page.query_selector("a.btn-dlpdf") or 
                    page.query_selector("a:has-text('PDF下载')") or
                    page.query_selector("a:has-text('整本下载')") or
                    page.query_selector("#cajDown") or
                    page.query_selector("a:has-text('分章下载')")
                )
                
                if not btn:
                    # Let's inspect what download buttons exist
                    all_as = page.query_selector_all("a")
                    for a in all_as:
                        t = a.inner_text().strip()
                        if "下载" in t:
                            btn = a
                            print(f"  Matched generic download link: {t}")
                            break
                            
                if btn:
                    print(f"  Clicking download element: {btn.inner_text().strip()}...")
                    with page.expect_download(timeout=60000) as download_info:
                        btn.click()
                    download = download_info.value
                    
                    # Check extension
                    suggested = download.suggested_filename
                    ext = os.path.splitext(suggested)[1] or ".pdf"
                    save_name = sanitize(f"{title}_{item['journal']}_{item['year']}{ext}")
                    save_path = os.path.join(DOWNLOAD_DIR, save_name)
                    
                    download.save_as(save_path)
                    print(f"  ✅ Download Success: {save_name} ({os.path.getsize(save_path)} bytes)")
                    item["status"] = "Downloaded"
                    item["file"] = save_path
                else:
                    print("  ⚠️ No download button visible on page.")
                    item["status"] = "No Download Button Found"
            except Exception as e:
                print(f"  ❌ Error downloading {title}: {e}")
                item["status"] = f"Error: {str(e)[:100]}"
                
            time.sleep(2)

        context.close()

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(papers, f, ensure_ascii=False, indent=2)
    print("\nAll downloads finished. Report updated.")

if __name__ == "__main__":
    run_download()
