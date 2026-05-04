from typing import Tuple
import re
from app.core.config import settings
from app.core.logger import logger
from app.utils.helpers import is_trusted_domain, clean_text

class ContentValidator:
    """Validate crawled content quality"""
    
    def __init__(self):
        self.min_content_length = 100
        self.max_content_length = 1000000
        self.min_relevance_score = 0.5
    
    def validate_url(self, url: str) -> Tuple[bool, str]:
        """Validate URL is trustworthy"""
        if not url or not isinstance(url, str):
            return False, "Invalid URL format"
        
        if not is_trusted_domain(url):
            return False, f"Domain not in trusted list"
        
        if not url.startswith('http'):
            return False, "URL must start with http/https"
        
        return True, "URL is valid"
    
    def validate_content(self, content: str) -> Tuple[bool, str]:
        """Validate content quality"""
        if not content or not isinstance(content, str):
            return False, "Content is empty or invalid"
        
        content = clean_text(content)
        
        if len(content) < self.min_content_length:
            return False, f"Content too short (min {self.min_content_length} chars)"
        
        if len(content) > self.max_content_length:
            return False, f"Content too long (max {self.max_content_length} chars)"
        
        # Check for meaningful content (not just HTML tags or whitespace)
        meaningful_content = re.sub(r'<[^>]+>|\s+', '', content)
        if len(meaningful_content) < self.min_content_length:
            return False, "Content lacks meaningful text"
        
        # Check for repetition (boilerplate)
        if self._is_mostly_repetitive(content):
            return False, "Content is mostly repetitive"
        
        return True, "Content is valid"
    
    def validate_document(self, url: str, content: str, title: str = "") -> Tuple[bool, str]:
        """Validate complete document"""
        # Validate URL
        url_valid, url_msg = self.validate_url(url)
        if not url_valid:
            return False, f"URL validation failed: {url_msg}"
        
        # Validate content
        content_valid, content_msg = self.validate_content(content)
        if not content_valid:
            return False, f"Content validation failed: {content_msg}"
        
        # Validate title exists
        if not title or len(title.strip()) < 5:
            return False, "Title is missing or too short"
        
        logger.info(f"Document validated: {url}")
        return True, "Document is valid"
    
    def _is_mostly_repetitive(self, text: str, min_repetition: float = 0.7) -> bool:
        """Check if text is mostly repetitive"""
        words = text.lower().split()
        if len(words) < 50:
            return False
        
        word_counts = {}
        for word in words:
            word_counts[word] = word_counts.get(word, 0) + 1
        
        # Find most common words
        most_common_word_count = max(word_counts.values()) if word_counts else 0
        repetition_ratio = most_common_word_count / len(words)
        
        return repetition_ratio > min_repetition
    
    def estimate_relevance(self, content: str, keywords: list) -> float:
        """Estimate content relevance to keywords (0-1)"""
        if not keywords or not content:
            return 0.0
        
        content_lower = content.lower()
        matches = sum(1 for keyword in keywords if keyword.lower() in content_lower)
        
        return min(matches / len(keywords), 1.0)

# Singleton instance
_validator = None

def get_validator() -> ContentValidator:
    """Get or create validator singleton"""
    global _validator
    if _validator is None:
        _validator = ContentValidator()
    return _validator
