@echo off
title 🤖 Translator Bot (Auto-Restart)
color 0A

echo ========================================
echo     🤖 POLYGLOT TRANSLATOR BOT
echo        (Auto-Restart Mode)
echo ========================================
echo.

:restart
echo [%time%] Starting bot...

:: Check if virtual environment exists
if not exist "venv\Scripts\python.exe" (
    echo [WARNING] Virtual environment not found!
    echo Creating virtual environment...
    python -m venv venv
    echo.
    echo [INFO] Installing dependencies...
    call venv\Scripts\activate
    python -m pip install --upgrade pip
    python -m pip install discord.py python-dotenv deep-translator aiosqlite aiocache aiohttp
    echo.
)

:: Activate virtual environment
call venv\Scripts\activate

:: Check if .env file exists
if not exist ".env" (
    echo.
    echo [ERROR] .env file not found!
    echo Please create a .env file with your Discord token.
    echo.
    pause
    exit /b 1
)

:: Run the bot
python bot.py

:: If it crashes, wait 5 seconds and restart
echo.
echo [%time%] Bot crashed! Restarting in 5 seconds...
timeout /t 5 /nobreak
goto restart