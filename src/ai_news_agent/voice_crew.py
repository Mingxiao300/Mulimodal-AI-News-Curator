#!/usr/bin/env python3
"""
Voice-enabled crew for AI News Curator
"""

import os
from crewai import Agent, Task, Crew
from ai_news_agent.crew import create_ai_news_crew
from ai_news_agent.tools.speech_to_text_tool import SpeechToTextTool
from ai_news_agent.tools.text_to_speech_tool import TextToSpeechTool
from ai_news_agent.tools.web_scraper_tool import WebScraperTool
from ai_news_agent.tools.file_writer_tool import FileWriterTool
from ai_news_agent.llm_config import get_ollama_llm

def create_voice_news_crew(config):
    """
    Create a voice-enabled news curation crew.
    This simply uses the traditional news crew for the actual news processing.
    Voice capabilities are handled at the application level, not in the crew.
    """
    # Just use the traditional news crew for the actual news processing
    # Voice input/output is handled at the application level
    return create_ai_news_crew()


def create_voice_only_crew(config):
    """
    Create a voice-only crew for simple voice interactions
    """
    print("🎤 Creating Voice-Only Crew...")
    
    # Initialize tools
    speech_tool = SpeechToTextTool()
    tts_tool = TextToSpeechTool()
    
    # Create voice interface agent
    voice_interface = Agent(
        role="Voice Assistant",
        goal="Provide helpful voice-based assistance",
        backstory="You are a helpful voice assistant that can understand speech and respond with natural-sounding voice output.",
        tools=[speech_tool, tts_tool],
        verbose=True,
        allow_delegation=False
    )
    
    # Get configured Ollama LLM
    llm = get_ollama_llm()
    
    if llm is None:
        print("❌ Error creating LLM")
        return None
    
    # Create simple voice task
    voice_task = Task(
        description="Respond to voice input with helpful information",
        agent=voice_interface,
        expected_output="A helpful response to the user's voice input"
    )
    
    # Create voice-only crew
    crew = Crew(
        agents=[voice_interface],
        tasks=[voice_task],
        llm=llm,
        verbose=True,
        process="sequential",
        memory=False,  # Disable memory to prevent planning issues
        planning=False  # Disable planning to prevent OpenAI fallback
    )
    
    return crew


def create_voice_input_task(agent, config):
    """Create voice input task - only processes voice input to text"""
    task = Task(
        description="Convert voice input from the user to text and extract news requests. Use the speech_to_text tool to record and transcribe user input.",
        agent=agent,
        expected_output="Transcribed text from user's voice input with clear news request"
    )
    task.name = "voice_input_task"
    return task


def create_voice_output_task(agent, config):
    """Create voice output task - only converts final summary to voice"""
    task = Task(
        description="Convert the completed news summary to voice output. Use the text_to_speech tool to generate audio from the news summary.",
        agent=agent,
        expected_output="Audio file with news summary for voice playback"
    )
    task.name = "voice_output_task"
    return task
