from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum

class ModelType(str, Enum):
    distilbert = "distilbert"
    bert = "bert"
    roberta = "roberta"

class AIAnalysisRequest(BaseModel):
    text: str
    model_type: ModelType = ModelType.distilbert

class ThreatCategory(str, Enum):
    malware = "Malware"
    phishing = "Phishing"
    ransomware = "Ransomware"
    vulnerability = "Vulnerability"
    ddos = "DDoS"
    other = "Other"

class AIAnalysisResponse(BaseModel):
    sentiment: str = Field(description="Positive, Negative, or Neutral")
    severity: str = Field(description="Low, Medium, High, or Critical")
    category: ThreatCategory
    urgency: str = Field(description="Low, Medium, High")
    confidence_score: float = Field(description="Model prediction confidence from 0.0 to 1.0")

class SummarizationRequest(BaseModel):
    text: str
    max_length: int = 150

class SummarizationResponse(BaseModel):
    short_summary: str
    executive_summary: str
    risk_summary: str
    key_findings: str
    recommended_actions: str

class RecommendationRequest(BaseModel):
    text: str
    category: Optional[ThreatCategory] = None
    severity: Optional[str] = None

class RecommendationResponse(BaseModel):
    immediate_actions: str
    mitigation_steps: str
    security_controls: list[str]
    patch_recommendations: str
    firewall_rules: str
    awareness_tips: str
    risk_level: str
    priority: str
    confidence_score: float

class XAIExplanationRequest(BaseModel):
    text: str
    category: Optional[str] = None
    severity: Optional[str] = None
    sentiment: Optional[str] = None

class XAIExplanationResponse(BaseModel):
    severity_explanation: str
    sentiment_explanation: str
    influential_keywords: dict
    visual_highlight_html: str
    confidence_score: float
