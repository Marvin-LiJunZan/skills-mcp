@echo off
setlocal
if "%~1"=="" goto PICK
"%~dp0..\..\python\miniconda3\python.exe" "%~dp0convert.py" %*
exit /b %errorlevel%
:PICK
"%~dp0..\..\python\miniconda3\python.exe" "%~dp0convert.py" --choose
exit /b %errorlevel%
