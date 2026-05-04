import hashlib
from typing import Optional

def generate_content_hash(content: str) -> str:
    """Generate SHA-256 hash of content"""
    if not content:
        return ""
    return hashlib.sha256(content.encode('utf-8')).hexdigest()

def generate_url_hash(url: str) -> str:
    """Generate SHA-256 hash of URL"""
    if not url:
        return ""
    return hashlib.sha256(url.encode('utf-8')).hexdigest()

def quick_hash(text: str, length: int = 8) -> str:
    """Generate quick hash (truncated)"""
    full_hash = hashlib.md5(text.encode('utf-8')).hexdigest()
    return full_hash[:length]

def verify_content_hash(content: str, expected_hash: str) -> bool:
    """Verify content matches hash"""
    return generate_content_hash(content) == expected_hash
