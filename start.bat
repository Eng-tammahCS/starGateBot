@echo off
REM WhatsApp Business Bot Platform - Quick Start

echo 🚀 Starting WhatsApp Business Bot Platform...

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
    echo.
    echo 📝 IMPORTANT: Please edit the .env file with your WhatsApp API credentials:
    echo    - WHATSAPP_TOKEN=your_access_token
    echo    - VERIFY_TOKEN=your_verify_token  
    echo    - PHONE_NUMBER_ID=your_phone_number_id
    echo.
    echo After editing .env, run this script again to start the bot.
    pause
    exit /b 1
)

REM Start the application
echo 🎯 Starting FastAPI server...
echo 📡 Server will be available at: http://localhost:8000
echo 🔗 API docs available at: http://localhost:8000/docs
echo.
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000