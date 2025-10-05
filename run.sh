#!/bin/bash

# AI News Curator Run Script

echo "🚀 Starting AI News Curator..."

# Check if config.json exists
if [ ! -f "config.json" ]; then
    echo "❌ config.json not found. Please create a config.json file with your news sources and interests."
    echo "See README.md for configuration details."
    exit 1
fi

# Set default model if not specified
if [ -z "$MODEL" ]; then
    export MODEL="ollama/llama3.1:8b"
    echo "🤖 Using default model: $MODEL"
fi

# Run the agent
python3 src/ai_news_agent/main.py

echo "✅ AI News Curator completed!"
