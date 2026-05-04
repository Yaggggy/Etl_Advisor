import re
from urllib.parse import urlparse
from typing import Optional, List
from app.core.config import settings

def is_valid_url(url: str) -> bool:
    """Validate URL format"""
    try:
        result = urlparse(url)
        return all([result.scheme in ['http', 'https'], result.netloc])
    except Exception:
        return False

def is_trusted_domain(url: str) -> bool:
    """Check if URL domain is in trusted list"""
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower().replace('www.', '')
        trusted = [d.replace('www.', '') for d in settings.get_trusted_domains()]
        return domain in trusted
    except Exception:
        return False

def clean_text(text: str) -> str:
    """Clean and normalize text"""
    if not text:
        return ""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove control characters
    text = ''.join(c for c in text if ord(c) >= 32 or c in '\n\t')
    return text.strip()

def extract_domain(url: str) -> Optional[str]:
    """Extract domain from URL"""
    try:
        parsed = urlparse(url)
        return parsed.netloc.lower()
    except Exception:
        return None

def normalize_tool_name(name: str) -> str:
    """Normalize tool name for consistency"""
    return name.lower().replace(' ', '_').replace('-', '_')

def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to max length"""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."

def extract_urls_from_text(text: str) -> List[str]:
    """Extract URLs from text"""
    url_pattern = r'https?://[^\s\)\]]+' 
    return re.findall(url_pattern, text)

def sanitize_for_json(value: any) -> any:
    """Ensure value can be JSON serialized"""
    if isinstance(value, (str, int, float, bool, type(None))):
        return value
    if isinstance(value, (list, tuple)):
        return [sanitize_for_json(v) for v in value]
    if isinstance(value, dict):
        return {k: sanitize_for_json(v) for k, v in value.items()}
    return str(value)
