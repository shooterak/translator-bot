@echo off
title 🌐 Polyglot Bot - Web Dashboard
color 0A

echo ========================================
echo     🌐 POLYGLOT BOT WEB DASHBOARD
echo ========================================
echo.

:: Change to the bot directory
cd /d "C:\Users\ChrisKi\translator-bot"

:: Check if virtual environment exists
if not exist "venv\Scripts\python.exe" (
    echo [WARNING] Virtual environment not found!
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

:: Activate virtual environment
echo [INFO] Activating virtual environment...
call venv\Scripts\activate

:: Check if Flask is installed
echo [INFO] Checking Flask installation...
python -c "import flask" 2>nul
if errorlevel 1 (
    echo [INFO] Installing Flask and dependencies...
    python -m pip install Flask flask-cors APScheduler
    echo.
)

:: Check if database exists
if not exist "translator.db" (
    echo [WARNING] Database not found. It will be created when you use the bot.
)

echo.
echo [SUCCESS] Starting Web Dashboard...
echo ========================================
echo.
echo 📊 Dashboard URL: http://localhost:5000
echo 📊 Dashboard URL (Network): http://192.168.0.245:5000
echo.
echo ⚠️  Make sure your bot is running in another terminal!
echo ========================================
echo.

:: Run the web dashboard
python web\app.py

:: If it crashes, pause to show error
echo.
echo ========================================
echo [ERROR] Web dashboard stopped unexpectedly!
echo ========================================
pause