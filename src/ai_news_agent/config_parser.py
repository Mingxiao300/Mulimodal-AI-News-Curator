"""Configuration parser for AI News Agent preferences."""

import os
import json
from datetime import datetime
from typing import List, Dict, Any


def load_preferences(config_file: str = "config.json") -> Dict[str, Any]:
    """Load configuration from JSON file."""
    config = {}
    
    # Default values
    default_config = {
        'news_sources': ['https://huggingface.co/blog'],
        'max_articles_per_site': 5,
        'interests': ['agentic web', 'multimodality', 'multi-agent systems', 'AI ventures', 'LLMs', 'machine learning'],
        'curator_name': "Michelle's Personal AI News Curator",
        'summary_title': 'AI News Summary',
        'current_date': datetime.now().strftime('%B %d, %Y')
    }
    
    # Try to load from JSON config file
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            print(f"✅ Loaded configuration from {config_file}")
        except Exception as e:
            print(f"Warning: Could not load config from {config_file}: {e}")
            print("Using default configuration.")
    else:
        print(f"Warning: Config file {config_file} not found. Using default configuration.")
    
    # Merge with defaults
    for key, default_value in default_config.items():
        if key not in config:
            config[key] = default_value
    
    return config


def get_news_sources(config: Dict[str, Any]) -> List[str]:
    """Get list of news sources from config."""
    return config.get('news_sources', ['https://huggingface.co/blog'])


def get_max_articles_per_site(config: Dict[str, Any]) -> int:
    """Get maximum articles per site from config."""
    return config.get('max_articles_per_site', 5)


def get_interests(config: Dict[str, Any]) -> List[str]:
    """Get list of interests from config."""
    return config.get('interests', ['agentic web', 'multimodality', 'multi-agent systems', 'AI ventures', 'LLMs', 'machine learning'])


def get_curator_name(config: Dict[str, Any]) -> str:
    """Get curator name from config."""
    return config.get('curator_name', "Michelle's Personal AI News Curator")


def get_summary_title(config: Dict[str, Any]) -> str:
    """Get summary title from config."""
    return config.get('summary_title', 'AI News Summary')


def get_current_date(config: Dict[str, Any]) -> str:
    """Get current date from config."""
    return config.get('current_date', datetime.now().strftime('%B %d, %Y'))
