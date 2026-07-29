import feedparser
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import List, Dict, Any
import logging

from app.services.collectors.base import BaseCollector

logger = logging.getLogger(__name__)

class RSSCollector(BaseCollector):
    def __init__(self, name: str, feed_url: str):
        self._name = name
        self.feed_url = feed_url

    @property
    def source_name(self) -> str:
        return self._name

    @property
    def source_type(self) -> str:
        return "rss"

    def fetch(self) -> List[Dict[str, Any]]:
        logger.info(f"Fetching RSS feed from {self.feed_url}")
        feed = feedparser.parse(self.feed_url)
        results = []
        
        for entry in feed.entries:
            try:
                published_at = None
                if hasattr(entry, 'published'):
                    try:
                        published_at = parsedate_to_datetime(entry.published)
                    except Exception:
                        pass
                
                content = ""
                if hasattr(entry, 'content'):
                    content = entry.content[0].value
                elif hasattr(entry, 'summary'):
                    content = entry.summary
                elif hasattr(entry, 'description'):
                    content = entry.description

                results.append({
                    "title": entry.title if hasattr(entry, 'title') else "Unknown Title",
                    "url": entry.link if hasattr(entry, 'link') else "",
                    "raw_content": content,
                    "published_at": published_at
                })
            except Exception as e:
                logger.error(f"Error parsing RSS entry: {e}")
                
        return results
