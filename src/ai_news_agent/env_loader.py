#!/usr/bin/env python3
"""
Environment loader for API keys
Automatically loads API keys from .env file
"""

import os
from pathlib import Path

def load_env_file():
    """Load environment variables from .env file"""
    # Find .env file (look in current directory and parent directories)
    current_dir = Path(__file__).parent.parent
    env_file = current_dir / ".env"
    
    # Also check current working directory
    if not env_file.exists():
        env_file = Path(".env")
    
    if env_file.exists():
        print(f"📄 Loading environment from {env_file}")
        
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                # Skip comments and empty lines
                if line and not line.startswith('#'):
                    if '=' in line:
                        key, value = line.split('=', 1)
                        os.environ[key.strip()] = value.strip()
        
        print("✅ Environment variables loaded")
        return True
    else:
        print("⚠️  No .env file found")
        return False

def check_api_keys():
    """Check if required API keys are available"""
    missing_keys = []
    
    # Check ElevenLabs (optional for voice output)
    if not os.getenv("ELEVENLABS_API_KEY"):
        missing_keys.append("ELEVENLABS_API_KEY")
    
    # Check Ollama model
    if not os.getenv("MODEL"):
        os.environ["MODEL"] = "ollama/llama3.1:8b"
        print("🔧 Set default MODEL: ollama/llama3.1:8b")
    
    if missing_keys:
        print(f"⚠️  Missing API keys: {', '.join(missing_keys)}")
        print("💡 Run: python3 setup_api_keys.py")
        return False
    
    return True

def setup_environment():
    """Setup environment for voice agent"""
    # Load .env file
    env_loaded = load_env_file()
    
    # Check API keys
    keys_ok = check_api_keys()
    
    # Set Ollama base URL if not set
    if not os.getenv("OLLAMA_BASE_URL"):
        os.environ["OLLAMA_BASE_URL"] = "http://localhost:11434"
    
    return env_loaded and keys_ok

if __name__ == "__main__":
    setup_environment()
