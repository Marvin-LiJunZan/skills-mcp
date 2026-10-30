@echo off
chcp 65001 >nul 2>&1
cd /d "%~dp0scripts"

set PYTHON_EXE=
if exist "C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe" (
    set "PYTHON_EXE=C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe"
) else (
    where python >nul 2>&1
    if not errorlevel 1 (
        set "PYTHON_EXE=python"
    ) else (
        where py >nul 2>&1
        if not errorlevel 1 set "PYTHON_EXE=py -3"
    )
)

if "%PYTHON_EXE%"=="" (
    echo [ERROR] No working Python executable found.
    exit /b 1
)

"%PYTHON_EXE%" export_ai_conversations.py %*
if %errorlevel% neq 0 (
    echo [ERROR] Export script failed with exit code %errorlevel%
    exit /b %errorlevel%
)
