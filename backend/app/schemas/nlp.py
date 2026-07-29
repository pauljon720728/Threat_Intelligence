from pydantic import BaseModel, Field
from typing import List

class NLPExtractRequest(BaseModel):
    text: str

class EntityResult(BaseModel):
    text: str = Field(description="The extracted entity string")
    type: str = Field(description="CVE, IP, Domain, Org, Country, Malware, Software, OS, ATTACK")
    start: int
    end: int
    confidence: float = Field(description="Extraction confidence (0.0 to 1.0)")

class EntityExtractionResponse(BaseModel):
    original_text: str
    highlighted_text: str
    entities: List[EntityResult]
