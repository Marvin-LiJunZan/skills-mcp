@echo off
setlocal
cd /d C:/JunzanLi_project/skills_mcp
python/envs/ccc-docling/Scripts/python.exe research_intelligence/scripts/daily_pipeline.py --lookback-days 7 --max-per-query 10 --max-downloads 5
endlocal
