@echo off
title 🤖 Polyglot Bot - Full System
color 0A

echo ========================================
echo     🤖 POLYGLOT BOT FULL SYSTEM
echo ========================================
echo.

cd /d "C:\Users\ChrisKi\translator-bot"

echo [INFO] Starting Discord Bot...
start "Discord Bot" /MIN cmd /c "run.bat"

echo [INFO] Starting Web Dashboard...
start "Web Dashboard" /MIN cmd /c "run_website.bat"

echo ========================================
echo ✅ Bot and Dashboard are starting!
echo.
echo 📊 Dashboard: http://localhost:5000
echo.
echo 💡 Close the windows to stop the services.
echo ========================================
pause