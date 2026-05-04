import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional, Set
from urllib.parse import urljoin, urlparse
from app.core.config import settings
from app.core.logger import logger
from app.services.validator import get_validator
import time

class DocumentCrawler:
    """Crawl official documentation using BeautifulSoup"""
    
    def __init__(self):
        self.timeout = settings.crawl_timeout
        self.max_depth = settings.crawl_max_depth
        self.rate_limit = settings.crawl_rate_limit
        self.user_agent = settings.crawl_user_agent
        self.validator = get_validator()
        self.visited_urls: Set[str] = set()
    
    def fetch_page(self, url: str) -> Optional[str]:
        """Fetch a single page and return HTML"""
        try:
            headers = {'User-Agent': self.user_agent}
            response = requests.get(
                url,
                timeout=self.timeout,
                headers=headers,
                allow_redirects=True
            )
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.warning(f"Failed to fetch {url}: {str(e)}")
            return None
    
    def parse_html(self, html: str, url: str) -> Optional[Dict]:
        """Parse HTML and extract main content"""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Remove script and style elements
            for tag in soup(['script', 'style', 'nav', 'footer']):
                tag.decompose()
            
            # Extract title
            title_tag = soup.find('h1') or soup.find('title')
            title = title_tag.get_text(strip=True) if title_tag else "Untitled"
            
            # Extract main content
            main_content = ""
            
            # Try to find main content area
            main = soup.find(['main', 'article', 'div.main', 'div.content'])
            if main:
                main_content = main.get_text(separator=' ', strip=True)
            else:
                # Fall back to body
                body = soup.find('body')
                if body:
                    main_content = body.get_text(separator=' ', strip=True)
            
            # Extract links
            links = []
            for link in soup.find_all('a', href=True):
                href = link['href']
                # Resolve relative URLs
                absolute_url = urljoin(url, href)
                if self._is_valid_internal_link(absolute_url, url):
                    links.append(absolute_url)
            
            return {
                'title': title,
                'content': main_content,
                'links': list(set(links))  # Remove duplicates
            }
        except Exception as e:
            logger.error(f"Error parsing HTML from {url}: {str(e)}")
            return None
    
    def crawl_url(self, url: str, depth: int = 0) -> List[Dict]:
        """Recursively crawl documentation starting from URL"""
        documents = []
        
        if depth >= self.max_depth or url in self.visited_urls:
            return documents
        
        self.visited_urls.add(url)
        
        # Rate limiting
        time.sleep(1 / self.rate_limit)
        
        logger.info(f"Crawling {url} (depth {depth})")
        
        # Fetch and parse
        html = self.fetch_page(url)
        if not html:
            return documents
        
        parsed = self.parse_html(html, url)
        if not parsed:
            return documents
        
        # Validate content
        is_valid, msg = self.validator.validate_document(
            url,
            parsed['content'],
            parsed['title']
        )
        
        if is_valid:
            documents.append({
                'url': url,
                'title': parsed['title'],
                'content': parsed['content'],
                'depth': depth
            })
        else:
            logger.warning(f"Content validation failed for {url}: {msg}")
        
        # Recursively crawl child links (only at lower depths)
        if depth < self.max_depth - 1:
            for link in parsed['links']:
                documents.extend(self.crawl_url(link, depth + 1))
        
        return documents
    
    def crawl_documentation(self, start_urls: List[str]) -> List[Dict]:
        """Crawl multiple documentation URLs"""
        all_documents = []
        
        for url in start_urls:
            # Validate URL before crawling
            is_valid, msg = self.validator.validate_url(url)
            if not is_valid:
                logger.warning(f"Skipping invalid URL {url}: {msg}")
                continue
            
            documents = self.crawl_url(url)
            all_documents.extend(documents)
        
        logger.info(f"Crawled {len(all_documents)} documents total")
        return all_documents
    
    def _is_valid_internal_link(self, url: str, base_url: str) -> bool:
        """Check if link is internal and should be followed"""
        try:
            base_domain = urlparse(base_url).netloc
            link_domain = urlparse(url).netloc
            
            # Only follow same-domain links
            return base_domain == link_domain
        except Exception:
            return False
    
    def reset(self):
        """Reset visited URLs for new crawl"""
        self.visited_urls.clear()

# Singleton instance
_crawler = None

def get_crawler() -> DocumentCrawler:
    """Get or create crawler singleton"""
    global _crawler
    if _crawler is None:
        _crawler = DocumentCrawler()
    return _crawler
