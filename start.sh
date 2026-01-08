#!/bin/bash

# WhatsApp Business Bot Platform - Quick Start

echo "🚀 Starting WhatsApp Business Bot Platform..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Copying from .env.example..."
    cp .env.example .env
    echo ""
    echo "📝 IMPORTANT: Please edit the .env file with your WhatsApp API credentials:"
    echo "   - WHATSAPP_TOKEN=your_access_token"
    echo "   - VERIFY_TOKEN=your_verify_token"
    echo "   - PHONE_NUMBER_ID=your_phone_number_id"
    echo ""
    echo "After editing .env, run this script again to start the bot."
    exit 1
fi

# Start the application
echo "🎯 Starting FastAPI server..."
echo "📡 Server will be available at: http://localhost:8000"
echo "🔗 API docs available at: http://localhost:8000/docs"
echo ""
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000