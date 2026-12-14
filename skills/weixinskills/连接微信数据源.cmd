@echo off
setlocal
call "%~dp0run.cmd" connect
set "result=%errorlevel%"
pause
exit /b %result%
