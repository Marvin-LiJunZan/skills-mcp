@echo off
chcp 65001 >nul
cd /d "%~dp0\..\.."
echo Zotero 全库解析：恢复已建立的队列，输入 Ctrl+C 可停止。
"python\envs\researchos-mineru\Scripts\python.exe" "tools\mineru\zotero_batch.py" resume
pause
