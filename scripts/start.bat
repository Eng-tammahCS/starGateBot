@echo off
REM WhatsApp Business Bot Platform - Start Script for Windows

echo 🚀 Starting WhatsApp Business Bot Platform...

REM Change to project root directory
cd /d "%~dp0.."

REM Check if virtual environment exists
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate

REM Install/update dependencies
echo 📚 Installing dependencies...
pip install -r requirements.txt

REM Check if .env file exists
if not exist ".env" (
    echo ⚠️  .env file not found. Copying from .env.example...
    copy .env.example .env
    echo 📝 Please edit .env file with your WhatsApp API credentials before running the bot.
    pause
    exit /b 1
)

REM Start the application
echo 🎯 Starting FastAPI server...
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000