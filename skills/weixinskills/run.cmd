@echo off
setlocal
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
set "PY=%LOCALAPPDATA%\WeixinSkills\venv\Scripts\python.exe"
if not exist "%PY%" (
    echo Run 01-install.cmd first. 1>&2
    exit /b 2
)
if /i "%~1"=="video-check" goto video_check
if /i "%~1"=="channels-check" goto channels_check
"%PY%" -X utf8 "%~dp0scripts\inbox.py" %*
exit /b %errorlevel%
:video_check
"%PY%" -X utf8 "%~dp0scripts\verify_video.py"
exit /b %errorlevel%

:channels_check
"%PY%" -X utf8 "%~dp0scripts\verify_video.py" --channels
exit /b %errorlevel%
