import os
import json
import time
from cnki_mcp.core.runtime import Runtime
from cnki_mcp.core.tools import professional_search

PAPERS = [
    ("超高强水泥基灌浆材料力学性能尺寸效应", "SU='超高强水泥基灌浆材料力学性能尺寸效应'"),
    ("风电基础用灌浆材料标准制定及技术指标解析", "SU='风电基础用灌浆材料' and TI='标准制定及技术指标解析'"),
    ("基于超声成像的海上风电基础灌浆连接内部缺陷检测方法", "TI='基于超声成像的海上风电基础灌浆连接内部缺陷检测方法'"),
    ("多壁碳纳米管与PVA纤维对海上风电灌浆料性能影响研究", "TI='多壁碳纳米管与PVA纤维对海上风电灌浆料性能影响研究'"),
    ("超高性能海上风电灌浆料试验研究", "TI='超高性能海上风电灌浆料试验研究'"),
    ("PVA纤维-改性剂协同作用下橡胶混凝土增强机理分析及应用", "TI='PVA纤维-改性剂协同作用下橡胶混凝土增强机理分析及应用'")
]

DOWNLOAD_DIR = r"C:\JunzanLi_project\skills_mcp\downloads\cnki_papers"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

print("Starting native Runtime batch download...")

with Runtime(profile='gdut') as rt:
    page = rt.get_page()
    for idx, (title, expr) in enumerate(PAPERS, 1):
        print(f"\n[{idx}/6] Searching expression: {expr}")
        try:
            page.goto('https://kns.cnki.net/kns8s/AdvSearch?type=expert', wait_until='domcontentloaded', timeout=40000)
            page.wait_for_timeout(2000)
            professional_search._submit(page, expr)
            page.wait_for_timeout(3000)
            
            rows = page.query_selector_all('.result-table-list tbody tr')
            print(f"  Result rows: {len(rows)}")
            if not rows:
                print("  No rows found.")
                continue
                
            first_row = rows[0]
            row_title = first_row.query_selector('.name a').inner_text().strip()
            print(f"  Hit title: {row_title}")
            
            # Find download button in row
            dl_btn = first_row.query_selector('.downloadlink') or first_row.query_selector('.operat a.downloadlink') or first_row.query_selector('.operat a')
            if dl_btn:
                print(f"  Clicking download element: href={dl_btn.get_attribute('href')}...")
                with page.expect_download(timeout=60000) as download_info:
                    dl_btn.click()
                dl = download_info.value
                filename = dl.suggested_filename
                save_path = os.path.join(DOWNLOAD_DIR, f"{idx}_{filename}")
                dl.save_as(save_path)
                print(f"  ✅ SUCCESS: Downloaded -> {save_path} ({os.path.getsize(save_path)} bytes)")
            else:
                print("  No download link found in row.")
        except Exception as e:
            print(f"  Error downloading {title}: {e}")
        time.sleep(2)

print("\nRuntime batch download process finished.")
