@echo off
chcp 65001 >nul
title Vivid 科研绘图与架构图工作台 (含 CCC 顶刊专区)
cd /d "%~dp0"

echo ===================================================================
echo   🎨 正在启动 Vivid 科研绘图与架构图工作台...
echo ===================================================================
echo.
echo   工作台功能:
echo   - 198 套顶刊 SVG 架构图 (含 CCC 技术路线图与本构机理架构)
echo   - 153 套学术数据图模板 (含 SHAP 交互网络、小倍数柱状图等)
echo   - 原生可改字、可拆解 PowerPoint (.pptx) 导出
echo.
echo   服务地址: http://127.0.0.1:8766/architecture.html
echo ===================================================================

"%~dp0python\envs\ccc-docling\Scripts\python.exe" -X utf8 "%~dp0skills\vivid-illustration-skill\workbench\scripts\manage.py" serve --open

pause
