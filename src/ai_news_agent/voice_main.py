#!/usr/bin/env python3
"""
Voice-Enabled AI News Agent - Michelle's Personal AI News Curator
Multimodal interface supporting both voice and text interactions.

Usage:
    python voice_main.py [--mode voice|text|both] [--interactive]

Environment Variables:
    MODEL - LLM model to use (default: ollama/llama3.1:8b)
    ELEVENLABS_API_KEY - ElevenLabs API key for text-to-speech
"""

import os
import sys
import argparse
from pathlib import Path
from datetime import datetime

# Force Ollama usage BEFORE any imports
os.environ["MODEL"] = "ollama/llama3.1:8b"
os.environ["OLLAMA_BASE_URL"] = "http://localhost:11434"

# Keep OPENAI_API_KEY for authentication but redirect to Ollama
# Don't clear OPENAI_API_KEY as it's needed for authentication
openai_vars_to_clear = [
    "OPENAI_API_BASE", "OPENAI_BASE_URL", "OPENAI_ORGANIZATION", 
    "OPENAI_PROJECT", "OPENAI_MODEL_NAME", "OPENAI_ORG_ID", "OPENAI_API_VERSION"
]
for var in openai_vars_to_clear:
    if var in os.environ:
        del os.environ[var]

# Set OpenAI base URL to point to Ollama (this tricks the system into using Ollama)
os.environ["OPENAI_API_BASE"] = "http://localhost:11434"

# Add the src directory to the Python path
current_dir = Path(__file__).parent
src_dir = current_dir.parent
sys.path.insert(0, str(src_dir))

# Load environment variables automatically
from ai_news_agent.env_loader import setup_environment
from ai_news_agent.llm_config import setup_ollama_environment, get_ollama_llm
from ai_news_agent.voice_crew import create_voice_news_crew, create_voice_only_crew
from ai_news_agent.config_parser import load_preferences, get_news_sources, get_max_articles_per_site, get_interests, get_curator_name
from ai_news_agent.tools.speech_to_text_tool import SpeechToTextTool
from ai_news_agent.tools.text_to_speech_tool import TextToSpeechTool


def check_voice_dependencies():
    """Check if voice dependencies are properly installed."""
    print("🔍 Checking voice dependencies...")
    
    try:
        import whisper
        print("✅ Whisper installed")
    except ImportError:
        print("❌ Whisper not installed. Run: pip install openai-whisper")
        return False
    
    try:
        import elevenlabs
        print("✅ ElevenLabs installed")
    except ImportError:
        print("❌ ElevenLabs not installed. Run: pip install elevenlabs")
        return False
    
    try:
        import sounddevice
        print("✅ SoundDevice installed")
    except ImportError:
        print("❌ SoundDevice not installed. Run: pip install sounddevice")
        return False
    
    # Check API key
    if not os.getenv("ELEVENLABS_API_KEY"):
        print("⚠️  ELEVENLABS_API_KEY not set. Voice output will be limited.")
        print("   Get your free API key at: https://elevenlabs.io/")
        print("   Set it with: export ELEVENLABS_API_KEY='your-api-key'")
    
    return True


def voice_interactive_mode():
    """Run in interactive voice mode."""
    print("🎤 Starting Voice Interactive Mode")
    print("=" * 60)
    print("Speak your commands or type 'quit' to exit")
    print("=" * 60)
    
    # Initialize tools
    stt_tool = SpeechToTextTool()
    tts_tool = TextToSpeechTool()
    
    # Load configuration
    config = load_preferences()
    curator_name = get_curator_name(config)
    
    # Welcome message
    welcome_text = f"Hello! I'm {curator_name}. I can help you get the latest AI news through voice commands. What would you like to know?"
    print(f"🤖 {welcome_text}")
    
    if os.getenv("ELEVENLABS_API_KEY"):
        audio_filename = f"speech_{datetime.now().strftime('%Y%m%d_%H%M%S')}_Welcome.mp3"
        tts_tool._run(welcome_text, play_audio=True, save_audio=True, filename=audio_filename, directory="outputs")
        print(f"✅ Audio saved to: outputs/{audio_filename}")
    
    while True:
        try:
            print("\n🎤 Listening... (Press Ctrl+C to stop)")
            
            # Get voice input (with audio saving enabled)
            user_input = stt_tool._run(duration=10.0, save_audio=True)
            
            if not user_input or "error" in user_input.lower():
                print("❌ Could not process voice input. Please try again.")
                continue
            
            print(f"👤 You said: {user_input}")
            
            # Check for exit commands
            if any(word in user_input.lower() for word in ["quit", "exit", "stop", "bye"]):
                goodbye_text = "Thank you for using the AI News Curator. Goodbye!"
                print(f"🤖 {goodbye_text}")
                if os.getenv("ELEVENLABS_API_KEY"):
                    audio_filename = f"speech_{datetime.now().strftime('%Y%m%d_%H%M%S')}_Goodbye.mp3"
                    tts_tool._run(goodbye_text, play_audio=True, save_audio=True, filename=audio_filename, directory="outputs")
                    print(f"✅ Audio saved to: outputs/{audio_filename}")
                break
            
            # Check for news requests
            if any(word in user_input.lower() for word in ["news", "latest", "update", "summary", "curate"]):
                print("Starting news curation process...")
                
                # Create and run voice-enabled crew
                crew = create_voice_news_crew(config)
                result = crew.kickoff()
                
                print("News curation completed!")
                
                # Provide voice summary
                if os.path.exists("outputs/ai_news_summary.md"):
                    with open("outputs/ai_news_summary.md", "r") as f:
                        summary_content = f.read()
                    
                    # Extract key parts for voice
                    lines = summary_content.split('\n')
                    voice_summary = []
                    
                    for line in lines:
                        if line.startswith('#') or line.startswith('##'):
                            voice_summary.append(line)
                        elif line.strip() and len(line) > 20:
                            voice_summary.append(line)
                            if len(voice_summary) >= 5:  # Limit for voice
                                break
                    
                    voice_text = '\n'.join(voice_summary[:3])  # First 3 relevant lines
                    
                    if os.getenv("ELEVENLABS_API_KEY"):
                        tts_tool.speak_news_summary(voice_text)
                
            else:
                # General conversation
                response_text = f"I understand you said: {user_input}. I'm specialized in AI news curation. You can ask me to get the latest AI news, summarize recent developments, or provide insights on specific topics."
                print(f"🤖 {response_text}")
                
                if os.getenv("ELEVENLABS_API_KEY"):
                    tts_tool._run(response_text, play_audio=True, save_audio=False)
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            continue


def text_interactive_mode():
    """Run in text interactive mode."""
    print("💬 Starting Text Interactive Mode")
    print("=" * 60)
    print("Type your commands or 'quit' to exit")
    print("=" * 60)
    
    # Load configuration
    config = load_preferences()
    curator_name = get_curator_name(config)
    
    print(f"🤖 Hello! I'm {curator_name}. I can help you get the latest AI news.")
    
    while True:
        try:
            user_input = input("\n👤 You: ").strip()
            
            if not user_input or user_input.lower() in ["quit", "exit", "stop", "bye"]:
                print("🤖 Thank you for using the AI News Curator. Goodbye!")
                break
            
            # Check for news requests
            if any(word in user_input.lower() for word in ["news", "latest", "update", "summary", "curate"]):
                print("Starting news curation...")
                
                # Create and run traditional crew
                from ai_news_agent.crew import create_ai_news_crew
                crew = create_ai_news_crew()
                result = crew.kickoff()
                
                print("News curation completed!")
                
                if os.path.exists("outputs/ai_news_summary.md"):
                    print("📄 Summary saved to outputs/ai_news_summary.md")
            
            else:
                print("🤖 I'm specialized in AI news curation. You can ask me to get the latest AI news, summarize recent developments, or provide insights on specific topics.")
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


def run_voice_news_curation():
    """Run a single voice-triggered news curation session."""
    print("🎤 Voice-Triggered News Curation")
    print("=" * 60)
    
    # Check dependencies
    if not check_voice_dependencies():
        print("❌ Voice dependencies not properly installed. Exiting.")
        return
    
    # Load configuration
    config = load_preferences()
    curator_name = get_curator_name(config)
    news_sources = get_news_sources(config)
    max_articles = get_max_articles_per_site(config)
    interests = get_interests(config)
    
    print(f"📰 News sources: {', '.join(news_sources)}")
    print(f"📊 Max articles per site: {max_articles}")
    print(f"🎯 Research interests: {', '.join(interests)}")
    
    # Check for model environment variable
    model = os.getenv("MODEL", "ollama/llama3.1:8b")
    print(f"🤖 Using model: {model}")
    
    try:
        # Use traditional crew for news processing (no voice tools in the crew)
        from ai_news_agent.crew import create_ai_news_crew
        crew = create_ai_news_crew()
        
        print("\n🎯 Starting news crew execution...")
        print("=" * 60)
        
        result = crew.kickoff()
        
        print("\nVoice-enabled AI News Agent completed!")
        print("=" * 60)
        
        # Check if summary file was created
        if os.path.exists("outputs/ai_news_summary.md"):
            print("✅ Summary saved to outputs/ai_news_summary.md")
            with open("outputs/ai_news_summary.md", "r") as f:
                content = f.read()
                print(f"📊 Summary length: {len(content)} characters")
        else:
            print("❌ Summary file not found")
        
        print("=" * 60)
        return result
        
    except Exception as e:
        print(f"❌ Error running Voice-enabled AI News Agent: {str(e)}")
        print("Please check your configuration and try again.")
        import traceback
        traceback.print_exc()
        return None


def text_input_voice_output_mode():
    """Run in text input + voice output mode."""
    print("💬🎤 Starting Text Input + Voice Output Mode")
    print("=" * 60)
    print("Type your commands and I'll respond with voice")
    print("Type 'quit' to exit")
    print("=" * 60)
    
    # Check voice dependencies
    if not check_voice_dependencies():
        print("❌ Voice dependencies not properly installed. Exiting.")
        return
    
    # Initialize TTS tool
    tts_tool = TextToSpeechTool()
    
    # Load configuration
    config = load_preferences()
    curator_name = get_curator_name(config)
    
    welcome_text = f"Hello! I'm {curator_name}. Type your commands and I'll respond with voice."
    print(f"🤖 {welcome_text}")
    
    if os.getenv("ELEVENLABS_API_KEY"):
        audio_filename = f"speech_{datetime.now().strftime('%Y%m%d_%H%M%S')}_Welcome.mp3"
        tts_tool._run(welcome_text, play_audio=True, save_audio=True, filename=audio_filename, directory="outputs")
        print(f"✅ Audio saved to: outputs/{audio_filename}")
    
    while True:
        try:
            # Text input
            user_input = input("\n👤 You (text): ").strip()
            
            if not user_input or user_input.lower() in ["quit", "exit", "stop", "bye"]:
                goodbye_text = "Thank you for using the AI News Curator. Goodbye!"
                print(f"🤖 {goodbye_text}")
                if os.getenv("ELEVENLABS_API_KEY"):
                    audio_filename = f"speech_{datetime.now().strftime('%Y%m%d_%H%M%S')}_Goodbye.mp3"
                    tts_tool._run(goodbye_text, play_audio=True, save_audio=True, filename=audio_filename, directory="outputs")
                    print(f"✅ Audio saved to: outputs/{audio_filename}")
                break
            
            # Check for news requests
            if any(word in user_input.lower() for word in ["news", "latest", "update", "summary", "curate"]):
                print("Starting news curation...")
                
                # Use traditional crew for news processing (no voice tools in the crew)
                from ai_news_agent.crew import create_ai_news_crew
                crew = create_ai_news_crew()
                result = crew.kickoff()
                
                print("News curation completed!")
                
                # Convert complete summary to voice (handled at application level)
                if os.path.exists("outputs/ai_news_summary.md"):
                    with open("outputs/ai_news_summary.md", "r") as f:
                        summary_content = f.read()
                    
                    # Use the complete summary for voice output
                    if os.getenv("ELEVENLABS_API_KEY"):
                        print("🎤 Converting complete news summary to voice...")
                        # Generate audio file and save to outputs folder
                        audio_filename = f"speech_{datetime.now().strftime('%Y%m%d_%H%M%S')}_AI News Summary - {datetime.now().strftime('%B %d')}.mp3"
                        audio_path = f"outputs/{audio_filename}"
                        
                        # Convert complete summary to speech and save
                        tts_tool.speak_news_summary(summary_content, filename=audio_filename, directory="outputs")
                        print(f"✅ Audio saved to: {audio_path}")
                else:
                    response_text = "I've completed the news curation, but couldn't find the summary file."
                    print(f"🤖 {response_text}")
                    if os.getenv("ELEVENLABS_API_KEY"):
                        audio_filename = f"speech_{datetime.now().strftime('%Y%m%d_%H%M%S')}_Error Response.mp3"
                        tts_tool._run(response_text, play_audio=True, save_audio=True, filename=audio_filename, directory="outputs")
                        print(f"✅ Audio saved to: outputs/{audio_filename}")
            
            else:
                # General voice response
                response_text = f"I understand you said: {user_input}. I'm specialized in AI news curation. You can ask me to get the latest AI news."
                print(f"🤖 {response_text}")
                if os.getenv("ELEVENLABS_API_KEY"):
                    # Save general responses too
                    audio_filename = f"speech_{datetime.now().strftime('%Y%m%d_%H%M%S')}_General Response.mp3"
                    tts_tool._run(response_text, play_audio=True, save_audio=True, filename=audio_filename, directory="outputs")
                    print(f"✅ Audio saved to: outputs/{audio_filename}")
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


def voice_input_text_output_mode():
    """Run in voice input + text output mode."""
    print("🎤💬 Starting Voice Input + Text Output Mode")
    print("=" * 60)
    print("Speak your commands and I'll respond with text")
    print("Say 'quit' to exit")
    print("=" * 60)
    
    # Check voice dependencies
    if not check_voice_dependencies():
        print("❌ Voice dependencies not properly installed. Exiting.")
        return
    
    # Initialize STT tool
    stt_tool = SpeechToTextTool()
    
    # Load configuration
    config = load_preferences()
    curator_name = get_curator_name(config)
    
    print(f"🤖 Hello! I'm {curator_name}. Speak your commands and I'll respond with text.")
    
    while True:
        try:
            print("\n🎤 Listening... (Press Ctrl+C to stop)")
            
            # Voice input (with audio saving enabled)
            user_input = stt_tool._run(duration=10.0, save_audio=True)
            
            if not user_input or "error" in user_input.lower():
                print("❌ Could not process voice input. Please try again.")
                continue
            
            print(f"👤 You said: {user_input}")
            
            # Check for exit commands
            if any(word in user_input.lower() for word in ["quit", "exit", "stop", "bye"]):
                print("🤖 Thank you for using the AI News Curator. Goodbye!")
                break
            
            # Check for news requests
            if any(word in user_input.lower() for word in ["news", "latest", "update", "summary", "curate"]):
                print("Starting news curation...")
                
                # Use traditional crew for news processing (no voice tools in the crew)
                from ai_news_agent.crew import create_ai_news_crew
                crew = create_ai_news_crew()
                result = crew.kickoff()
                
                print("News curation completed!")
                
                # Show text summary
                if os.path.exists("outputs/ai_news_summary.md"):
                    print("📄 News Summary:")
                    print("-" * 40)
                    with open("outputs/ai_news_summary.md", "r") as f:
                        content = f.read()
                        # Show first 500 characters
                        print(content[:500] + "..." if len(content) > 500 else content)
                    print("-" * 40)
                else:
                    print("❌ Summary file not found")
            
            else:
                # General text response
                print(f"🤖 I understand you said: {user_input}. I'm specialized in AI news curation. You can ask me to get the latest AI news.")
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


def voice_input_voice_output_mode():
    """Run in voice input + voice output mode."""
    print("🎤🎤 Starting Voice Input + Voice Output Mode")
    print("=" * 60)
    print("Speak your commands and I'll respond with voice")
    print("Say 'quit' to exit")
    print("=" * 60)
    
    # Check voice dependencies
    if not check_voice_dependencies():
        print("❌ Voice dependencies not properly installed. Exiting.")
        return
    
    # Initialize tools
    stt_tool = SpeechToTextTool()
    tts_tool = TextToSpeechTool()
    
    # Load configuration
    config = load_preferences()
    curator_name = get_curator_name(config)
    
    welcome_text = f"Hello! I'm {curator_name}. Speak your commands and I'll respond with voice."
    print(f"🤖 {welcome_text}")
    
    if os.getenv("ELEVENLABS_API_KEY"):
        audio_filename = f"speech_{datetime.now().strftime('%Y%m%d_%H%M%S')}_Welcome.mp3"
        tts_tool._run(welcome_text, play_audio=True, save_audio=True, filename=audio_filename, directory="outputs")
        print(f"✅ Audio saved to: outputs/{audio_filename}")
    
    while True:
        try:
            print("\n🎤 Listening... (Press Ctrl+C to stop)")
            
            # Voice input (with audio saving enabled)
            user_input = stt_tool._run(duration=10.0, save_audio=True)
            
            if not user_input or "error" in user_input.lower():
                error_text = "Could not process voice input. Please try again."
                print(f"❌ {error_text}")
                if os.getenv("ELEVENLABS_API_KEY"):
                    tts_tool._run(error_text, play_audio=True, save_audio=False)
                continue
            
            print(f"👤 You said: {user_input}")
            
            # Check for exit commands
            if any(word in user_input.lower() for word in ["quit", "exit", "stop", "bye"]):
                goodbye_text = "Thank you for using the AI News Curator. Goodbye!"
                print(f"🤖 {goodbye_text}")
                if os.getenv("ELEVENLABS_API_KEY"):
                    audio_filename = f"speech_{datetime.now().strftime('%Y%m%d_%H%M%S')}_Goodbye.mp3"
                    tts_tool._run(goodbye_text, play_audio=True, save_audio=True, filename=audio_filename, directory="outputs")
                    print(f"✅ Audio saved to: outputs/{audio_filename}")
                break
            
            # Check for news requests
            if any(word in user_input.lower() for word in ["news", "latest", "update", "summary", "curate"]):
                print("Starting news curation...")
                
                # Use traditional crew for news processing (no voice tools in the crew)
                from ai_news_agent.crew import create_ai_news_crew
                crew = create_ai_news_crew()
                result = crew.kickoff()
                
                print("News curation completed!")
                
                # Convert complete summary to voice
                if os.path.exists("outputs/ai_news_summary.md"):
                    with open("outputs/ai_news_summary.md", "r") as f:
                        summary_content = f.read()
                    
                    # Use the complete summary for voice output
                    if os.getenv("ELEVENLABS_API_KEY"):
                        print("🎤 Converting complete news summary to voice...")
                        # Generate audio file and save to outputs folder
                        audio_filename = f"speech_{datetime.now().strftime('%Y%m%d_%H%M%S')}_AI News Summary - {datetime.now().strftime('%B %d')}.mp3"
                        audio_path = f"outputs/{audio_filename}"
                        
                        # Convert complete summary to speech and save
                        tts_tool.speak_news_summary(summary_content, filename=audio_filename, directory="outputs")
                        print(f"✅ Audio saved to: {audio_path}")
                else:
                    response_text = "I've completed the news curation, but couldn't find the summary file."
                    print(f"🤖 {response_text}")
                    if os.getenv("ELEVENLABS_API_KEY"):
                        audio_filename = f"speech_{datetime.now().strftime('%Y%m%d_%H%M%S')}_Error Response.mp3"
                        tts_tool._run(response_text, play_audio=True, save_audio=True, filename=audio_filename, directory="outputs")
                        print(f"✅ Audio saved to: outputs/{audio_filename}")
            
            else:
                # General voice response
                response_text = f"I understand you said: {user_input}. I'm specialized in AI news curation. You can ask me to get the latest AI news."
                print(f"🤖 {response_text}")
                if os.getenv("ELEVENLABS_API_KEY"):
                    # Save general responses too
                    audio_filename = f"speech_{datetime.now().strftime('%Y%m%d_%H%M%S')}_General Response.mp3"
                    tts_tool._run(response_text, play_audio=True, save_audio=True, filename=audio_filename, directory="outputs")
                    print(f"✅ Audio saved to: outputs/{audio_filename}")
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


def text_input_text_output_mode():
    """Run in text input + text output mode."""
    print("💬💬 Starting Text Input + Text Output Mode")
    print("=" * 60)
    print("Type your commands and I'll respond with text")
    print("Type 'quit' to exit")
    print("=" * 60)
    
    # Load configuration
    config = load_preferences()
    curator_name = get_curator_name(config)
    
    print(f"🤖 Hello! I'm {curator_name}. Type your commands and I'll respond with text.")
    
    while True:
        try:
            # Text input
            user_input = input("\n👤 You (text): ").strip()
            
            if not user_input or user_input.lower() in ["quit", "exit", "stop", "bye"]:
                print("🤖 Thank you for using the AI News Curator. Goodbye!")
                break
            
            # Check for news requests
            if any(word in user_input.lower() for word in ["news", "latest", "update", "summary", "curate"]):
                print("Starting news curation...")
                
                # Use traditional crew for news processing (no voice tools in the crew)
                from ai_news_agent.crew import create_ai_news_crew
                crew = create_ai_news_crew()
                result = crew.kickoff()
                
                print("News curation completed!")
                
                # Show text summary
                if os.path.exists("outputs/ai_news_summary.md"):
                    print("📄 News Summary:")
                    print("-" * 40)
                    with open("outputs/ai_news_summary.md", "r") as f:
                        content = f.read()
                        print(content)
                    print("-" * 40)
                else:
                    print("❌ Summary file not found")
            
            else:
                # General text response
                print(f"🤖 I understand you said: {user_input}. I'm specialized in AI news curation. You can ask me to get the latest AI news.")
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


def main():
    """Main entry point for voice-enabled AI News Agent."""
    # Setup environment automatically
    setup_environment()
    
    # Setup Ollama environment and configuration
    setup_ollama_environment()
    
    parser = argparse.ArgumentParser(description="Voice-Enabled AI News Curator")
    parser.add_argument("--mode", 
                       choices=["voice", "text", "both", "text-voice", "voice-text", "voice-voice", "text-text"], 
                       default="voice",
                       help="Interaction mode: voice, text, both, text-voice, voice-text, voice-voice, text-text")
    parser.add_argument("--interactive", action="store_true",
                       help="Run in interactive mode")
    parser.add_argument("--check-deps", action="store_true",
                       help="Check voice dependencies and exit")
    
    args = parser.parse_args()
    
    if args.check_deps:
        check_voice_dependencies()
        return
    
    print("🚀 Starting Voice-Enabled AI News Agent - Michelle's Personal AI News Curator")
    print("=" * 80)
    
    if args.interactive:
        if args.mode == "voice":
            voice_interactive_mode()
        elif args.mode == "text":
            text_interactive_mode()
        elif args.mode == "both":
            print("💬🎤 Both modes available. Starting with voice mode...")
            voice_interactive_mode()
        elif args.mode == "text-voice":
            text_input_voice_output_mode()
        elif args.mode == "voice-text":
            voice_input_text_output_mode()
        elif args.mode == "voice-voice":
            voice_input_voice_output_mode()
        elif args.mode == "text-text":
            text_input_text_output_mode()
    else:
        if args.mode == "voice":
            run_voice_news_curation()
        elif args.mode == "text":
            from ai_news_agent.main import main as text_main
            text_main()
        elif args.mode == "text-voice":
            print("💬🎤 Text Input + Voice Output mode requires --interactive flag")
            print("Use: python3 voice_main.py --mode text-voice --interactive")
        elif args.mode == "voice-text":
            print("🎤💬 Voice Input + Text Output mode requires --interactive flag")
            print("Use: python3 voice_main.py --mode voice-text --interactive")
        elif args.mode == "voice-voice":
            print("🎤🎤 Voice Input + Voice Output mode requires --interactive flag")
            print("Use: python3 voice_main.py --mode voice-voice --interactive")
        elif args.mode == "text-text":
            print("💬💬 Text Input + Text Output mode requires --interactive flag")
            print("Use: python3 voice_main.py --mode text-text --interactive")
        else:
            print("Please specify a valid mode for non-interactive mode")


if __name__ == "__main__":
    main()
