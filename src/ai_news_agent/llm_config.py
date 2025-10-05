#!/usr/bin/env python3
"""
Centralized LLM configuration for AI News Agent
Ensures consistent use of Ollama across all components
"""

import os
from crewai.llm import LLM

def get_ollama_llm():
    """
    Get a properly configured Ollama LLM instance.
    This is the single source of truth for LLM configuration.
    """
    # Force Ollama configuration
    model = os.getenv("MODEL", "ollama/llama3.1:8b")
    
    # Ensure we're using Ollama
    if not model.startswith("ollama/"):
        model = "ollama/llama3.1:8b"
        print(f"🔄 Forcing Ollama model: {model}")
    
    # Set Ollama base URL
    os.environ["OLLAMA_BASE_URL"] = "http://localhost:11434"
    
    # Clear any OpenAI environment variables that might interfere
    openai_vars = [
        "OPENAI_API_KEY", "OPENAI_API_BASE", "OPENAI_BASE_URL",
        "OPENAI_ORGANIZATION", "OPENAI_PROJECT"
    ]
    for var in openai_vars:
        if var in os.environ:
            del os.environ[var]
    
    try:
        # Create LLM with explicit Ollama configuration
        llm = LLM(
            model=model,
            base_url="http://localhost:11434",
            api_key="ollama"  # Ollama doesn't need a real API key
        )
        print(f"✅ Created Ollama LLM: {model}")
        return llm
        
    except Exception as e:
        print(f"❌ Error creating LLM with model {model}: {e}")
        print("🔄 Trying fallback Ollama models...")
        
        fallback_models = [
            "ollama/llama3.1:8b",
            "ollama/llama3.2:3b", 
            "ollama/llama3.1:7b",
            "ollama/llama3.2:1b"
        ]
        
        for fallback in fallback_models:
            try:
                llm = LLM(
                    model=fallback,
                    base_url="http://localhost:11434",
                    api_key="ollama"
                )
                print(f"✅ Using fallback Ollama model: {fallback}")
                return llm
            except Exception as fallback_error:
                print(f"❌ Fallback {fallback} failed: {fallback_error}")
                continue
        
        print("⚠️  No working Ollama model found. Please ensure Ollama is running.")
        print("💡 Start Ollama with: ollama serve")
        print("💡 Pull a model with: ollama pull llama3.1:8b")
        return None

def setup_ollama_environment():
    """
    Setup environment to force Ollama usage and prevent OpenAI fallback.
    Call this at the very beginning of your application.
    """
    # Set Ollama as default
    os.environ["MODEL"] = "ollama/llama3.1:8b"
    os.environ["OLLAMA_BASE_URL"] = "http://localhost:11434"
    
    # Keep OPENAI_API_KEY for authentication but redirect other settings to Ollama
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
    
    # Set additional environment variables to force Ollama
    os.environ["LITELLM_LOG"] = "DEBUG"
    os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "{}"
    
    # Set CrewAI to use Ollama by default
    try:
        from crewai import Crew
        
        # Get our configured LLM
        llm = get_ollama_llm()
        if llm:
            # Set as default LLM for all crews
            Crew.default_llm = llm
            print("✅ Set Ollama as default LLM for all crews")
        else:
            print("⚠️  Could not set default LLM - will rely on explicit configuration")
            
    except Exception as e:
        print(f"⚠️  Could not set default LLM: {e}")
        print("🔄 Will rely on explicit LLM configuration in crews")

if __name__ == "__main__":
    # Test the configuration
    setup_ollama_environment()
    llm = get_ollama_llm()
    if llm:
        print("✅ LLM configuration successful")
    else:
        print("❌ LLM configuration failed")
