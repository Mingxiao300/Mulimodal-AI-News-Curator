#!/usr/bin/env python3
"""
AI News Agent - Michelle's Personal AI News Curator
A simple CrewAI agent system that scrapes, analyzes, and summarizes AI news.

This example demonstrates:
- Creating multiple specialized agents for news curation
- Defining sequential tasks for scraping, filtering, and summarizing
- Orchestrating agents in a crew with proper tool usage
- Running the crew with 8B model optimization

Author: Michelle's AI Research Assistant
"""

import os
from crewai import Agent, Crew, Process, Task

# Import tools
from ai_news_agent.tools.web_scraper_tool import WebScraperTool
from ai_news_agent.tools.file_writer_tool import FileWriterTool
from ai_news_agent.config_parser import load_preferences, get_news_sources, get_max_articles_per_site, get_interests, get_curator_name, get_summary_title, get_current_date
from ai_news_agent.llm_config import get_ollama_llm

def create_news_scraper_agent(config):
    """Create a news scraper agent that specializes in web scraping."""
    return Agent(
        role='News Scraper',
        goal='Scrape AI news from specified websites using WebScraperTool and return the results immediately',
        backstory="""You are a web scraping specialist with expertise in extracting 
        news articles from websites. You MUST use the WebScraperTool for every scraping task. 
        You call the WebScraperTool ONCE per task with the exact URL provided and 
        immediately return the JSON results as your final answer. You do not repeat tool calls.""",
        tools=[WebScraperTool()],
        verbose=True,
        allow_delegation=False
    )

def create_news_analyzer_agent(config):
    """Create a news analyzer agent that specializes in content filtering."""
    interests = get_interests(config)
    interests_str = ', '.join(interests)
    
    return Agent(
        role='News Analyzer',
        goal='Filter and analyze scraped news for relevance to research interests',
        backstory=f"""You are a content analyst with deep understanding of AI research 
        trends and interests in {interests_str}. You excel at identifying the most relevant content.""",
        tools=[],
        verbose=True,
        allow_delegation=False
    )

def create_summary_writer_agent(config):
    """Create a summary writer agent that specializes in creating readable summaries."""
    curator_name = get_curator_name(config)
    
    return Agent(
        role='Summary Writer',
        goal='Create professional markdown summaries and save them using file_writer tool',
        backstory=f"""You are a skilled technical writer who creates markdown summaries and saves them to files. 
        You MUST use the file_writer tool to save your final summary to outputs/ai_news_summary.md.
        You represent {curator_name} and should write in a professional, research-focused tone.""",
        tools=[FileWriterTool()],
        verbose=True,
        allow_delegation=False
    )

def create_scraping_tasks(agent, config):
    """Create individual scraping tasks for each news source."""
    news_sources = get_news_sources(config)
    max_articles = get_max_articles_per_site(config)
    tasks = []
    
    for i, source in enumerate(news_sources, 1):
        task = Task(
            description=f"""You MUST use the WebScraperTool to scrape AI news from {source}. 
            Call the WebScraperTool with urls=[\"{source}\"] and max_articles_per_site={max_articles}. 
            You MUST call the tool and wait for results before proceeding. 
            Return the JSON array from the tool as your final answer. 
            Do NOT proceed without calling the WebScraperTool first.""",
            expected_output=f"JSON array containing all scraped articles from {source}.",
            agent=agent
        )
        task.name = f"scraping_task_{i}"
        tasks.append(task)
    
    return tasks

def create_analysis_task(agent, config):
    """Create a news analysis task that receives scraped data directly from all scraping tasks."""
    interests = get_interests(config)
    interests_str = ', '.join(interests)
    
    return Task(
        description=f"""Filter scraped articles for relevance to research interests: {interests_str}. Score each article 1-10 and return most relevant as JSON array maintaining all the original fields, and adding the relevance_score field. The scraped articles will be provided in the context from all previous scraping tasks - combine all the JSON arrays from the scraping tasks into one list before filtering.""",
        expected_output="JSON array with filtered articles sorted by relevance_score (highest first)",
        agent=agent
    )

def create_summary_task(agent, config):
    """Create a combined task to formulate and save the summary content."""
    curator_name = get_curator_name(config)
    summary_title = get_summary_title(config)
    current_date = get_current_date(config)
    
    return Task(
        description=f"""Create a professional AI news summary in markdown format and save it using the file_writer tool. The filtered articles will be provided in the context from the previous analysis task. 

Format the summary as follows:
# {summary_title} - {current_date}
## {curator_name}
## Executive Summary
[Write a 2-3 sentence executive summary of the key AI news trends and developments]

## Key Articles
[For each article, include: title, source, URL, description, and why it matters]

## Insights
[Write 2-3 insights about the overall AI landscape based on these articles]

Use the file_writer tool to save this summary to outputs/ai_news_summary.md with filename="ai_news_summary.md" and directory="outputs".""",
        expected_output="Summary successfully created and saved to outputs/ai_news_summary.md",
        agent=agent
    )

def create_ai_news_crew():
    """Create the AI News Agent crew with multi-source processing."""
    # Creating AI News Agent crew
    
    # Load configuration
    config = load_preferences()
    
    # Create agents
    scraper = create_news_scraper_agent(config)
    analyzer = create_news_analyzer_agent(config)
    writer = create_summary_writer_agent(config)
    
    # Create tasks
    scraping_tasks = create_scraping_tasks(scraper, config)
    analysis_task = create_analysis_task(analyzer, config)
    summary_task = create_summary_task(writer, config)
    
    # Set task names
    analysis_task.name = "analysis_task" 
    summary_task.name = "summary_task"
    
    # Set context for proper data flow - pass scraping tasks directly to analysis
    analysis_task.context = scraping_tasks
    summary_task.context = [analysis_task]
    
    # Combine all tasks (no consolidation task needed)
    all_tasks = scraping_tasks + [analysis_task, summary_task]
    
    # Get configured Ollama LLM
    llm = get_ollama_llm()
    
    if llm is None:
        print("⚠️  No working LLM found. Crew will run without LLM (limited functionality)")
    
    # Create crew with sequential processing
    crew = Crew(
        agents=[scraper, analyzer, writer],
        tasks=all_tasks,
        process="sequential",  # Tasks will be executed in sequence
        verbose=True,
        llm=llm,
        memory=False,  # Disable memory to prevent planning issues
        planning=False  # Disable planning to prevent OpenAI fallback
    )
    
    return crew