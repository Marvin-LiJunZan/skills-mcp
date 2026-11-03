@echo off
chcp 65001 >nul
title Junzan Scholar Studio (全功能科研版 VS Code 启动器)
echo ============================================================================
echo   🎓 正在启动 Junzan Scholar Studio (8317 网关 + 文献分区 + PDF2zh + Office)
echo ============================================================================
set "ROOT=%~dp0"
set "PYTHON_EXE=%ROOT%python\miniconda3\python.exe"

if "%~1"=="" (
    set "TARGET_WS=%ROOT%"
) else (
    set "TARGET_WS=%~1"
)

"%PYTHON_EXE%" "%ROOT%tools\vscode-scholar-studio\install_and_launch.py" --launch --workspace "%TARGET_WS%"
