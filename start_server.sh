#!/bin/bash

# Startup script for Parler TTS API

echo "🎙️  Starting Parler TTS API Server..."
echo ""

# Check if virtual environment exists, create if not
if [ -d "venv" ]; then
    echo "📦 Activating existing virtual environment..."
    source venv/bin/activate
else
    echo "🔧 Creating virtual environment..."
    python3 -m venv venv
    echo "📦 Activating virtual environment..."
    source venv/bin/activate
    echo "✅ Virtual environment created and activated"
    echo ""
fi

# Check if requirements are installed
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "⚠️  Dependencies not found. Installing..."
    pip install --upgrade pip
    pip install -r requirements.txt
    echo "✅ Dependencies installed"
    echo ""
fi

# Create data directory if it doesn't exist
mkdir -p data

# Start the server
echo ""
echo "🚀 Starting server on http://localhost:8000"
echo ""
echo "📱 Access the application:"
echo "   Web UI:    http://localhost:8000/"
echo "   API Docs:  http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
