@echo off
chcp 65001 >nul
title Kalkan bot
cd /d "%~dp0"
if not exist package.json (
  echo First unpack the ZIP: right click, Extract All. Then open START.bat again.
  pause
  exit /b 1
)
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js is not installed. The download page will open now.
  echo Install it, then open START.bat again.
  start https://nodejs.org
  pause
  exit /b 1
)
if not exist node_modules\tsx (
  echo First start: installing, 1-2 minutes...
  call npm install --no-audit --no-fund
  if errorlevel 1 (
    echo Install failed. Check the internet and open START.bat again.
    pause
    exit /b 1
  )
)
node --disable-warning=ExperimentalWarning --import tsx src/cli/launch.ts
pause
