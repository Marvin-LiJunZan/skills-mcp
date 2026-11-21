import subprocess
exe=r'C:\JunzanLi_project\skills_mcp\python\envs\ccc-docling\Scripts\cnki-mcp.exe';args=[exe,'tool','search','隧道 掌子面 图像识别 围岩分级','--profile','gdut','--output','json','--limit','1','--year-from','2021','--year-to','2026'];r=subprocess.run(args,capture_output=True,timeout=80)
print('HEX',r.stdout[:300].hex());print('RAW',repr(r.stdout[:300]));print('ERRHEX',r.stderr[:100].hex())
