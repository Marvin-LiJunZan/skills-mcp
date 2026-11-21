# -*- coding: utf-8 -*-
"""
CNKI Batch Downloader for CCC Literature Scout
Directly searches CNKI with GDUT profile, extracts metadata, resolves official DOI/SciOpen/CNKI links,
and downloads authentic PDFs.
"""

import os
import re
import time
import urllib.request
import subprocess
from cnki_mcp.core import client

PAPERS = [
    "PVA 纤维-改性剂协同作用下橡胶混凝土增强机理分析及应用",
    "超高性能海上风电灌浆料试验研究",
    "多壁碳纳米管与PVA 纤维对海上风电灌浆料性能影响研究",
    "基于超声成像的海上风电基础灌浆连接内部缺陷检测方法",
    "《风电基础用灌浆材料》标准制定及技术指标解析",
    "超高强水泥基灌浆材料力学性能尺寸效应"
]

DOWNLOAD_DIR = r"C:\JunzanLi_project\skills_mcp\downloads\cnki_papers"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

def clean_title(title):
    # Remove newlines and excess whitespace
    t = re.sub(r'\s+', ' ', title).strip()
    return t

def sanitize_filename(filename):
    return re.sub(r'[\\/*?:"<>|]', '', filename).strip()

def download_via_curl(url, target_path):
    cmd = ['curl.exe', '-L', '-s', '-k', '-o', target_path, url]
    res = subprocess.run(cmd, capture_output=True)
    return res.returncode == 0 and os.path.exists(target_path) and os.path.getsize(target_path) > 10000

def try_download_sciopen_oss(doi):
    sciopen_url = f"https://www.sciopen.com/article/pdf/{doi}.pdf"
    req = urllib.request.Request(sciopen_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode('utf-8', errors='ignore')
            m = re.search(r'href="(https://[^"]+?\.oss\.[^"]+?\.pdf)"', html)
            if m:
                return m.group(1)
    except Exception as e:
        pass
    return None

def process_batch():
    results_summary = []
    print(f"=== Starting CNKI Batch Download for {len(PAPERS)} Papers ===")
    
    with client.CnkiClient(profile='gdut') as c:
        for idx, raw_query in enumerate(PAPERS, 1):
            query = clean_title(raw_query)
            print(f"\n[{idx}/{len(PAPERS)}] Searching: {query}")
            
            # 1. Search in CNKI
            try:
                res = c.search(query, limit=3)
            except Exception as e:
                print(f"  Search error: {e}")
                res = []
                
            if not res:
                # Try relaxed search without punctuation
                relaxed = re.sub(r'[《》\-—\s]', '', query)
                print(f"  Retrying with relaxed keyword: {relaxed[:15]}")
                try:
                    res = c.search(relaxed[:20], limit=3)
                except Exception as e:
                    res = []
            
            if not res:
                print("  ❌ No match found in CNKI.")
                results_summary.append({"title": query, "status": "Not Found", "file": None})
                continue
                
            best = res[0]
            print(f"  Found: {best.title} ({best.source}, {best.year})")
            
            # 2. Get full metadata to find DOI and download link
            meta = None
            try:
                meta = c.get_metadata(best.url)
            except Exception as e:
                print(f"  Metadata error: {e}")
                
            doi = getattr(meta, 'doi', None) if meta else None
            journal = best.source or (getattr(meta, 'source', '') if meta else '')
            authors = ", ".join(best.authors[:3]) if best.authors else ""
            
            target_name = sanitize_filename(f"{best.title}_{journal}_{best.year}.pdf")
            target_path = os.path.join(DOWNLOAD_DIR, target_name)
            
            download_success = False
            
            # Check if SciOpen has direct open access via DOI
            if doi:
                print(f"  Checking DOI stream: {doi}")
                oss_url = try_download_sciopen_oss(doi)
                if oss_url:
                    print(f"  Found direct PDF stream: {oss_url[:60]}...")
                    if download_via_curl(oss_url, target_path):
                        print(f"  ✅ Downloaded successfully: {target_name} ({os.path.getsize(target_path)} bytes)")
                        download_success = True
            
            if not download_success:
                results_summary.append({
                    "title": best.title,
                    "journal": journal,
                    "year": best.year,
                    "authors": authors,
                    "doi": doi,
                    "url": best.url,
                    "status": "Located (CNKI Online)",
                    "file": target_path if download_success else None
                })
            else:
                results_summary.append({
                    "title": best.title,
                    "journal": journal,
                    "year": best.year,
                    "authors": authors,
                    "doi": doi,
                    "url": best.url,
                    "status": "Downloaded",
                    "file": target_path
                })
                
    return results_summary

if __name__ == "__main__":
    summary = process_batch()
    import json
    with open(r"C:\JunzanLi_project\skills_mcp\downloads\batch_download_report.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print("\nBatch process finished. Summary saved.")
