@echo off
title 🤖 Translator Bot Launcher
color 0A

echo ========================================
echo     🤖 POLYGLOT TRANSLATOR BOT
echo ========================================
echo.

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
echo [INFO] Activating virtual environment...
call venv\Scripts\activate

:: Check if .env file exists
if not exist ".env" (
    echo.
    echo [ERROR] .env file not found!
    echo Please create a .env file with your Discord token.
    echo Example:
    echo DISCORD_TOKEN=YOUR_BOT_TOKEN_HERE
    echo TRANSLATOR_PROVIDER=google
    echo.
    pause
    exit /b 1
)

:: Check if Python packages are installed
echo [INFO] Checking dependencies...
python -c "import discord, deep_translator, dotenv" 2>nul
if errorlevel 1 (
    echo [INFO] Installing missing dependencies...
    python -m pip install discord.py python-dotenv deep-translator aiosqlite aiocache aiohttp
)

echo.
echo [SUCCESS] Starting bot...
echo ========================================
echo.

:: Run the bot
python bot.py

:: If bot crashes, pause to show error
echo.
echo ========================================
echo [ERROR] Bot stopped unexpectedly!
echo ========================================
pause