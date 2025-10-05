#!/bin/bash

# AI News Curator - Setup Script
# This script sets up the environment for the AI News Curator

echo "🚀 AI News Curator - Setup Script"
echo "=================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip first."
    exit 1
fi

echo "✅ pip3 found"

# Create virtual environment if it doesn't exist
if [ ! -d "voice_env" ]; then
    echo "🔧 Creating virtual environment..."
    python3 -m venv voice_env
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source voice_env/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "⚠️  Ollama is not installed."
    echo "💡 To install Ollama, run:"
    echo "   curl -fsSL https://ollama.ai/install.sh | sh"
    echo "   ollama pull llama3.1:8b"
    echo "   ollama serve"
else
    echo "✅ Ollama found"
    
    # Check if model is available
    if ollama list | grep -q "llama3.1:8b"; then
        echo "✅ llama3.1:8b model found"
    else
        echo "⚠️  llama3.1:8b model not found."
        echo "💡 To install the model, run:"
        echo "   ollama pull llama3.1:8b"
    fi
fi

# Check for .env file
if [ ! -f ".env" ]; then
    echo "⚠️  No .env file found."
    echo "💡 To enable voice features, create a .env file with:"
    echo "   ELEVENLABS_API_KEY=your_api_key_here"
    echo "   Get your API key from: https://elevenlabs.io/"
else
    echo "✅ .env file found"
fi

# Make scripts executable
chmod +x start_voice_agent.sh
chmod +x run.sh
chmod +x setup.sh

echo ""
echo "🎉 Setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Start Ollama: ollama serve"
echo "2. Run voice agent: ./start_voice_agent.sh"
echo "3. Or run text-only: ./run.sh"
echo ""
echo "📖 For more information, see README.md and INSTALL.md"
