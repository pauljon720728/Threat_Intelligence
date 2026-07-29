import re
import logging
from typing import List
from transformers import pipeline

from app.schemas.nlp import EntityResult

logger = logging.getLogger(__name__)

class EntityExtractor:
    def __init__(self):
        # We will initialize the NER pipeline lazily
        self.ner_pipeline = None

        # Regex patterns for high-confidence structured entities
        self.patterns = {
            "CVE": re.compile(r"(CVE-\d{4}-\d{4,7})", re.IGNORECASE),
            "IP_ADDRESS": re.compile(r"\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b"),
            "DOMAIN": re.compile(r"\b(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z0-9][a-z0-9-]{0,61}[a-z0-9]\b", re.IGNORECASE),
            "MITRE_ATTACK": re.compile(r"(T\d{4}(?:\.\d{3})?)", re.IGNORECASE)
        }

    def _get_ner_pipeline(self):
        if not self.ner_pipeline:
            logger.info("Loading NER Pipeline into memory...")
            # We use dslim/bert-base-NER which extracts MISC, PER, ORG, LOC
            self.ner_pipeline = pipeline("ner", model="dslim/bert-base-NER", aggregation_strategy="simple")
        return self.ner_pipeline

    def extract_regex(self, text: str) -> List[EntityResult]:
        results = []
        for entity_type, pattern in self.patterns.items():
            for match in pattern.finditer(text):
                results.append(
                    EntityResult(
                        text=match.group(0),
                        type=entity_type,
                        start=match.start(),
                        end=match.end(),
                        confidence=1.0 # Regex matching structured data is high confidence
                    )
                )
        return results

    def _map_ner_type(self, entity_group: str) -> str:
        # Standard NER tags -> our custom types
        if entity_group == "ORG":
            return "ORGANIZATION"
        elif entity_group == "LOC":
            return "COUNTRY" # Or general location
        elif entity_group == "MISC":
            # Very loosely, cyber terms often fall into MISC in standard models 
            # if they aren't explicitly fine-tuned. We'll label as SOFTWARE/MALWARE candidate.
            return "SOFTWARE_OR_MALWARE" 
        return entity_group

    def extract_ner(self, text: str) -> List[EntityResult]:
        pipe = self._get_ner_pipeline()
        raw_entities = pipe(text)
        results = []
        
        for ent in raw_entities:
            # We skip 'PER' (Person) as it's not strictly requested, unless relevant.
            if ent['entity_group'] == 'PER':
                continue
                
            mapped_type = self._map_ner_type(ent['entity_group'])
            results.append(
                EntityResult(
                    text=ent['word'],
                    type=mapped_type,
                    start=ent['start'],
                    end=ent['end'],
                    confidence=float(ent['score'])
                )
            )
        return results

    def _highlight_text(self, text: str, entities: List[EntityResult]) -> str:
        """
        Inject <mark> tags into the text backwards to avoid offsetting subsequent indices.
        """
        # Sort entities by start index descending
        sorted_entities = sorted(entities, key=lambda x: x.start, reverse=True)
        highlighted = text
        
        for ent in sorted_entities:
            mark_start = f'<mark class="entity-{ent.type.lower()}" data-entity-type="{ent.type}" title="{ent.type} ({ent.confidence:.2f})">'
            mark_end = '</mark>'
            
            highlighted = (
                highlighted[:ent.start] + 
                mark_start + 
                highlighted[ent.start:ent.end] + 
                mark_end + 
                highlighted[ent.end:]
            )
            
        return highlighted

    def extract_all(self, text: str):
        # We process Regex first, then NER
        regex_entities = self.extract_regex(text)
        
        try:
            ner_entities = self.extract_ner(text)
        except Exception as e:
            logger.error(f"NER extraction failed: {e}")
            ner_entities = []
            
        # Combine
        all_entities = regex_entities + ner_entities
        
        # In a robust system, we would resolve overlaps here (e.g., if NER flags 'google.com' as ORG, 
        # but regex flagged it as DOMAIN, we pick the higher confidence/regex).
        # For simplicity, we just sort them. Overlaps might cause malformed HTML if we don't resolve them.
        
        # Naive overlap resolution: keep the one that appears first or is longer.
        resolved_entities = []
        # Sort by start (ascending), then length (descending)
        all_entities.sort(key=lambda x: (x.start, -(x.end - x.start)))
        
        last_end = -1
        for ent in all_entities:
            if ent.start >= last_end:
                resolved_entities.append(ent)
                last_end = ent.end

        highlighted = self._highlight_text(text, resolved_entities)
        
        return resolved_entities, highlighted

nlp_extractor = EntityExtractor()
