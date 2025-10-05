#!/bin/bash
# Voice AI News Curator - Quick Start Script
# This script automatically loads your API keys and starts the voice agent

echo "🎤 Voice AI News Curator - Quick Start"
echo "======================================"

# Check if virtual environment exists
if [ ! -d "voice_env" ]; then
    echo "❌ Virtual environment not found."
    exit 1
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source voice_env/bin/activate

# Load environment variables from .env file
if [ -f .env ]; then
    echo "📄 Loading API keys from .env file..."
    export $(cat .env | grep -v '^#' | xargs)
    echo "✅ API keys loaded"
else
    echo "⚠️  No .env file found."
    echo "💡 Run: python3 setup_api_keys.py to configure your API keys"
    echo "🔧 Using default settings..."
fi

# Force Ollama usage - prevent OpenAI fallback
export MODEL="ollama/llama3.1:8b"
export OLLAMA_BASE_URL="http://localhost:11434"

# Keep OPENAI_API_KEY for authentication but redirect to Ollama
# Don't unset OPENAI_API_KEY as it's needed for authentication
unset OPENAI_API_BASE
unset OPENAI_ORG_ID
unset OPENAI_ORGANIZATION
unset OPENAI_PROJECT
unset OPENAI_MODEL_NAME
unset OPENAI_API_VERSION

# Set OpenAI base URL to point to Ollama (this tricks the system into using Ollama)
export OPENAI_API_BASE="http://localhost:11434"

# Verify environment variables
echo "📡 Environment verification:"
echo "  MODEL: $MODEL"
echo "  OLLAMA_BASE_URL: $OLLAMA_BASE_URL"

# Check Ollama
echo "🤖 Checking Ollama..."
if curl -s http://localhost:11434 > /dev/null 2>&1; then
    echo "✅ Ollama is running"
else
    echo "⚠️  Ollama not running. Please start it with: ollama serve"
    echo "💡 In another terminal, run: ollama serve"
    read -p "Press Enter to continue anyway..."
fi

echo ""
echo "🚀 Starting Voice AI News Curator..."
echo "Available modes:"
echo "  • text-voice: Type commands, hear voice responses"
echo "  • voice-text: Speak commands, see text responses"
echo "  • voice-voice: Speak commands, hear voice responses"
echo "  • text-text: Type commands, see text responses"
echo ""

# Default to text-voice mode (what the user wanted)
python3 src/ai_news_agent/voice_main.py --mode text-voice --interactive