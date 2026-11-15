@echo off
chcp 65001 >nul
title Junzan Project Hub - 统一服务与工具控制台
cd /d "%~dp0"

echo ===================================================================
echo   🚀 正在启动 Junzan Project Hub 控制中心...
echo ===================================================================
echo.
echo   控制台地址: http://127.0.0.1:8999
echo   支持功能: 服务一键启停、状态探活、实时日志查看、目录一键打开
echo.
echo ===================================================================

"%~dp0python\miniconda3\python.exe" "%~dp0hub\hub_backend.py" 8999

pause
