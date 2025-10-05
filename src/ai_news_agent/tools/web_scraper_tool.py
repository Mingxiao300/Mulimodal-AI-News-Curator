from typing import Type, List, Dict, Any
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
import requests
from bs4 import BeautifulSoup
import json
from urllib.parse import urljoin, urlparse
import time
import os


class WebScraperInput(BaseModel):
    """Input schema for WebScraperTool."""
    urls: List[str] = Field(..., description="List of URLs to scrape for news content.")
    max_articles_per_site: int = Field(5, description="Maximum number of articles to extract per site.")


class WebScraperTool(BaseTool):
    name: str = "web_scraper"
    description: str = (
        "Scrape news websites to extract article titles, content, and metadata. "
        "Returns structured JSON data with article information."
    )
    args_schema: Type[BaseModel] = WebScraperInput

    def _run(self, urls: List[str], max_articles_per_site: int = 5) -> str:
        """Scrape multiple URLs and extract news articles."""
        all_articles = []
        
        for url in urls:
            try:
                articles = self._scrape_single_site(url, max_articles_per_site)
                all_articles.extend(articles)
                # Add delay to be respectful to servers
                time.sleep(1)
            except Exception as e:
                print(f"Error scraping {url}: {str(e)}")
                continue
        
        return json.dumps(all_articles, indent=2)

    def _scrape_single_site(self, url: str, max_articles: int) -> List[Dict[str, Any]]:
        """Scrape a single website for news articles."""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            articles = []
            
            # Find article links on the main page
            article_links = self._find_article_links(soup, url)
            
            # Visit each article link to get full content
            for i, article_url in enumerate(article_links[:max_articles]):
                try:
                    article_data = self._scrape_individual_article(article_url, headers)
                    if article_data and article_data.get('title'):
                        articles.append(article_data)
                    # Add delay between requests
                    time.sleep(0.5)
                except Exception as e:
                    print(f"Error scraping article {article_url}: {str(e)}")
                    continue
            
            return articles
            
        except Exception as e:
            print(f"Error scraping {url}: {str(e)}")
            return []

    def _find_article_links(self, soup, base_url: str) -> List[str]:
        """Find article links on the main page."""
        article_links = []
        
        # Look for common article link patterns
        link_selectors = [
            'a[href*="/blog/"]',  # Hugging Face blog links
            'a[href*="/post/"]',  # General post links
            'a[href*="/article/"]',  # Article links
            'a[href*="/news/"]',  # News links
            '.post a',  # Links inside post containers
            '.article a',  # Links inside article containers
            'article a',  # Links inside article tags
        ]
        
        for selector in link_selectors:
            links = soup.select(selector)
            for link in links:
                href = link.get('href', '')
                if href and self._is_article_link(href, base_url):
                    full_url = urljoin(base_url, href)
                    if full_url not in article_links:
                        article_links.append(full_url)
        
        return article_links[:10]  # Limit to 10 potential articles
    
    def _scrape_individual_article(self, article_url: str, headers: dict) -> Dict[str, Any]:
        """Scrape an individual article page for full content."""
        try:
            response = requests.get(article_url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            article_data = {
                'title': '',
                'url': article_url,
                'content': '',
                'source': self._get_domain(article_url)
            }
            
            # Extract title - try multiple selectors
            title_selectors = [
                'h1',
                '.post-title',
                '.article-title', 
                '.entry-title',
                '[data-testid*="title"]',
                'title'
            ]
            
            for selector in title_selectors:
                title_elem = soup.select_one(selector)
                if title_elem:
                    article_data['title'] = title_elem.get_text(strip=True)
                    break
            
            # Extract content - try multiple selectors
            content_selectors = [
                '.post-content',
                '.article-content',
                '.entry-content',
                '.content',
                'article .content',
                '.post-body',
                'main p',
                'article p'
            ]
            
            content_parts = []
            for selector in content_selectors:
                content_elems = soup.select(selector)
                if content_elems:
                    for elem in content_elems:
                        text = elem.get_text(strip=True)
                        if text and len(text) > 50:  # Only include substantial content
                            content_parts.append(text)
                    break
            
            if content_parts:
                full_content = ' '.join(content_parts)
                # Extract first 200 words as summary
                words = full_content.split()[:200]
                article_data['content'] = ' '.join(words)
            
            # Skip author and date extraction to simplify
            
            return article_data
            
        except Exception as e:
            print(f"Error scraping individual article {article_url}: {str(e)}")
            return {}

    def _extract_article_data(self, element, base_url: str) -> Dict[str, Any]:
        """Extract article data from a DOM element."""
        article_data = {
            'title': '',
            'url': '',
            'content': '',
            'source': self._get_domain(base_url)
        }
        
        # Extract title
        title_selectors = ['h1', 'h2', 'h3', '.title', '.headline', '[data-testid*="title"]']
        for selector in title_selectors:
            title_elem = element.find(selector)
            if title_elem:
                article_data['title'] = title_elem.get_text(strip=True)
                break
        
        # If no title found in nested elements, try the element itself
        if not article_data['title']:
            article_data['title'] = element.get_text(strip=True)[:200]  # Limit title length
        
        # Extract URL
        if element.name == 'a':
            article_data['url'] = urljoin(base_url, element.get('href', ''))
        else:
            link_elem = element.find('a', href=True)
            if link_elem:
                article_data['url'] = urljoin(base_url, link_elem.get('href', ''))
        
        # Extract content preview
        content_selectors = ['.content', '.excerpt', '.summary', '.description', 'p']
        for selector in content_selectors:
            content_elem = element.find(selector)
            if content_elem:
                article_data['content'] = content_elem.get_text(strip=True)[:500]  # Limit content length
                break
        
        # Skip author and date extraction to simplify
        
        return article_data

    def _is_article_link(self, href: str, base_url: str) -> bool:
        """Check if a link is likely to be an article."""
        if not href:
            return False
        
        # Skip certain patterns
        skip_patterns = [
            'javascript:', 'mailto:', '#', 'tel:',
            '/tag/', '/category/', '/author/', '/page/',
            '/search', '/login', '/register', '/about',
            '/contact', '/privacy', '/terms'
        ]
        
        href_lower = href.lower()
        for pattern in skip_patterns:
            if pattern in href_lower:
                return False
        
        # Check if it's a full URL or relative path
        if href.startswith('http'):
            return True
        elif href.startswith('/'):
            return True
        
        return False

    def _get_domain(self, url: str) -> str:
        """Extract domain name from URL."""
        try:
            parsed = urlparse(url)
            return parsed.netloc
        except:
            return url
