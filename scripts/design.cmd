@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0design.ps1" %*
exit /b %ERRORLEVEL%
