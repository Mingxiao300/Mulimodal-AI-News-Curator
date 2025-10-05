# AI News Curator - Personal News Intelligence Agent

A CrewAI-powered multi-agent system that automatically curates and summarizes AI news tailored to your research interests. Now with **voice interaction capabilities** and **automatic audio saving** for multimodal news curation!

## 🎯 Project Statement

**Why I Built This Agent**

As an AI researcher and practitioner, I'm constantly overwhelmed by the sheer volume of AI news and developments flooding the internet daily. It's impossible to manually track all sources while maintaining focus on what truly matters for my work. This agent solves that problem by:

- **Automating Discovery**: Scrapes multiple trusted AI news sources simultaneously
- **Intelligent Filtering**: Uses my specific research interests to surface only relevant content
- **Time-Saving Summarization**: Delivers concise, actionable insights instead of raw information dumps
- **Voice Interaction**: Natural speech input/output for hands-free operation
- **Audio Preservation**: Automatically saves voice interactions for later playback and analysis

The goal is to stay current with AI developments while maintaining focus on signal over noise.

## 🚀 Key Features

- **Multi-Agent Architecture**: Specialized agents for scraping, analysis, and summarization
- **Voice Interaction**: Speech-to-text and text-to-speech capabilities for hands-free operation
- **Audio Saving**: Automatically saves user voice input to `outputs/` folder for later playback
- **Intelligent Filtering**: AI-powered relevance scoring based on user-defined interests
- **Multi-Source Scraping**: Simultaneous processing of multiple news sources
- **Structured Output**: Professional markdown reports with executive summaries
- **Audio Summaries**: Voice-delivered news summaries with natural speech

## 🏗️ System Architecture

### Core Components

```
AI News Curator
├── Entry Points
│   ├── main.py              # Text-only news curation
│   └── voice_main.py        # Voice-enabled news curation
├── Agent Orchestration
│   ├── crew.py              # Traditional multi-agent crew
│   └── voice_crew.py        # Voice-enabled crew variants
├── Configuration
│   ├── config_parser.py     # JSON configuration management
│   ├── env_loader.py        # Environment variable loading
│   └── llm_config.py        # LLM configuration (Ollama)
├── Tools
│   ├── web_scraper_tool.py  # Web scraping functionality
│   ├── file_writer_tool.py  # File output management
│   ├── speech_to_text_tool.py # Voice input processing
│   └── text_to_speech_tool.py # Voice output generation
└── Agents
    └── voice_interface_agent.py # Voice interaction specialists
```

## 🎤 Voice Interaction Modes

### Supported Modes

| Mode | Input | Output | Audio Saving | Description |
|------|-------|--------|--------------|-------------|
| `voice-text` | 🎤 Voice | 💬 Text | ✅ Yes | Speak commands, get text responses |
| `voice-voice` | 🎤 Voice | 🔊 Voice | ✅ Yes | Speak commands, hear voice responses |
| `text-voice` | 💬 Text | 🔊 Voice | ❌ No | Type commands, hear voice responses |
| `text-text` | 💬 Text | 💬 Text | ❌ No | Type commands, get text responses |

### Voice Input Features
- **Automatic Audio Saving**: All voice input saved to `outputs/user_input_YYYYMMDD_HHMMSS.wav`
- **High-Quality Recording**: 16kHz sample rate, mono channel
- **Timestamped Files**: Easy organization and playback
- **Perfect for Analysis**: Review what you said during sessions

## 🚀 Quick Start

### 1. Installation

```bash
git clone <repository-url>
cd ai-news-agent
chmod +x start_voice_agent.sh
./start_voice_agent.sh
```

### 2. Model Setup (Ollama)

```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Pull the model
ollama pull llama3.1:8b

# Start Ollama server
ollama serve
```

### 3. Voice Setup

**Get ElevenLabs API Key:**
1. Visit [ElevenLabs](https://elevenlabs.io/) and create a free account
2. Get your API key from the dashboard
3. Add it to your `.env` file:
```bash
echo 'ELEVENLABS_API_KEY=your_api_key_here' >> .env
```

### 4. Configuration

Edit `config.json` to customize your news sources and interests:

```json
{
  "news_sources": [
    "https://huggingface.co/blog",
    "https://deepmind.google/discover/blog/"
  ],
  "max_articles_per_site": 3,
  "interests": [
    "agentic web",
    "multimodality", 
    "multi-agent systems",
    "AI ventures"
  ],
  "curator_name": "Your Name's AI News Curator"
}
```

## 🎤 Voice Usage & Commands

### Voice Commands

The voice-enabled version supports natural language commands:

- **"Get me the latest AI news"** - Triggers full news curation workflow
- **"Summarize news about [topic]"** - Get topic-specific summaries
- **"What are the key insights?"** - Hear key insights from recent news
- **"Read me the executive summary"** - Listen to the latest summary
- **"Tell me about [specific topic]"** - Get focused information

### Running Voice Modes

**Interactive Voice Modes:**
```bash
# Voice input + Text output (saves your voice)
python3 src/ai_news_agent/voice_main.py --mode voice-text --interactive

# Voice input + Voice output (saves your voice)
python3 src/ai_news_agent/voice_main.py --mode voice-voice --interactive

# Text input + Voice output
python3 src/ai_news_agent/voice_main.py --mode text-voice --interactive

# Text input + Text output
python3 src/ai_news_agent/voice_main.py --mode text-text --interactive
```

**Quick Start Script:**
```bash
# Uses text-voice mode by default
./start_voice_agent.sh
```

## 🎯 Voice Processing & APIs

### Speech-to-Text
- **Engine**: OpenAI Whisper
- **Model**: Configurable (tiny, base, small, medium, large)
- **Quality**: High accuracy with multiple language support
- **Audio Format**: WAV files at 16kHz sample rate

### Text-to-Speech
- **Engine**: ElevenLabs API
- **Quality**: Natural-sounding voice generation
- **Audio Format**: MP3 files for optimal compression
- **Features**: Multiple voice options and customization

## 📊 Expected Output

### Text Output
The system generates a professional markdown report (`outputs/ai_news_summary.md`) containing:
- **Executive Summary**: High-level overview of key AI developments
- **Key Articles**: Curated list with titles, sources, URLs, descriptions, and relevance explanations
- **Insights**: Analysis of trends and implications for your research focus
- **Structured Format**: Clean markdown ready for sharing or further processing

### Audio Output
Voice-enabled modes generate audio files:
- **`user_input_*.wav`**: Your voice input (automatically saved)
- **`speech_*.mp3`**: AI voice responses and summaries
- **High-quality audio**: Perfect for playback and analysis

## 📝 Example Workflow

### Voice-Enabled News Curation
1. **Start the voice agent**:
   ```bash
   python3 src/ai_news_agent/voice_main.py --mode voice-voice --interactive
   ```

2. **Speak your command**:
   - "Get me the latest AI news"
   - Audio automatically saved to `outputs/user_input_20250104_143022.wav`

3. **AI processes and responds**:
   - Converts speech to text using Whisper
   - Runs news curation using traditional crew
   - Provides voice response using ElevenLabs
   - Saves response audio to `outputs/speech_20250104_143025_AI News Summary.mp3`

4. **Review saved audio**:
   - Check `outputs/` folder for all audio files
   - Play back your original voice input
   - Review the AI's voice response

## 📄 License

MIT License - Feel free to adapt for your own AI news curation needs.