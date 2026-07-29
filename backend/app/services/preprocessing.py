import hashlib
import re
from bs4 import BeautifulSoup

def clean_html(raw_html: str) -> str:
    if not raw_html:
        return ""
    soup = BeautifulSoup(raw_html, "html.parser")
    # Remove script and style elements
    for script_or_style in soup(["script", "style"]):
        script_or_style.extract()
    text = soup.get_text(separator=' ')
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def generate_hash_id(url: str, title: str) -> str:
    """Generate a unique SHA-256 hash based on URL (and fallback to title) for deduplication."""
    identifier = url if url else title
    if not identifier:
        identifier = "unknown_source"
    return hashlib.sha256(identifier.encode('utf-8')).hexdigest()
