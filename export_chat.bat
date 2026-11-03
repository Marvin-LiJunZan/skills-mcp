@echo off
chcp 65001 >nul 2>&1
echo ============================================================
echo   🚀 [AI Project Chat Exporter] 正在为当前项目导出对话记录...
echo   📁 项目路径: %~dp0
echo ============================================================

set "PYTHON_EXE=C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe"
if not exist "%PYTHON_EXE%" (
    where python >nul 2>&1
    if not errorlevel 1 (
        set "PYTHON_EXE=python"
    ) else (
        echo [ERROR] 未找到 Python 环境，请检查 Miniconda 安装！
        pause
        exit /b 1
    )
)

"%PYTHON_EXE%" "C:\JunzanLi_project\skills_mcp\tools\export_project_chat.py" --project "%~dp0" %*
if %errorlevel% neq 0 (
    echo [ERROR] 导出失败，退出代码: %errorlevel%
    pause
    exit /b %errorlevel%
)
echo.
echo 🎉 归档更新已全部就绪！
pause
