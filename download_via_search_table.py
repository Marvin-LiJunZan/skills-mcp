import os
import json
import time
from playwright.sync_api import sync_playwright
from cnki_mcp.core.tools.basic_search import build_search_url

PAPERS = [
    "PVA 纤维-改性剂协同作用下橡胶混凝土增强机理分析及应用",
    "超高性能海上风电灌浆料试验研究",
    "多壁碳纳米管与PVA纤维对海上风电灌浆料性能影响研究",
    "基于超声成像的海上风电基础灌浆连接内部缺陷检测方法",
    "《风电基础用灌浆材料》标准制定及技术指标解析",
    "超高强水泥基灌浆材料力学性能尺寸效应"
]

DOWNLOAD_DIR = r"C:\JunzanLi_project\skills_mcp\downloads\cnki_papers"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)
storage_state_path = os.path.expanduser('~/.cnki-mcp/profiles/gdut/storage_state.json')

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        storage_state=storage_state_path,
        accept_downloads=True
    )
    
    for idx, paper_name in enumerate(PAPERS, 1):
        clean_kw = paper_name.replace("《", "").replace("》", "").strip()
        search_url = build_search_url(clean_kw)
        print(f"\n[{idx}/6] Searching: {clean_kw}")
        
        page = context.new_page()
        try:
            page.goto(search_url, wait_until="domcontentloaded", timeout=40000)
            page.wait_for_selector(".result-table-list", timeout=15000)
            
            rows = page.query_selector_all(".result-table-list tbody tr")
            if not rows:
                print("  No rows found.")
                page.close()
                continue
                
            first_row = rows[0]
            title_el = first_row.query_selector(".name a")
            title_text = title_el.inner_text().strip() if title_el else ""
            print(f"  Row Title: {title_text}")
            
            # Look for download link in row: .operat a.downloadlink or a[class*='download'] or .icon-download
            dl_link = first_row.query_selector(".operat a.downloadlink") or first_row.query_selector(".operat a")
            if dl_link:
                print(f"  Found row download action, href: {dl_link.get_attribute('href')}")
                with page.expect_download(timeout=60000) as download_info:
                    dl_link.click()
                dl = download_info.value
                filename = dl.suggested_filename
                out_file = os.path.join(DOWNLOAD_DIR, f"{idx}_{clean_kw[:25]}_{filename}")
                dl.save_as(out_file)
                print(f"  ✅ SUCCESS: Downloaded -> {out_file} ({os.path.getsize(out_file)} bytes)")
            else:
                print("  No download link in operation column.")
        except Exception as e:
            print(f"  Error on {clean_kw}: {e}")
        finally:
            page.close()
            time.sleep(2)
            
    browser.close()
print("\nAll batch downloads via result table completed!")
