import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List

from app.models.threat_feed import ThreatArticle, SourceTypeEnum
from app.services.collectors.base import BaseCollector
from app.services.collectors.rss_collector import RSSCollector
from app.services.preprocessing import clean_html, generate_hash_id

logger = logging.getLogger(__name__)

# Configured sources
SOURCES = [
    RSSCollector("The Hacker News", "https://feeds.feedburner.com/TheHackersNews"),
    RSSCollector("Krebs on Security", "https://krebsonsecurity.com/feed/"),
    RSSCollector("Dark Reading", "https://www.darkreading.com/rss.xml"),
]

async def sync_threat_feeds(db: AsyncSession) -> int:
    """
    Fetches feeds from all configured sources, preprocesses them, 
    and inserts new articles into the database. Returns the number of newly added articles.
    """
    new_articles_count = 0
    
    for collector in SOURCES:
        try:
            items = collector.fetch()
            for item in items:
                hash_id = generate_hash_id(item.get("url"), item.get("title"))
                
                # Deduplication check
                stmt = select(ThreatArticle).where(ThreatArticle.hash_id == hash_id)
                result = await db.execute(stmt)
                existing = result.scalar_one_or_none()
                
                if not existing:
                    cleaned_content = clean_html(item.get("raw_content"))
                    source_type_val = SourceTypeEnum(collector.source_type)
                    
                    new_article = ThreatArticle(
                        title=item.get("title")[:255], # truncate to fit typical varchar
                        content=cleaned_content,
                        raw_content=item.get("raw_content"),
                        url=item.get("url"),
                        source_name=collector.source_name,
                        source_type=source_type_val,
                        published_at=item.get("published_at"),
                        hash_id=hash_id
                    )
                    db.add(new_article)
                    new_articles_count += 1
                    
            await db.commit()
            
        except Exception as e:
            logger.error(f"Error syncing source {collector.source_name}: {e}")
            await db.rollback()
            
    return new_articles_count
