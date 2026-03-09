#!/bin/bash

# Jarvis — Personal AI Assistant
# Start script: activates venv, checks Ollama, and launches the server.

set -e

cd "$(dirname "$0")"

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Error: Virtual environment not found. Run:"
    echo "  python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "Ollama doesn't seem to be running. Starting it..."
    ollama serve &
    sleep 2
fi

# Check if the model is available
if ! ollama list 2>/dev/null | grep -q "qwen2.5:3b"; then
    echo "Pulling qwen2.5:3b model (first time only)..."
    ollama pull qwen2.5:3b
fi

echo ""
echo "Starting Jarvis..."
echo "  UI:      http://localhost:8000"
echo "  Phoenix: http://localhost:6006"
echo ""

python main.py
