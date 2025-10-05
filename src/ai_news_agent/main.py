#!/usr/bin/env python3
"""
AI News Agent - Michelle's Personal AI News Curator

This script runs the AI News Agent crew to curate and summarize AI news
based on Michelle's research interests and venture focus.

Usage:
    python main.py

Environment Variables:
    MODEL - LLM model to use (default: ollama/llama3.1:8b)
"""

import os
import sys
from pathlib import Path

# Add the src directory to the Python path
current_dir = Path(__file__).parent
src_dir = current_dir.parent
sys.path.insert(0, str(src_dir))

from ai_news_agent.crew import create_ai_news_crew
from ai_news_agent.config_parser import load_preferences, get_news_sources, get_max_articles_per_site, get_interests, get_curator_name
from ai_news_agent.llm_config import setup_ollama_environment

def main():
    """Run the AI News Agent crew."""
    print("🚀 Starting AI News Agent - Michelle's Personal AI News Curator")
    print("=" * 60)
    
    # Setup Ollama environment
    setup_ollama_environment()
    
    # Load and display configuration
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
        # Create the crew
        crew = create_ai_news_crew()
        
        # Run the crew
        print("\n🎯 Starting crew execution...")
        print("=" * 60)
        
        result = crew.kickoff()
        
        print("\n✅ AI News Agent completed successfully!")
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
        print(f"❌ Error running AI News Agent: {str(e)}")
        print("Please check your configuration and try again.")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    main()
