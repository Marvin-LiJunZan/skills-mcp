@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PY=%~dp0..\python\envs\ccc-docling\Scripts\python.exe"
if not exist "%PY%" (
  echo Python environment not found: %PY%
  pause
  exit /b 1
)
"%PY%" -X utf8 "%~dp0start_workspace.py"
if errorlevel 1 pause
