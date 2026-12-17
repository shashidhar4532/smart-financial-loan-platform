@echo off
setlocal
title Smart Loans - Start All Servers
echo Starting Smart Loans: Python, Express API and Expo...
echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Start-Demo.ps1" -Expo
set "startupResult=%ERRORLEVEL%"
echo.
if not "%startupResult%"=="0" (
  echo Startup failed. Read the error above.
  echo Logs are in: %~dp0mobile\.expo\run-logs
) else (
  echo All servers are ready. You can close this window; servers run in the background.
)
if /I not "%~1"=="--no-pause" pause+
exit /b %startupResult%
